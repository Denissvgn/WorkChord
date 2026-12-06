"""Keep supplier accounts, their quota windows and window states, and an append-only quota ledger.

Additive only: new tables and nullable (or defaulted) agent actor columns. No
existing row changes; every agent stays day-based until it is linked to an
account.
"""

from alembic import op
import sqlalchemy as sa


revision = "20261206_0052"
down_revision = "20261206_0051"
branch_labels = None
depends_on = None

LEDGER_KINDS = (
    "observation", "person_entry", "estimate", "run_usage", "report_correction", "unreported_provisional",
    "late_report_adjustment", "window_reset", "correction", "reservation", "reservation_release", "configuration",
)


def _amount():
    return sa.Numeric(18, 6)


def upgrade() -> None:
    op.create_table(
        "supplier_accounts",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("key", sa.String(120), nullable=False, unique=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("provider", sa.String(120), nullable=False),
        sa.Column("harness", sa.String(40), nullable=True),
        sa.Column("kind", sa.String(20), nullable=False),
        sa.Column("quota_unit", sa.String(20), nullable=False),
        sa.Column("currency", sa.String(3), nullable=True),
        sa.Column("billing_cycle_day", sa.Integer(), nullable=True),
        sa.Column("default_target_utilization_percent", _amount(), nullable=False, server_default=sa.text("80")),
        sa.Column("default_run_percent", _amount(), nullable=False, server_default=sa.text("2")),
        sa.Column("default_run_charge", _amount(), nullable=True),
        sa.Column("state", sa.String(20), nullable=False, server_default="active"),
        sa.Column("created_by", sa.String(20), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("kind IN ('subscription', 'api')", name="ck_supplier_accounts_kind"),
        sa.CheckConstraint("quota_unit IN ('percent', 'cost')", name="ck_supplier_accounts_quota_unit"),
        sa.CheckConstraint("state IN ('active', 'disabled')", name="ck_supplier_accounts_state"),
        sa.CheckConstraint("created_by IN ('auto', 'person')", name="ck_supplier_accounts_created_by"),
        sa.CheckConstraint(
            "(kind = 'subscription' AND quota_unit = 'percent' AND currency IS NULL"
            " AND billing_cycle_day IS NULL AND default_run_charge IS NULL)"
            " OR (kind = 'api' AND quota_unit = 'cost' AND currency IS NOT NULL)",
            name="ck_supplier_accounts_kind_unit",
        ),
        sa.CheckConstraint(
            "billing_cycle_day IS NULL OR (billing_cycle_day >= 1 AND billing_cycle_day <= 28)",
            name="ck_supplier_accounts_billing_cycle_day",
        ),
        sa.CheckConstraint("length(trim(key)) > 0 AND key = lower(trim(key))", name="ck_supplier_accounts_key_canonical"),
        sa.CheckConstraint("revision >= 1", name="ck_supplier_accounts_revision"),
    )
    op.create_table(
        "supplier_quota_windows",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("account_id", sa.Integer(), sa.ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("key", sa.String(60), nullable=False),
        sa.Column("applies_to", sa.JSON(), nullable=False),
        sa.Column("quota_limit", _amount(), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("account_id", "key", name="uq_supplier_quota_windows_account_key"),
        sa.CheckConstraint("quota_limit > 0", name="ck_supplier_quota_windows_limit"),
        sa.CheckConstraint("revision >= 1", name="ck_supplier_quota_windows_revision"),
    )
    op.create_table(
        "supplier_quota_window_states",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("window_id", sa.Integer(), sa.ForeignKey("supplier_quota_windows.id", ondelete="RESTRICT"),
                  nullable=False),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("resets_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used", _amount(), nullable=False),
        sa.Column("estimated", _amount(), nullable=False),
        sa.Column("reserved", _amount(), nullable=False),
        sa.Column("last_source", sa.String(20), nullable=False),
        sa.Column("last_observed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("window_id", "starts_at", name="uq_supplier_quota_window_states_window_start"),
        sa.CheckConstraint("resets_at > starts_at", name="ck_supplier_quota_window_states_span"),
        sa.CheckConstraint("last_source IN ('measured', 'person', 'estimated', 'window_reset')",
                           name="ck_supplier_quota_window_states_source"),
        sa.CheckConstraint("estimated >= 0 AND reserved >= 0", name="ck_supplier_quota_window_states_amounts"),
        sa.CheckConstraint("revision >= 1", name="ck_supplier_quota_window_states_revision"),
    )
    op.create_index("ix_supplier_quota_window_states_window_resets", "supplier_quota_window_states",
                    ["window_id", "resets_at"])
    op.create_table(
        "supplier_quota_ledger",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("account_id", sa.Integer(), sa.ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("window_state_id", sa.Integer(),
                  sa.ForeignKey("supplier_quota_window_states.id", ondelete="RESTRICT"), nullable=True),
        sa.Column("kind", sa.String(40), nullable=False),
        sa.Column("amount", _amount(), nullable=False),
        sa.Column("used_after", _amount(), nullable=True),
        sa.Column("source_ref", sa.String(255), nullable=False),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("agent_runs.id", ondelete="SET NULL"), nullable=True),
        sa.Column("actor_id", sa.Integer(), sa.ForeignKey("agent_actors.id", ondelete="SET NULL"), nullable=True),
        sa.Column("catalog_entry_id", sa.Integer(),
                  sa.ForeignKey("agent_model_catalog_entries.id", ondelete="SET NULL"), nullable=True),
        sa.Column("estimate", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("price_snapshot", sa.JSON(), nullable=True),
        sa.Column("principal_id", sa.Integer(), sa.ForeignKey("principals.id", ondelete="RESTRICT"), nullable=True),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("details", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("account_id", "kind", "source_ref", name="uq_supplier_quota_ledger_source"),
        sa.CheckConstraint("kind IN (" + ", ".join(f"'{kind}'" for kind in LEDGER_KINDS) + ")",
                           name="ck_supplier_quota_ledger_kind"),
    )
    op.create_index("ix_supplier_quota_ledger_account", "supplier_quota_ledger", ["account_id", "id"])
    op.create_index("ix_supplier_quota_ledger_window_state_id", "supplier_quota_ledger", ["window_state_id"])
    with op.batch_alter_table("agent_actors") as batch:
        batch.add_column(sa.Column("supplier_account_id", sa.Integer(), nullable=True))
        batch.add_column(sa.Column("supplier_account_opt_out", sa.Boolean(), nullable=False, server_default=sa.false()))
        batch.add_column(sa.Column("session_limited_until", sa.DateTime(timezone=True), nullable=True))
        batch.create_foreign_key("fk_agent_actors_supplier_account_id", "supplier_accounts",
                                 ["supplier_account_id"], ["id"], ondelete="SET NULL")
        batch.create_index("ix_agent_actors_supplier_account_id", ["supplier_account_id"])


def downgrade() -> None:
    # An older server has nowhere to keep supplier accounts or their ledger; refuse rather than drop them.
    accounts = sa.table("supplier_accounts", sa.column("id"))
    if op.get_bind().scalar(sa.select(accounts.c.id).limit(1)) is not None:
        raise RuntimeError("Downgrading would discard supplier accounts and their quota ledger.")
    with op.batch_alter_table("agent_actors") as batch:
        batch.drop_index("ix_agent_actors_supplier_account_id")
        batch.drop_constraint("fk_agent_actors_supplier_account_id", type_="foreignkey")
        batch.drop_column("session_limited_until")
        batch.drop_column("supplier_account_opt_out")
        batch.drop_column("supplier_account_id")
    op.drop_index("ix_supplier_quota_ledger_window_state_id", table_name="supplier_quota_ledger")
    op.drop_index("ix_supplier_quota_ledger_account", table_name="supplier_quota_ledger")
    op.drop_table("supplier_quota_ledger")
    op.drop_index("ix_supplier_quota_window_states_window_resets", table_name="supplier_quota_window_states")
    op.drop_table("supplier_quota_window_states")
    op.drop_table("supplier_quota_windows")
    op.drop_table("supplier_accounts")
