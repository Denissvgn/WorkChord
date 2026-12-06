"""Keep each iteration's planning target per catalog model and supplier account.

Additive only: one new table. No existing row changes; capacity rows keep every column.
"""

from alembic import op
import sqlalchemy as sa


revision = "20261206_0056"
down_revision = "20261206_0055"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "iteration_model_targets",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("iteration_id", sa.Integer(), sa.ForeignKey("iterations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("account_id", sa.Integer(), sa.ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("catalog_entry_id", sa.Integer(),
                  sa.ForeignKey("agent_model_catalog_entries.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("target_utilization_percent", sa.Numeric(18, 6), nullable=True),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("set_by_principal_id", sa.Integer(), sa.ForeignKey("principals.id", ondelete="RESTRICT"),
                  nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("iteration_id", "account_id", "catalog_entry_id",
                            name="uq_iteration_model_targets_iteration_account_model"),
        sa.CheckConstraint("target_utilization_percent IS NULL OR (target_utilization_percent > 0"
                           " AND target_utilization_percent <= 100)",
                           name="ck_iteration_model_targets_percent"),
        sa.CheckConstraint("revision >= 1", name="ck_iteration_model_targets_revision"),
    )
    op.create_index("ix_iteration_model_targets_iteration_id", "iteration_model_targets", ["iteration_id"])


def downgrade() -> None:
    # Targets are planning inputs only; an older server plans agents by days and has no use for them.
    op.drop_index("ix_iteration_model_targets_iteration_id", table_name="iteration_model_targets")
    op.drop_table("iteration_model_targets")
