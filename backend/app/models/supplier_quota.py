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

SUPPLIER_QUOTA_TABLES = frozenset({
    SupplierAccount.__tablename__,
    SupplierQuotaWindow.__tablename__,
    SupplierQuotaWindowState.__tablename__,
    SupplierQuotaLedgerEntry.__tablename__,
})
