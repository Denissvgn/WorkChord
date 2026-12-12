"""Add operating teams without inferring membership or relinking legacy work."""
from alembic import op
import sqlalchemy as sa

from app.migrations.team_links import alter_links

revision = "20261212_0068"
down_revision = "20261211_0067"
branch_labels = None
depends_on = None

LINKS = (("initiatives", "team_id"), ("projects", "team_override_id"))


def upgrade() -> None:
    op.create_table(
        "operating_teams",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("version", sa.Integer, nullable=False, server_default="1"),
        sa.Column("archived", sa.Boolean, nullable=False, server_default=sa.false()),
        sqlite_autoincrement=True,
    )
    op.create_table(
        "operating_team_members",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("team_id", sa.Integer, sa.ForeignKey("operating_teams.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("person_id", sa.Integer, sa.ForeignKey("team_member_profiles.id", ondelete="RESTRICT")),
        sa.Column("agent_id", sa.Integer, sa.ForeignKey("agent_actors.id", ondelete="RESTRICT")),
        sa.CheckConstraint("(person_id IS NULL) <> (agent_id IS NULL)", name="ck_operating_member_kind"),
        sa.UniqueConstraint("team_id", "person_id", name="uq_operating_team_person"),
        sa.UniqueConstraint("team_id", "agent_id", name="uq_operating_team_agent"),
    )
    for column in ("person_id", "agent_id"):
        op.create_index(f"ix_operating_team_members_{column}", "operating_team_members", [column])
    op.create_table(
        "operating_team_events",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("team_id", sa.Integer, sa.ForeignKey("operating_teams.id", ondelete="RESTRICT"), nullable=True),
        sa.Column("version", sa.Integer, nullable=False),
        sa.Column("principal_id", sa.Integer),
        sa.Column("actor_id", sa.Integer),
        sa.Column("correlation_id", sa.String(255), nullable=False),
        sa.Column("reason", sa.String(1024)),
        sa.Column("snapshot", sa.JSON, nullable=False),
        sa.Column("usable", sa.Boolean, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("team_id", "version", name="uq_operating_event_version"),
    )
    for table, field in LINKS:
        with alter_links(table) as batch:
            batch.add_column(sa.Column(field, sa.Integer, nullable=True))
            batch.create_foreign_key(f"fk_{table}_{field}", "operating_teams", [field], ["id"], ondelete="RESTRICT")
            batch.add_column(sa.Column("team_version", sa.Integer, nullable=False, server_default="1"))
        op.create_index(f"ix_{table}_{field}", table, [field])


def downgrade() -> None:
    if op.get_bind().scalar(sa.text("SELECT 1 FROM operating_teams LIMIT 1")):
        raise RuntimeError("Downgrade would discard team history. Restore a reviewed backup instead.")
    for table, field in reversed(LINKS):
        op.drop_index(f"ix_{table}_{field}", table_name=table)
        with alter_links(table) as batch:
            batch.drop_constraint(f"fk_{table}_{field}", type_="foreignkey")
            batch.drop_column(field)
            batch.drop_column("team_version")
    op.drop_table("operating_team_events")
    op.drop_table("operating_team_members")
    op.drop_table("operating_teams")
