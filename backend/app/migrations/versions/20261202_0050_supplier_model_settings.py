"""Keep each catalog model's consumption weight per supplier account.

Additive only: one new table. No existing row changes.
"""

from alembic import op
import sqlalchemy as sa


revision = "20261202_0050"
down_revision = "20261202_0049"
branch_labels = None
depends_on = None


def _amount():
    return sa.Numeric(18, 6)


def upgrade() -> None:
    op.create_table(
        "supplier_model_settings",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("account_id", sa.Integer(), sa.ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("catalog_entry_id", sa.Integer(),
                  sa.ForeignKey("agent_model_catalog_entries.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("weight_per_hour", _amount(), nullable=True),
        sa.Column("weight_source", sa.String(20), nullable=True),
        sa.Column("person_weight", _amount(), nullable=True),
        sa.Column("measured_weight", _amount(), nullable=True),
        sa.Column("sample_count", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("default_target_utilization_percent", _amount(), nullable=True),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("account_id", "catalog_entry_id", name="uq_supplier_model_settings_account_entry"),
        sa.CheckConstraint("weight_source IS NULL OR weight_source IN ('measured', 'person')",
                           name="ck_supplier_model_settings_source"),
        sa.CheckConstraint("(weight_per_hour IS NULL) = (weight_source IS NULL)",
                           name="ck_supplier_model_settings_weight_source"),
        sa.CheckConstraint("weight_per_hour IS NULL OR weight_per_hour > 0", name="ck_supplier_model_settings_weight"),
        sa.CheckConstraint("person_weight IS NULL OR person_weight > 0",
                           name="ck_supplier_model_settings_person_weight"),
        sa.CheckConstraint("measured_weight IS NULL OR measured_weight >= 0",
                           name="ck_supplier_model_settings_measured_weight"),
        sa.CheckConstraint("revision >= 1", name="ck_supplier_model_settings_revision"),
    )


def downgrade() -> None:
    # An older server has nowhere to keep person-entered weights; refuse rather than drop them.
    settings = sa.table("supplier_model_settings", sa.column("id"))
    if op.get_bind().scalar(sa.select(settings.c.id).limit(1)) is not None:
        raise RuntimeError("Downgrading would discard supplier model weights.")
    op.drop_table("supplier_model_settings")
