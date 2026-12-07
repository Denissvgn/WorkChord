"""Keep per-agent cost allocations of API supplier accounts, weekly dispatch holds and limit notices.

Additive only: three new tables and one nullable account column. No existing row changes.
"""

from alembic import op
import sqlalchemy as sa


revision = "20261206_0055"
down_revision = "20261206_0054"
branch_labels = None
depends_on = None


def _amount():
    return sa.Numeric(18, 6)


def upgrade() -> None:
    op.add_column("supplier_accounts", sa.Column("min_reservation", _amount(), nullable=True))
    op.create_table(
        "supplier_cost_allocations",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("account_id", sa.Integer(), sa.ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("actor_id", sa.Integer(), sa.ForeignKey("agent_actors.id", ondelete="CASCADE"), nullable=False),
        sa.Column("amount", _amount(), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("set_by_principal_id", sa.Integer(), sa.ForeignKey("principals.id", ondelete="RESTRICT"),
                  nullable=True),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("account_id", "actor_id", name="uq_supplier_cost_allocations_account_actor"),
        sa.CheckConstraint("amount >= 0", name="ck_supplier_cost_allocations_amount"),
        sa.CheckConstraint("revision >= 1", name="ck_supplier_cost_allocations_revision"),
    )
    op.create_index("ix_supplier_cost_allocations_actor_id", "supplier_cost_allocations", ["actor_id"])
    op.create_table(
        "supplier_dispatch_holds",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("account_id", sa.Integer(), sa.ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("window_state_id", sa.Integer(),
                  sa.ForeignKey("supplier_quota_window_states.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("reason", sa.String(40), nullable=False),
        sa.Column("until", sa.DateTime(timezone=True), nullable=False),
        sa.Column("lifted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("window_state_id", "reason", name="uq_supplier_dispatch_holds_state_reason"),
        sa.CheckConstraint("reason IN ('weekly_exhausted')", name="ck_supplier_dispatch_holds_reason"),
    )
    op.create_index("ix_supplier_dispatch_holds_account", "supplier_dispatch_holds", ["account_id", "until"])
    op.create_table(
        "supplier_limit_notices",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("account_id", sa.Integer(), sa.ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("window_state_id", sa.Integer(),
                  sa.ForeignKey("supplier_quota_window_states.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("limit_kind", sa.String(20), nullable=False),
        sa.Column("limit_ref", sa.String(80), nullable=False),
        sa.Column("actor_id", sa.Integer(), sa.ForeignKey("agent_actors.id", ondelete="SET NULL"), nullable=True),
        sa.Column("details", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("window_state_id", "limit_ref", name="uq_supplier_limit_notices_state_limit"),
        sa.CheckConstraint("limit_kind IN ('total', 'allocation', 'weekly')", name="ck_supplier_limit_notices_kind"),
    )
    op.create_index("ix_supplier_limit_notices_account", "supplier_limit_notices", ["account_id", "id"])


def downgrade() -> None:
    # An older server would hand work to agents past their limits; refuse rather than drop the limits.
    allocations = sa.table("supplier_cost_allocations", sa.column("id"))
    if op.get_bind().scalar(sa.select(allocations.c.id).limit(1)) is not None:
        raise RuntimeError("Downgrading would discard supplier cost allocations.")
    op.drop_index("ix_supplier_limit_notices_account", table_name="supplier_limit_notices")
    op.drop_table("supplier_limit_notices")
    op.drop_index("ix_supplier_dispatch_holds_account", table_name="supplier_dispatch_holds")
    op.drop_table("supplier_dispatch_holds")
    op.drop_index("ix_supplier_cost_allocations_actor_id", table_name="supplier_cost_allocations")
    op.drop_table("supplier_cost_allocations")
    with op.batch_alter_table("supplier_accounts") as batch:
        batch.drop_column("min_reservation")
