"""Store bound PM harnesses and project ownership without rewriting legacy handoffs."""

import sqlalchemy as sa
from alembic import op

revision = "20261211_0066"
down_revision = "20261210_0064"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("agent_actors", sa.Column("pm_write_generation", sa.Integer(), nullable=True))
    op.add_column("agent_task_assignments", sa.Column("pm_authority", sa.JSON(none_as_null=True), nullable=True))
    op.create_table(
        "pm_harness_installations",
        sa.Column("id", sa.String(32), primary_key=True),
        sa.Column("actor_id", sa.Integer(), sa.ForeignKey("agent_actors.id", ondelete="CASCADE"), nullable=False),
        sa.Column("label", sa.String(120), nullable=False),
        sa.Column("kind", sa.String(30), nullable=False),
        sa.Column("runtime_ref", sa.String(1024), nullable=False),
        sa.Column("model_binding_key", sa.String(120), nullable=False),
        sa.Column("supplier_account_id", sa.Integer()),
        sa.Column("key_fingerprint", sa.String(64), nullable=False),
        sa.Column("contract_digest", sa.String(64), nullable=False),
        sa.Column("credential_ref", sa.String(1100), nullable=False),
        sa.Column("grant_hash", sa.String(64)),
        sa.Column("grant_expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("credential_hash", sa.String(64), unique=True),
        sa.Column("acknowledged_at", sa.DateTime(timezone=True)),
        sa.Column("last_seen_at", sa.DateTime(timezone=True)),
        sa.Column("revoked_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint("actor_id", "runtime_ref", name="uq_pm_harness_runtime_reference"),
    )
    op.create_index("ix_pm_harness_installations_actor_id", "pm_harness_installations", ["actor_id"])
    op.create_table(
        "pm_harness_sessions",
        sa.Column("credential_hash", sa.String(64), primary_key=True),
        sa.Column("actor_id", sa.Integer(), sa.ForeignKey("agent_actors.id", ondelete="CASCADE"), nullable=False),
        sa.Column("installation_id", sa.String(32), sa.ForeignKey("pm_harness_installations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("generation", sa.Integer(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("actor_id", "generation", name="uq_pm_session_generation"),
    )
    op.create_index("ix_pm_harness_sessions_installation_id", "pm_harness_sessions", ["installation_id"])
    op.create_index("ix_pm_harness_sessions_expires_at", "pm_harness_sessions", ["expires_at"])
    op.create_table(
        "pm_project_owners",
        sa.Column("topology_id", sa.Integer(), sa.ForeignKey("agent_team_topologies.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("member_id", sa.Integer(), sa.ForeignKey("agent_team_topology_members.id", ondelete="CASCADE")),
        sa.Column("revision", sa.Integer(), nullable=False),
    )
    op.create_index("ix_pm_project_owners_member_id", "pm_project_owners", ["member_id"])


def downgrade() -> None:
    # Older servers accept the raw key. Invalidate those keys before removing the
    # session requirement. Secondary PMs must also lose their legacy write path.
    actors = sa.table("agent_actors", sa.column("id"), sa.column("api_key_hash"),
                      sa.column("pm_write_generation"), sa.column("enabled"), sa.column("lifecycle_state"))
    members = sa.table("agent_team_topology_members", sa.column("actor_id"), sa.column("topology_id"), sa.column("role"))
    topologies = sa.table("agent_team_topologies", sa.column("id"), sa.column("primary_actor_id"))
    secondary = sa.select(members.c.actor_id).select_from(
        members.join(topologies, members.c.topology_id == topologies.c.id)
    ).where(members.c.role == "pm", members.c.actor_id.is_not(None),
            members.c.actor_id.is_distinct_from(topologies.c.primary_actor_id))
    delegations = sa.table("pm_project_owners", sa.column("topology_id"), sa.column("member_id"))
    delegated_primary = sa.select(topologies.c.primary_actor_id).where(
        topologies.c.id.in_(sa.select(delegations.c.topology_id).where(delegations.c.member_id.is_not(None))),
        topologies.c.primary_actor_id.is_not(None),
    )
    from secrets import token_hex
    db = op.get_bind()
    ids = db.execute(sa.select(actors.c.id).where(
        actors.c.pm_write_generation.is_not(None) | actors.c.id.in_(secondary) | actors.c.id.in_(delegated_primary)
    )).scalars().all()
    for actor_id in ids:
        db.execute(actors.update().where(actors.c.id == actor_id).values(
            enabled=False, lifecycle_state="disabled", api_key_hash=token_hex(32)
        ))
    op.drop_table("pm_project_owners")
    op.drop_table("pm_harness_sessions")
    op.drop_table("pm_harness_installations")
    op.drop_column("agent_task_assignments", "pm_authority")
    op.drop_column("agent_actors", "pm_write_generation")
