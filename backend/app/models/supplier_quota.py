"""Supplier accounts: one shared quota per way agents are paid, and the ledger of what changed it.

A supplier account is a secret-free record of how agents are paid: a
subscription whose weekly windows the connected agent measures (percent used
and the reset time its harness shows), or an API account billed by cost in one
monthly window whose limit a person sets. It is never a credential and stores
none. Every agent actor linked to an account draws on the same windows.

Each window keeps one state row per instance (from ``starts_at`` to
``resets_at``). The ledger is append-only: every change to a window state, and
every configuration change of an account, adds one entry naming the principal.
"""

from datetime import datetime
from decimal import Decimal, ROUND_HALF_EVEN
from typing import Any, Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    JSON,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    event,
    false,
    text,
)
from sqlalchemy.engine.interfaces import Dialect
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import TypeDecorator

from app.database import Base
from app.utils.time import UTCDateTime, utc_now

AMOUNT_SCALE = Decimal("0.000001")
ACCOUNT_KINDS = ("subscription", "api")
QUOTA_UNITS = ("percent", "cost")
ACCOUNT_STATES = ("active", "disabled")
STATE_SOURCES = ("measured", "person", "estimated", "window_reset")
LEDGER_KINDS = (
    "observation", "person_entry", "estimate", "run_usage", "report_correction", "unreported_provisional",
    "late_report_adjustment", "window_reset", "correction", "reservation", "reservation_release", "configuration",
)


def _quoted(values: tuple[str, ...]) -> str:
    return ", ".join(f"'{value}'" for value in values)


class Amount(TypeDecorator[Decimal]):
    """An exact decimal amount (percent of a window or money), six decimal places.

    PostgreSQL stores ``NUMERIC(18, 6)`` natively. SQLite has no decimal type, so
    the value is bound as its canonical text and read back through its shortest
    representation; amounts are bounded to 15 significant digits, which SQLite
    keeps exactly.
    """

    impl = Numeric(18, 6)
    cache_ok = True

    def load_dialect_impl(self, dialect: Dialect) -> Any:
        if dialect.name == "sqlite":
            return dialect.type_descriptor(Numeric(18, 6, asdecimal=False))
        return dialect.type_descriptor(Numeric(18, 6))

    def process_bind_param(self, value: Any, dialect: Dialect) -> Any:
        if value is None:
            return None
        amount = Decimal(value).quantize(AMOUNT_SCALE, rounding=ROUND_HALF_EVEN)
        return format(amount, "f") if dialect.name == "sqlite" else amount

    def process_result_value(self, value: Any, _dialect: Dialect) -> Optional[Decimal]:
        if value is None:
            return None
        return Decimal(str(value)).quantize(AMOUNT_SCALE, rounding=ROUND_HALF_EVEN)


class SupplierAccount(Base):
    __tablename__ = "supplier_accounts"
    __table_args__ = (
        CheckConstraint(f"kind IN ({_quoted(ACCOUNT_KINDS)})", name="ck_supplier_accounts_kind"),
        CheckConstraint(f"quota_unit IN ({_quoted(QUOTA_UNITS)})", name="ck_supplier_accounts_quota_unit"),
        CheckConstraint(f"state IN ({_quoted(ACCOUNT_STATES)})", name="ck_supplier_accounts_state"),
        CheckConstraint("created_by IN ('auto', 'person')", name="ck_supplier_accounts_created_by"),
        CheckConstraint(
            "(kind = 'subscription' AND quota_unit = 'percent' AND currency IS NULL"
            " AND billing_cycle_day IS NULL AND default_run_charge IS NULL)"
            " OR (kind = 'api' AND quota_unit = 'cost' AND currency IS NOT NULL)",
            name="ck_supplier_accounts_kind_unit",
        ),
        CheckConstraint(
            "billing_cycle_day IS NULL OR (billing_cycle_day >= 1 AND billing_cycle_day <= 28)",
            name="ck_supplier_accounts_billing_cycle_day",
        ),
        CheckConstraint("length(trim(key)) > 0 AND key = lower(trim(key))", name="ck_supplier_accounts_key_canonical"),
        CheckConstraint("revision >= 1", name="ck_supplier_accounts_revision"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    key: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    provider: Mapped[str] = mapped_column(String(120), nullable=False)
    harness: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    kind: Mapped[str] = mapped_column(String(20), nullable=False)
    quota_unit: Mapped[str] = mapped_column(String(20), nullable=False)
    currency: Mapped[Optional[str]] = mapped_column(String(3), nullable=True)
    # API accounts only: the day (1-28) a billing month starts; null is the calendar month in UTC.
    billing_cycle_day: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    default_target_utilization_percent: Mapped[Decimal] = mapped_column(
        Amount(), nullable=False, default=Decimal("80"), server_default=text("80"))
    default_run_percent: Mapped[Decimal] = mapped_column(
        Amount(), nullable=False, default=Decimal("2"), server_default=text("2"))
    default_run_charge: Mapped[Optional[Decimal]] = mapped_column(Amount(), nullable=True)
    # API accounts only: no work is handed out once less than this remains; null is 1% of the month limit.
    min_reservation: Mapped[Optional[Decimal]] = mapped_column(Amount(), nullable=True)
    state: Mapped[str] = mapped_column(String(20), nullable=False, default="active", server_default="active")
    created_by: Mapped[str] = mapped_column(String(20), nullable=False)
    revision: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)


class SupplierQuotaWindow(Base):
    """A window of an account: ``weekly`` (and weekly sub-limits) for subscriptions, ``month`` for API."""

    __tablename__ = "supplier_quota_windows"
    __table_args__ = (
        UniqueConstraint("account_id", "key", name="uq_supplier_quota_windows_account_key"),
        CheckConstraint("quota_limit > 0", name="ck_supplier_quota_windows_limit"),
        CheckConstraint("revision >= 1", name="ck_supplier_quota_windows_revision"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False)
    key: Mapped[str] = mapped_column(String(60), nullable=False)
    # Catalog keys a sub-limit applies to; empty applies to every model of the account.
    applies_to: Mapped[list[Any]] = mapped_column(JSON, nullable=False, default=list)
    # Subscriptions are always 100 (percent); API windows carry the person-set total.
    quota_limit: Mapped[Decimal] = mapped_column(Amount(), nullable=False)
    revision: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)


class SupplierQuotaWindowState(Base):
    """One instance of a window, from ``starts_at`` until ``resets_at``."""

    __tablename__ = "supplier_quota_window_states"
    __table_args__ = (
        UniqueConstraint("window_id", "starts_at", name="uq_supplier_quota_window_states_window_start"),
        CheckConstraint("resets_at > starts_at", name="ck_supplier_quota_window_states_span"),
        CheckConstraint(f"last_source IN ({_quoted(STATE_SOURCES)})", name="ck_supplier_quota_window_states_source"),
        CheckConstraint("estimated >= 0 AND reserved >= 0", name="ck_supplier_quota_window_states_amounts"),
        CheckConstraint("revision >= 1", name="ck_supplier_quota_window_states_revision"),
        Index("ix_supplier_quota_window_states_window_resets", "window_id", "resets_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    window_id: Mapped[int] = mapped_column(ForeignKey("supplier_quota_windows.id", ondelete="RESTRICT"), nullable=False)
    starts_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    resets_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    used: Mapped[Decimal] = mapped_column(Amount(), nullable=False, default=Decimal("0"))
    estimated: Mapped[Decimal] = mapped_column(Amount(), nullable=False, default=Decimal("0"))
    reserved: Mapped[Decimal] = mapped_column(Amount(), nullable=False, default=Decimal("0"))
    last_source: Mapped[str] = mapped_column(String(20), nullable=False)
    last_observed_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime(), nullable=True)
    revision: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)


class SupplierQuotaLedgerEntry(Base):
    """An append-only record of one change; ``source_ref`` makes each change idempotent per account and kind."""

    __tablename__ = "supplier_quota_ledger"
    __table_args__ = (
        UniqueConstraint("account_id", "kind", "source_ref", name="uq_supplier_quota_ledger_source"),
        CheckConstraint(f"kind IN ({_quoted(LEDGER_KINDS)})", name="ck_supplier_quota_ledger_kind"),
        Index("ix_supplier_quota_ledger_account", "account_id", "id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False)
    # Null only for configuration entries that change no window state.
    window_state_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("supplier_quota_window_states.id", ondelete="RESTRICT"), nullable=True, index=True)
    kind: Mapped[str] = mapped_column(String(40), nullable=False)
    # Signed change of ``used`` in the account's unit; zero for configuration and superseded observations.
    amount: Mapped[Decimal] = mapped_column(Amount(), nullable=False)
    used_after: Mapped[Optional[Decimal]] = mapped_column(Amount(), nullable=True)
    source_ref: Mapped[str] = mapped_column(String(255), nullable=False)
    run_id: Mapped[Optional[int]] = mapped_column(ForeignKey("agent_runs.id", ondelete="SET NULL"), nullable=True)
    actor_id: Mapped[Optional[int]] = mapped_column(ForeignKey("agent_actors.id", ondelete="SET NULL"), nullable=True)
    catalog_entry_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("agent_model_catalog_entries.id", ondelete="SET NULL"), nullable=True)
    estimate: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=false())
    price_snapshot: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    principal_id: Mapped[Optional[int]] = mapped_column(ForeignKey("principals.id", ondelete="RESTRICT"), nullable=True)
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # What the entry recorded: the measurement, the previous values, or the configuration change.
    details: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)


def immutable_ledger(*_args):
    raise ValueError("Supplier quota ledger entries are append-only")


event.listen(SupplierQuotaLedgerEntry, "before_update", immutable_ledger)
event.listen(SupplierQuotaLedgerEntry, "before_delete", immutable_ledger)

CHARGE_STATES = ("open", "provisional", "settled")
CHARGE_BASES = ("measured", "reported_cost", "card_estimate", "pricing_basis", "provisional", "simulated")
CHARGE_FLAGS = ("none", "unmeasured", "unreported", "partial", "unconvertible")


class SupplierRunCharge(Base):
    """What one agent run charged to its supplier account, keyed by the run's identity.

    A subscription run carries an estimate from its start until a measurement
    after it replaces the estimate, and is linked to the measurements before
    and after it. An API run carries its expected charge until its usage
    report is converted and booked; corrections book only the difference.
    """

    __tablename__ = "supplier_run_charges"
    __table_args__ = (
        UniqueConstraint("account_id", "run_identity", name="uq_supplier_run_charges_account_run"),
        CheckConstraint(f"state IN ({_quoted(CHARGE_STATES)})", name="ck_supplier_run_charges_state"),
        CheckConstraint(f"basis IS NULL OR basis IN ({_quoted(CHARGE_BASES)})", name="ck_supplier_run_charges_basis"),
        CheckConstraint(f"flag IN ({_quoted(CHARGE_FLAGS)})", name="ck_supplier_run_charges_flag"),
        CheckConstraint("expected_amount >= 0", name="ck_supplier_run_charges_expected"),
        CheckConstraint("revision >= 1", name="ck_supplier_run_charges_revision"),
        Index("ix_supplier_run_charges_account_state", "account_id", "state"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False)
    run_identity: Mapped[str] = mapped_column(String(64), nullable=False)
    run_id: Mapped[Optional[int]] = mapped_column(ForeignKey("agent_runs.id", ondelete="SET NULL"), nullable=True,
                                                  index=True)
    actor_id: Mapped[Optional[int]] = mapped_column(ForeignKey("agent_actors.id", ondelete="SET NULL"), nullable=True)
    catalog_entry_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("agent_model_catalog_entries.id", ondelete="SET NULL"), nullable=True)
    # The window instance an API booking went to (the one containing the report's interval end).
    window_state_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("supplier_quota_window_states.id", ondelete="RESTRICT"), nullable=True)
    run_started_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    run_ended_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime(), nullable=True)
    # The amount counted as ``estimated`` on the account's windows while ``estimate_open``.
    expected_amount: Mapped[Decimal] = mapped_column(Amount(), nullable=False, default=Decimal("0"))
    estimate_open: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    booked_total: Mapped[Decimal] = mapped_column(Amount(), nullable=False, default=Decimal("0"))
    basis: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    estimate: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=false())
    flag: Mapped[str] = mapped_column(String(20), nullable=False, default="none", server_default="none")
    last_sequence: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    state: Mapped[str] = mapped_column(String(20), nullable=False, default="open", server_default="open")
    measured_before_entry_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("supplier_quota_ledger.id", ondelete="RESTRICT"), nullable=True)
    measured_after_entry_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("supplier_quota_ledger.id", ondelete="RESTRICT"), nullable=True)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    revision: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)


class SupplierWeightSample(Base):
    """Percent of a weekly window one run consumed per hour, from the measurements around it."""

    __tablename__ = "supplier_weight_samples"
    __table_args__ = (
        UniqueConstraint("run_charge_id", name="uq_supplier_weight_samples_charge"),
        CheckConstraint("run_hours > 0", name="ck_supplier_weight_samples_hours"),
        Index("ix_supplier_weight_samples_account_entry", "account_id", "catalog_entry_id", "id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False)
    catalog_entry_id: Mapped[int] = mapped_column(
        ForeignKey("agent_model_catalog_entries.id", ondelete="RESTRICT"), nullable=False)
    run_charge_id: Mapped[int] = mapped_column(ForeignKey("supplier_run_charges.id", ondelete="RESTRICT"),
                                               nullable=False)
    run_id: Mapped[Optional[int]] = mapped_column(ForeignKey("agent_runs.id", ondelete="SET NULL"), nullable=True)
    window_key: Mapped[str] = mapped_column(String(60), nullable=False)
    used_before: Mapped[Decimal] = mapped_column(Amount(), nullable=False)
    used_after: Mapped[Decimal] = mapped_column(Amount(), nullable=False)
    run_hours: Mapped[Decimal] = mapped_column(Amount(), nullable=False)
    sample: Mapped[Decimal] = mapped_column(Amount(), nullable=False)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)


WEIGHT_SOURCES = ("measured", "person")


class SupplierModelSetting(Base):
    """How fast one catalog model (and effort) consumes an account's quota, per hour of planned work.

    ``weight_per_hour`` is the weight in use: the person-entered weight while
    one is set, else the median of the model's last measured samples once there
    are enough of them, else null (the model is still learning).
    """

    __tablename__ = "supplier_model_settings"
    __table_args__ = (
        UniqueConstraint("account_id", "catalog_entry_id", name="uq_supplier_model_settings_account_entry"),
        CheckConstraint(f"weight_source IS NULL OR weight_source IN ({_quoted(WEIGHT_SOURCES)})",
                        name="ck_supplier_model_settings_source"),
        CheckConstraint("(weight_per_hour IS NULL) = (weight_source IS NULL)",
                        name="ck_supplier_model_settings_weight_source"),
        CheckConstraint("weight_per_hour IS NULL OR weight_per_hour > 0", name="ck_supplier_model_settings_weight"),
        CheckConstraint("person_weight IS NULL OR person_weight > 0", name="ck_supplier_model_settings_person_weight"),
        CheckConstraint("measured_weight IS NULL OR measured_weight >= 0",
                        name="ck_supplier_model_settings_measured_weight"),
        CheckConstraint("revision >= 1", name="ck_supplier_model_settings_revision"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False)
    catalog_entry_id: Mapped[int] = mapped_column(
        ForeignKey("agent_model_catalog_entries.id", ondelete="RESTRICT"), nullable=False)
    weight_per_hour: Mapped[Optional[Decimal]] = mapped_column(Amount(), nullable=True)
    weight_source: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    person_weight: Mapped[Optional[Decimal]] = mapped_column(Amount(), nullable=True)
    # The median of the last measured samples (the suggested weight), and how many samples there were.
    measured_weight: Mapped[Optional[Decimal]] = mapped_column(Amount(), nullable=True)
    sample_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default=text("0"))
    default_target_utilization_percent: Mapped[Optional[Decimal]] = mapped_column(Amount(), nullable=True)
    revision: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)


HOLD_REASONS = ("weekly_exhausted",)
LIMIT_KINDS = ("total", "allocation", "weekly")


class SupplierCostAllocation(Base):
    """An API agent's share of its account's month total, set by a person; the shares never sum above the total."""

    __tablename__ = "supplier_cost_allocations"
    __table_args__ = (
        UniqueConstraint("account_id", "actor_id", name="uq_supplier_cost_allocations_account_actor"),
        CheckConstraint("amount >= 0", name="ck_supplier_cost_allocations_amount"),
        CheckConstraint("revision >= 1", name="ck_supplier_cost_allocations_revision"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False)
    actor_id: Mapped[int] = mapped_column(ForeignKey("agent_actors.id", ondelete="CASCADE"), nullable=False,
                                          index=True)
    # Per billing month, in the account's currency.
    amount: Mapped[Decimal] = mapped_column(Amount(), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    revision: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    set_by_principal_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("principals.id", ondelete="RESTRICT"), nullable=True)
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)


class SupplierDispatchHold(Base):
    """No new work for a subscription account's agents while a weekly window is used up, until it resets."""

    __tablename__ = "supplier_dispatch_holds"
    __table_args__ = (
        UniqueConstraint("window_state_id", "reason", name="uq_supplier_dispatch_holds_state_reason"),
        CheckConstraint(f"reason IN ({_quoted(HOLD_REASONS)})", name="ck_supplier_dispatch_holds_reason"),
        Index("ix_supplier_dispatch_holds_account", "account_id", "until"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False)
    window_state_id: Mapped[int] = mapped_column(
        ForeignKey("supplier_quota_window_states.id", ondelete="RESTRICT"), nullable=False)
    reason: Mapped[str] = mapped_column(String(40), nullable=False)
    # The window's measured reset: the hold ends by itself then.
    until: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    # Set when a later measurement of the same instance shows the window below its limit again.
    lifted_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime(), nullable=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)


class SupplierLimitNotice(Base):
    """One notice per window instance and limit reached, naming whom it was sent to."""

    __tablename__ = "supplier_limit_notices"
    __table_args__ = (
        UniqueConstraint("window_state_id", "limit_ref", name="uq_supplier_limit_notices_state_limit"),
        CheckConstraint(f"limit_kind IN ({_quoted(LIMIT_KINDS)})", name="ck_supplier_limit_notices_kind"),
        Index("ix_supplier_limit_notices_account", "account_id", "id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False)
    window_state_id: Mapped[int] = mapped_column(
        ForeignKey("supplier_quota_window_states.id", ondelete="RESTRICT"), nullable=False)
    limit_kind: Mapped[str] = mapped_column(String(20), nullable=False)
    # ``total``, ``allocation:<actor id>`` or ``weekly:<window key>``: one notice each per window instance.
    limit_ref: Mapped[str] = mapped_column(String(80), nullable=False)
    actor_id: Mapped[Optional[int]] = mapped_column(ForeignKey("agent_actors.id", ondelete="SET NULL"), nullable=True)
    # The amounts when the limit was reached, and the PM actors and admins it was sent to.
    details: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)



class IterationModelTarget(Base):
    """An iteration's planning target for one catalog model on one supplier account, set by a planner.

    ``target_utilization_percent`` is the model's share of the account's projected
    quota over the iteration (the "target" of the approved planning rule). Without
    a row the model's whole projected quota is its share. How much of the share the
    scheduler fills is the model's default target utilization on the account.
    """

    __tablename__ = "iteration_model_targets"
    __table_args__ = (
        UniqueConstraint("iteration_id", "account_id", "catalog_entry_id",
                         name="uq_iteration_model_targets_iteration_account_model"),
        CheckConstraint("target_utilization_percent IS NULL OR (target_utilization_percent > 0"
                        " AND target_utilization_percent <= 100)",
                        name="ck_iteration_model_targets_percent"),
        CheckConstraint("revision >= 1", name="ck_iteration_model_targets_revision"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    iteration_id: Mapped[int] = mapped_column(ForeignKey("iterations.id", ondelete="CASCADE"), nullable=False,
                                              index=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("supplier_accounts.id", ondelete="RESTRICT"), nullable=False)
    catalog_entry_id: Mapped[int] = mapped_column(
        ForeignKey("agent_model_catalog_entries.id", ondelete="RESTRICT"), nullable=False)
    # Null once cleared: the row stays so its revision keeps counting up.
    target_utilization_percent: Mapped[Optional[Decimal]] = mapped_column(Amount(), nullable=True)
    revision: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    set_by_principal_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("principals.id", ondelete="RESTRICT"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)

SUPPLIER_QUOTA_TABLES = frozenset({
    SupplierAccount.__tablename__,
    SupplierQuotaWindow.__tablename__,
    SupplierQuotaWindowState.__tablename__,
    SupplierQuotaLedgerEntry.__tablename__,
    SupplierRunCharge.__tablename__,
    SupplierWeightSample.__tablename__,
    SupplierModelSetting.__tablename__,
    SupplierCostAllocation.__tablename__,
    SupplierDispatchHold.__tablename__,
    SupplierLimitNotice.__tablename__,
    IterationModelTarget.__tablename__,
})
