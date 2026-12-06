"""Keep what each agent run charged to its supplier account, and the weight samples measured around runs.

Additive only: two new tables. No existing row changes.
"""

from alembic import op
import sqlalchemy as sa


revision = "20261202_0049"
down_revision = "20261202_0048"
branch_labels = None
depends_on = None


def _amount():
    return sa.Numeric(18, 6)


def upgrade() -> None:
    op.create_table(
        "supplier_run_charges",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("account_id", sa.Integer(), sa.ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("run_identity", sa.String(64), nullable=False),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("agent_runs.id", ondelete="SET NULL"), nullable=True),
        sa.Column("actor_id", sa.Integer(), sa.ForeignKey("agent_actors.id", ondelete="SET NULL"), nullable=True),
        sa.Column("catalog_entry_id", sa.Integer(),
                  sa.ForeignKey("agent_model_catalog_entries.id", ondelete="SET NULL"), nullable=True),
        sa.Column("window_state_id", sa.Integer(),
                  sa.ForeignKey("supplier_quota_window_states.id", ondelete="RESTRICT"), nullable=True),
        sa.Column("run_started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("run_ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("expected_amount", _amount(), nullable=False),
        sa.Column("estimate_open", sa.Boolean(), nullable=False),
        sa.Column("booked_total", _amount(), nullable=False),
        sa.Column("basis", sa.String(20), nullable=True),
        sa.Column("estimate", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("flag", sa.String(20), nullable=False, server_default="none"),
        sa.Column("last_sequence", sa.Integer(), nullable=True),
        sa.Column("state", sa.String(20), nullable=False, server_default="open"),
        sa.Column("measured_before_entry_id", sa.Integer(),
                  sa.ForeignKey("supplier_quota_ledger.id", ondelete="RESTRICT"), nullable=True),
        sa.Column("measured_after_entry_id", sa.Integer(),
                  sa.ForeignKey("supplier_quota_ledger.id", ondelete="RESTRICT"), nullable=True),
        sa.Column("details", sa.JSON(), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("account_id", "run_identity", name="uq_supplier_run_charges_account_run"),
        sa.CheckConstraint("state IN ('open', 'provisional', 'settled')", name="ck_supplier_run_charges_state"),
        sa.CheckConstraint(
            "basis IS NULL OR basis IN ('measured', 'reported_cost', 'card_estimate', 'pricing_basis', "
            "'provisional', 'simulated')", name="ck_supplier_run_charges_basis"),
        sa.CheckConstraint("flag IN ('none', 'unmeasured', 'unreported', 'partial', 'unconvertible')",
                           name="ck_supplier_run_charges_flag"),
        sa.CheckConstraint("expected_amount >= 0", name="ck_supplier_run_charges_expected"),
        sa.CheckConstraint("revision >= 1", name="ck_supplier_run_charges_revision"),
    )
    op.create_index("ix_supplier_run_charges_account_state", "supplier_run_charges", ["account_id", "state"])
    op.create_index("ix_supplier_run_charges_run_id", "supplier_run_charges", ["run_id"])
    op.create_table(
        "supplier_weight_samples",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("account_id", sa.Integer(), sa.ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("catalog_entry_id", sa.Integer(),
                  sa.ForeignKey("agent_model_catalog_entries.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("run_charge_id", sa.Integer(), sa.ForeignKey("supplier_run_charges.id", ondelete="RESTRICT"),
                  nullable=False),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("agent_runs.id", ondelete="SET NULL"), nullable=True),
        sa.Column("window_key", sa.String(60), nullable=False),
        sa.Column("used_before", _amount(), nullable=False),
        sa.Column("used_after", _amount(), nullable=False),
        sa.Column("run_hours", _amount(), nullable=False),
        sa.Column("sample", _amount(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("run_charge_id", name="uq_supplier_weight_samples_charge"),
        sa.CheckConstraint("run_hours > 0", name="ck_supplier_weight_samples_hours"),
    )
    op.create_index("ix_supplier_weight_samples_account_entry", "supplier_weight_samples",
                    ["account_id", "catalog_entry_id", "id"])


def downgrade() -> None:
    # An older server has nowhere to keep run charges; refuse rather than drop them.
    charges = sa.table("supplier_run_charges", sa.column("id"))
    if op.get_bind().scalar(sa.select(charges.c.id).limit(1)) is not None:
        raise RuntimeError("Downgrading would discard supplier run charges and weight samples.")
    op.drop_index("ix_supplier_weight_samples_account_entry", table_name="supplier_weight_samples")
    op.drop_table("supplier_weight_samples")
    op.drop_index("ix_supplier_run_charges_run_id", table_name="supplier_run_charges")
    op.drop_index("ix_supplier_run_charges_account_state", table_name="supplier_run_charges")
    op.drop_table("supplier_run_charges")
