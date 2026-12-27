"""Supplier accounts, their quota windows, agent measurements and the append-only quota ledger.

Every change of a window state, and every configuration change of an account,
adds exactly one ledger entry naming the principal, and runs while the account
row is locked (``lock_supplier_account``), so concurrent changes of one account
serialize and none is lost.

Window resets are lazy: once ``now`` reaches a state's ``resets_at``, reads show
the next instance (used 0, ``source: window_reset``) without writing; the next
write of that window materializes the instance and a ``window_reset`` entry that
closes the old one.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any, Optional
from uuid import uuid4

from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError

from app.authority import AGENT_TASK_WRITE_SCOPES, SUPPLIER_MEASUREMENT_GRANT, AuthorityError, internal_authority
from app.commands import atomic_command
from app.refusal_next_steps import next_step_for
from app.services.agent_service import actor_has_scope
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry, AgentRun
from app.models.supplier_quota import (
    AMOUNT_SCALE,
    SupplierAccount,
    SupplierQuotaLedgerEntry,
    SupplierQuotaWindow,
    SupplierQuotaWindowState,
)
from app.schemas.supplier_quota import (
    SupplierAccountCreate,
    SupplierAccountMerge,
    SupplierAccountUpdate,
    SupplierActorLink,
    SupplierCorrectionCreate,
    SupplierObservationCreate,
    SupplierQuotaMeasurement,
    SupplierWindowUpdate,
)
from app.utils.time import as_utc, utc_now

WEEK = timedelta(days=7)
STALE_AFTER = timedelta(hours=24)
# A measured reset this much later than the stored one means the supplier reset the window early.
EARLY_RESET = timedelta(days=1)
# A reset this close to the stored one is the same reset: providers round reset times to the hour.
RESET_CORRECTION = timedelta(hours=1)
# A reading that ends later than this after it was taken is no five-hour session window. The sixth hour
# leaves room for rounded resets and clock differences.
SESSION_REACH = timedelta(hours=6)
# Why a measurement is only kept for the record; the receipt and the ledger entry name it.
NEWER_READING_RECORDED = "newer_reading_recorded"
POSSIBLE_SESSION_WINDOW = "possible_session_window"
SUPERSEDED_REASONS = (NEWER_READING_RECORDED, POSSIBLE_SESSION_WINDOW)
MAX_RESET_AHEAD = timedelta(days=31)
MAX_SESSION_LIMIT_AHEAD = timedelta(days=7)
MAX_WINDOWS_PER_ACCOUNT = 10
CLOCK_SKEW = timedelta(minutes=5)
HUNDRED = Decimal("100")
ZERO = Decimal("0")
SUBSCRIPTION_WINDOW = "weekly"
API_WINDOW = "month"
MEASUREMENT_AUTHORIZATION = SUPPLIER_MEASUREMENT_GRANT
# Every agent reports the usage its own harness shows. Each role preset holds one of
# these (worker: work:execute, verifier: verification:write, PM: planning:write), and
# all are write scopes, so the report is fenced as a mutation in maintenance mode.
# The REST measurement route and the MCP report tool both require one of them.
QUOTA_REPORT_SCOPES = ("work:execute", "verification:write", *AGENT_TASK_WRITE_SCOPES)

FULL, AGENT, PERCENT, WORKER = "full", "agent", "percent", "worker"


class SupplierQuotaError(RuntimeError):
    """A refusal with a stable code, an HTTP status and the context needed to act on it."""

    def __init__(self, code: str, message: str, status: int = 409, **context: Any):
        self.code, self.status, self.context = code, status, context
        super().__init__(message)

    def detail(self) -> dict[str, Any]:
        return {"code": self.code, "message": str(self), **self.context}


def quota_report_scope_refusal() -> SupplierQuotaError:
    """The refusal of an agent that holds none of QUOTA_REPORT_SCOPES, the same over REST and MCP."""
    return SupplierQuotaError(
        "agent_permission_denied",
        f"Missing required scope; expected one of: {', '.join(QUOTA_REPORT_SCOPES)}",
        403,
        next_step=next_step_for("agent_permission_denied", variant="report_quota_scope"),
    )


def require_quota_report_scope(actor: AgentActor) -> None:
    """Refuse an agent that holds none of QUOTA_REPORT_SCOPES, with the same code over REST and MCP."""
    if not any(actor_has_scope(actor, scope) for scope in QUOTA_REPORT_SCOPES):
        raise quota_report_scope_refusal()


def _amount(value: Decimal) -> Decimal:
    return Decimal(value).quantize(AMOUNT_SCALE)


def _json(value: Any) -> Any:
    if isinstance(value, Decimal):
        return format(_amount(value), "f")
    if isinstance(value, datetime):
        return as_utc(value).isoformat()
    if isinstance(value, dict):
        return {key: _json(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json(item) for item in value]
    return value


def _add_months(value: datetime, months: int) -> datetime:
    years, month = divmod(value.month - 1 + months, 12)
    return value.replace(year=value.year + years, month=month + 1)


# The state a reader must act on first when several windows apply.
OBSERVATION_ORDER = ("exhausted", "unavailable", "paused", "reset", "expired", "current")
CONFIDENCE = {"measured": "measured", "person": "person", "estimated": "estimated", "window_reset": "assumed"}


def quota_observation(state: str, reason: Optional[str] = None, next_action: str = "none",
                      **values: Any) -> dict[str, Any]:
    """One observation in the shape every capacity read returns; what is not known stays null."""
    return {"state": state, "reason": reason, "confidence": "none", "source": None, "observed_at": None,
            "age_seconds": None, "expires_at": None, "resets_at": None, "window_key": None, "revision": None,
            "next_action": next_action, **values}


def reading_effect(recorded_reset: datetime, recorded_used: Decimal, observed_at: datetime, resets_at: datetime,
                   used: Decimal) -> str:
    """What a reading, not older than the recorded one, does to the recorded window. The host check uses the same rule.

    A session window sent as the weekly one always ends soon after it was read.
    Such a reading may add use, but never lower it: ``superseded``. It also never
    shortens the recorded window: ``keep_reset``. Every other reading sets use
    and reset: ``apply``.
    """
    if (observed_at >= recorded_reset or resets_at > observed_at + SESSION_REACH
            or abs(resets_at - recorded_reset) <= RESET_CORRECTION):
        return "apply"
    if used < recorded_used:
        return "superseded"
    return "keep_reset" if resets_at < recorded_reset else "apply"


def observe_window(account: SupplierAccount, window: SupplierQuotaWindow, view: Optional[dict], now: datetime,
                   hold_end: Optional[datetime]) -> dict[str, Any]:
    """What one window's recorded reading allows, from its ``_state_view`` with amounts.

    ``hold_end`` is the end of the window's latest dispatch hold. WorkChord knows
    only what was recorded: ``current`` says that the reading is valid, never
    that the provider shows no newer figure.
    """
    facts: dict[str, Any] = {"window_key": window.key}
    if account.state != "active":
        return quota_observation("unavailable", "supplier_account_disabled", "link_account", **facts)
    if view is None:
        return quota_observation("unavailable", "quota_not_measured", "report_reading", **facts)
    facts.update(resets_at=view["resets_at"], revision=view["revision"])
    seen = {key: view[key] for key in ("source", "observed_at", "age_seconds")}
    if account.kind == "api":
        from app.services.supplier_limit_service import SUPPLIER_COST_LIMIT_REACHED, default_min_reservation

        # WorkChord's own bookings against the total a person set: no provider reading that could expire.
        facts.update(confidence="booked", **(seen if view["source"] == "person" and view["observed_at"] else {}))
        if view["remaining"] < default_min_reservation(account, window.quota_limit):
            return quota_observation("exhausted", SUPPLIER_COST_LIMIT_REACHED, "review_cost_limit", **facts)
        return quota_observation("current", **facts)
    # Nothing was observed in an instance that only follows from a passed reset.
    assumed = view["source"] == "window_reset"
    facts.update({"source": "window_reset"} if assumed else seen, confidence=CONFIDENCE[view["source"]])
    if hold_end is not None and hold_end > now:
        # The server refuses this work until then, also when an early reset opened a new window since.
        return quota_observation("exhausted", "supplier_quota_exhausted", "wait_for_reset",
                                 **facts, expires_at=hold_end)
    if view["used"] >= window.quota_limit:
        # Used-up quota does not return before the reset, however old the reading is.
        return quota_observation("exhausted", "supplier_quota_exhausted", "wait_for_reset",
                                 **facts, expires_at=view["resets_at"])
    if assumed:
        return quota_observation("reset", "quota_window_reset", "report_reading", **facts)
    if view["observed_at"] is None:
        return quota_observation("unavailable", "quota_not_measured", "report_reading", **facts)
    facts["expires_at"] = min(view["resets_at"], view["observed_at"] + STALE_AFTER)
    if view["stale"]:
        return quota_observation("expired", "quota_reading_expired", "report_reading", **facts)
    if view["remaining"] <= 0:
        return quota_observation("exhausted", "quota_reserved_by_open_work", "report_reading", **facts)
    return quota_observation("current", "newer_reading_unknown", **facts)


def worst_observation(observations: list[dict[str, Any]]) -> dict[str, Any]:
    """The observation that decides: the worst state, then the longest exhaustion or the reading that ends first."""
    def urgency(item: dict[str, Any]) -> tuple[int, float]:
        ends = item["expires_at"].timestamp() if item["expires_at"] is not None else float("inf")
        return OBSERVATION_ORDER.index(item["state"]), (-ends if item["state"] == "exhausted" else ends)

    return min(observations, key=urgency)


def month_bounds(at: datetime, cycle_day: Optional[int]) -> tuple[datetime, datetime]:
    """The billing month containing ``at``: calendar month in UTC, or from ``cycle_day`` (1-28)."""
    at = as_utc(at)
    start = datetime(at.year, at.month, cycle_day or 1, tzinfo=UTC)
    if at < start:
        start = _add_months(start, -1)
    return start, _add_months(start, 1)


def next_instance(account: SupplierAccount, state: SupplierQuotaWindowState, at: datetime) -> tuple[datetime, datetime]:
    """Bounds of the instance containing ``at`` after ``state`` has reset."""
    if account.kind == "api":
        return month_bounds(at, account.billing_cycle_day)
    resets_at = as_utc(state.resets_at)
    periods = (as_utc(at) - resets_at) // WEEK + 1
    resets_at = resets_at + periods * WEEK
    return resets_at - WEEK, resets_at


async def lock_supplier_account(db, account_id: int) -> SupplierAccount:
    """Lock the account row for the rest of the transaction and return it freshly read.

    Every change to an account, its windows, window states or ledger runs under
    this lock, so parallel writers of one account serialize. PostgreSQL takes a
    row lock; SQLite takes its single writer lock with a no-op write.
    """
    await db.flush()
    if db.bind.dialect.name == "postgresql":
        account = await db.scalar(select(SupplierAccount).where(SupplierAccount.id == account_id)
                                  .with_for_update().execution_options(populate_existing=True))
    else:
        with internal_authority(db):
            # A no-op write: it changes nothing and only reserves SQLite's writer lock.
            await db.execute(update(SupplierAccount).where(SupplierAccount.id == account_id)
                             .values(id=SupplierAccount.id).execution_options(synchronize_session=False))
        account = await db.scalar(select(SupplierAccount).where(SupplierAccount.id == account_id)
                                  .execution_options(populate_existing=True))
    if account is None:
        raise LookupError("Supplier account not found")
    return account


async def lock_actors(db, actor_ids) -> dict[int, AgentActor]:
    """Lock agent actor rows, in id order, for the rest of the transaction and return them freshly read.

    Usage reports and run starts lock the actor (and its task and run) before
    the supplier account; every supplier path that writes an actor locks it
    here first, so no two transactions take the two locks in opposite order.
    The lock is ``FOR NO KEY UPDATE``: it serializes with other actor writers
    but not with rows that merely reference the actor (a new run), so a
    transaction that already inserted a run can still take it.
    """
    ids = sorted({actor_id for actor_id in actor_ids if actor_id is not None})
    if not ids:
        return {}
    await db.flush()
    with internal_authority(db):
        if db.bind.dialect.name == "sqlite":
            # FOR UPDATE is ignored by SQLite. Acquire the writer slot before reading the links.
            await db.execute(update(AgentActor).where(AgentActor.id.in_(ids)).values(id=AgentActor.id)
                             .execution_options(synchronize_session=False))
        actors = (await db.scalars(select(AgentActor).where(AgentActor.id.in_(ids)).order_by(AgentActor.id)
                                   .with_for_update(key_share=True).execution_options(populate_existing=True))).all()
    return {actor.id: actor for actor in actors}


def read_access(authority, *, worker_ok: bool = False) -> str:
    """full (operators, trusted local), agent (PM readers: amounts, ledger without principal), percent (people)."""
    if authority is None:
        return FULL
    if authority.kind == "agent":
        if not authority.scopes.intersection({"planning:read", "team:read", "admin"}):
            if worker_ok:
                return WORKER
            raise AuthorityError("agent_scope_required", "Reading supplier accounts needs planning:read or team:read.")
        return FULL if authority.operator else AGENT
    if authority.operator or authority.is_local_person and not authority.read_only:
        return FULL
    if authority.is_local_person or authority.kind == "human" and (
            authority.workspace_role is not None
            or any(authority.allows(project_id, "read") for project_id in authority.projects)):
        # Planning readers: workspace members and people who can read at least one project.
        return PERCENT
    raise AuthorityError()


def require_admin(authority) -> None:
    """Supplier writes follow the shared workspace admin rule; an internal call (no authority) passes.

    A trusted-local browser is admin only once its session is confirmed with a
    local admin code and the write carries the session's CSRF token.
    """
    if authority is None:
        return
    from app.http_authority import require_workspace_admin_authority
    require_workspace_admin_authority(authority)


class SupplierQuotaService:
    def __init__(self, db):
        self.db = db
        self._touched: set[int] = set()

    # ------------------------------------------------------------------ helpers
    @property
    def _authority(self):
        return self.db.info.get("authority")

    def _principal_id(self) -> Optional[int]:
        authority = self._authority
        return authority.principal_id if authority is not None else None

    def _touch(self, account: SupplierAccount) -> None:
        if account.id not in self._touched:
            self._touched.add(account.id)
            account.revision += 1

    def _entry(self, account: SupplierAccount, kind: str, amount: Decimal = ZERO, *,
               state: Optional[SupplierQuotaWindowState] = None, used_after: Optional[Decimal] = None,
               source_ref: Optional[str] = None, actor_id: Optional[int] = None, run_id: Optional[int] = None,
               reason: Optional[str] = None, details: Optional[dict[str, Any]] = None) -> SupplierQuotaLedgerEntry:
        entry = SupplierQuotaLedgerEntry(
            account_id=account.id, window_state_id=state.id if state is not None else None, kind=kind,
            amount=_amount(amount), used_after=_amount(used_after) if used_after is not None else None,
            source_ref=source_ref or f"{kind}:{uuid4().hex}", actor_id=actor_id, run_id=run_id,
            principal_id=self._principal_id(), reason=reason, details=_json(details or {}), estimate=False,
        )
        self.db.add(entry)
        self._touch(account)
        return entry

    async def _account(self, account_id: int) -> SupplierAccount:
        account = await self.db.get(SupplierAccount, account_id)
        if account is None:
            raise LookupError("Supplier account not found")
        return account

    async def _windows(self, account_id: int) -> list[SupplierQuotaWindow]:
        return list((await self.db.scalars(select(SupplierQuotaWindow).where(
            SupplierQuotaWindow.account_id == account_id).order_by(SupplierQuotaWindow.key))).all())

    async def _window(self, account: SupplierAccount, key: str) -> SupplierQuotaWindow:
        window = await self.db.scalar(select(SupplierQuotaWindow).where(
            SupplierQuotaWindow.account_id == account.id, SupplierQuotaWindow.key == key))
        if window is None:
            raise SupplierQuotaError("supplier_window_not_found", f"The account has no window {key}.", 404,
                                     window_key=key)
        return window

    async def _window_capacity(self, account: SupplierAccount) -> None:
        """Refuse a new window key once the account has the most windows it may keep."""
        count = await self.db.scalar(select(func.count()).select_from(SupplierQuotaWindow).where(
            SupplierQuotaWindow.account_id == account.id))
        if count >= MAX_WINDOWS_PER_ACCOUNT:
            raise SupplierQuotaError("supplier_window_limit_reached",
                                     f"An account keeps at most {MAX_WINDOWS_PER_ACCOUNT} windows.", 422,
                                     limit=MAX_WINDOWS_PER_ACCOUNT)

    async def _latest_state(self, window_id: int) -> Optional[SupplierQuotaWindowState]:
        return await self.db.scalar(select(SupplierQuotaWindowState).where(
            SupplierQuotaWindowState.window_id == window_id).order_by(
            SupplierQuotaWindowState.starts_at.desc(), SupplierQuotaWindowState.id.desc()).limit(1))

    async def _new_state(self, window: SupplierQuotaWindow, starts_at: datetime, resets_at: datetime, *,
                         source: str, observed_at: Optional[datetime], used: Decimal = ZERO,
                         reserved: Decimal = ZERO) -> SupplierQuotaWindowState:
        state = SupplierQuotaWindowState(window_id=window.id, starts_at=starts_at, resets_at=resets_at,
                                         used=_amount(used), estimated=ZERO, reserved=_amount(reserved),
                                         last_source=source, last_observed_at=observed_at, revision=1)
        self.db.add(state)
        await self.db.flush()
        return state

    async def _close(self, account: SupplierAccount, window: SupplierQuotaWindow, closed: SupplierQuotaWindowState,
                     starts_at: datetime, resets_at: datetime, *, actor_id: Optional[int] = None,
                     details: Optional[dict[str, Any]] = None) -> SupplierQuotaWindowState:
        carried = closed.reserved if account.kind == "api" else ZERO
        state = await self._new_state(window, starts_at, resets_at, source="window_reset", observed_at=starts_at,
                                      reserved=carried)
        self._entry(account, "window_reset", -(closed.used + closed.estimated), state=state, used_after=ZERO,
                    source_ref=f"reset:{closed.id}", actor_id=actor_id, details={
                        "window_key": window.key, "closed_state_id": closed.id, "closed_starts_at": closed.starts_at,
                        "closed_resets_at": closed.resets_at, "closed_used": closed.used,
                        "closed_estimated": closed.estimated, "carried_reserved": carried, **(details or {})})
        return state

    async def current_state(self, account: SupplierAccount, window: SupplierQuotaWindow, at: datetime, *,
                            actor_id: Optional[int] = None) -> Optional[SupplierQuotaWindowState]:
        """The window's instance containing ``at``, materializing a passed reset. Call under the account lock."""
        state = await self._latest_state(window.id)
        if state is None or as_utc(at) < as_utc(state.resets_at):
            return state
        starts_at, resets_at = next_instance(account, state, at)
        return await self._close(account, window, state, starts_at, resets_at, actor_id=actor_id)

    async def _set_actor(self, actor_id: int, **values: Any) -> None:
        """Change only the supplier columns of an actor; callers check who may."""
        await self.db.flush()
        with internal_authority(self.db):
            actor = await self.db.get(AgentActor, actor_id)
            for key, value in values.items():
                setattr(actor, key, value)
            await self.db.flush()

    # ------------------------------------------------------------------ reads
    def _state_view(self, account: SupplierAccount, window: SupplierQuotaWindow,
                    state: Optional[SupplierQuotaWindowState], now: datetime, amounts: bool) -> Optional[dict]:
        if state is None:
            return None
        reset_pending = now >= as_utc(state.resets_at)
        if reset_pending:
            starts_at, resets_at = next_instance(account, state, now)
            used, estimated = ZERO, ZERO
            reserved = state.reserved if account.kind == "api" else ZERO
            source, observed_at, revision = "window_reset", starts_at, None
        else:
            starts_at, resets_at = as_utc(state.starts_at), as_utc(state.resets_at)
            used, estimated, reserved = state.used, state.estimated, state.reserved
            source, revision = state.last_source, state.revision
            observed_at = as_utc(state.last_observed_at) if state.last_observed_at else None
        limit = window.quota_limit
        remaining = limit - used - estimated - reserved
        used_percent = _amount((limit - remaining) * HUNDRED / limit)
        age = int((now - observed_at).total_seconds()) if observed_at is not None else None
        hidden = not amounts and account.kind == "api"
        return {
            "starts_at": starts_at, "resets_at": resets_at,
            "used": None if hidden else used, "estimated": None if hidden else estimated,
            "reserved": None if hidden else reserved, "remaining": None if hidden else _amount(remaining),
            "used_percent": used_percent, "remaining_percent": _amount(HUNDRED - used_percent),
            "source": source, "observed_at": observed_at, "age_seconds": age,
            "stale": observed_at is None or now - observed_at > STALE_AFTER,
            "reset_pending": reset_pending, "revision": revision,
        }

    async def account_view(self, account: SupplierAccount, *, access: str = FULL,
                           now: Optional[datetime] = None, viewer: Optional[AgentActor] = None) -> dict[str, Any]:
        now = as_utc(now or utc_now())
        worker = access == WORKER
        if worker:
            access = PERCENT
        amounts = access != PERCENT
        from app.services.supplier_limit_service import SupplierLimitService
        windows = []
        rows = await self._windows(account.id)
        hold_ends = await SupplierLimitService(self.db, self).hold_ends([window.id for window in rows])
        for window in rows:
            state = await self._latest_state(window.id)
            windows.append({
                "key": window.key, "applies_to": list(window.applies_to or []),
                "limit": window.quota_limit if amounts or account.kind != "api" else None,
                "revision": window.revision, "state": self._state_view(account, window, state, now, amounts),
                "observation": observe_window(account, window, self._state_view(account, window, state, now, True),
                                              now, hold_ends.get(window.id)),
            })
        actors = (await self.db.scalars(select(AgentActor).where(AgentActor.supplier_account_id == account.id)
                                        .order_by(AgentActor.id))).all()
        hidden_charge = not amounts and account.kind == "api"
        from app.services.supplier_run_service import SupplierRunService
        flagged = None if not amounts else await SupplierRunService(self.db, self).flag_counts(account.id, now)
        limits = await SupplierLimitService(self.db, self).view(account, access=access, now=now)
        view = {
            **limits,
            "min_reservation": None if hidden_charge else account.min_reservation,
            "id": account.id, "key": account.key, "name": account.name, "provider": account.provider,
            "harness": account.harness, "kind": account.kind, "quota_unit": account.quota_unit,
            "currency": account.currency, "billing_cycle_day": account.billing_cycle_day,
            "default_target_utilization_percent": account.default_target_utilization_percent,
            "default_run_percent": account.default_run_percent,
            "default_run_charge": None if hidden_charge else account.default_run_charge,
            "state": account.state, "created_by": account.created_by, "revision": account.revision,
            "flagged_runs": flagged,
            "created_at": account.created_at, "updated_at": account.updated_at, "amounts_visible": amounts,
            "windows": windows,
            "actors": [{"id": actor.id, "name": actor.name, "display_name": actor.display_name,
                        "enabled": actor.enabled, "session_limited_until": self.session_limit(actor, now),
                        "assignment_source": actor.supplier_account_assignment_source or "unknown"}
                       for actor in actors],
        }
        return await self._worker_view(account, view, viewer, now) if worker else view

    async def _worker_view(self, account: SupplierAccount, view: dict[str, Any], viewer: Optional[AgentActor],
                           now: datetime) -> dict[str, Any]:
        """What a worker sees of its account: itself, the windows for its models, its own allocation and refusals."""
        if viewer is None:
            raise AuthorityError("agent_scope_required", "A worker reads only its own supplier data.")
        keys = set((await self.db.scalars(
            select(AgentModelCatalogEntry.key).join(AgentModelBinding,
                                                    AgentModelBinding.model_catalog_id == AgentModelCatalogEntry.id)
            .where(AgentModelBinding.actor_id == viewer.id, AgentModelBinding.enabled.is_(True)))).all())
        view["windows"] = [window for window in view["windows"]
                           if not window["applies_to"] or keys.intersection(window["applies_to"])]
        view["actors"] = [item for item in view["actors"] if item["id"] == viewer.id]
        view.update(flagged_runs=None, min_reservation=None, default_run_charge=None)
        from app.services.supplier_limit_service import SupplierLimitService
        limits = await SupplierLimitService(self.db, self).view(account, access=AGENT, now=now)
        view["limit_notices"] = [notice for notice in limits["limit_notices"] if notice["actor_id"] == viewer.id]
        cost = limits["cost_limits"]
        if cost is not None:
            own = [{**item, "share_of_total_percent": None}
                   for item in cost["allocations"] if item["actor_id"] == viewer.id]
            cost = {**cost, "total": None, "spent": None, "reserved": None, "remaining": None,
                    "min_reservation": None, "allocated": None, "unallocated": None,
                    "spent_percent": None, "reserved_percent": None, "allocated_percent": None,
                    "allocations": own}
        view["cost_limits"] = cost
        return view

    @staticmethod
    def session_limit(actor: AgentActor, now: Optional[datetime] = None) -> Optional[datetime]:
        """The reported session limit while it lasts; a passed limit reads as cleared."""
        if actor.session_limited_until is None:
            return None
        until = as_utc(actor.session_limited_until)
        return until if until > as_utc(now or utc_now()) else None

    async def list_accounts(self, *, access: str = FULL) -> list[dict[str, Any]]:
        with internal_authority(self.db):
            accounts = (await self.db.scalars(select(SupplierAccount).order_by(SupplierAccount.key))).all()
            return [await self.account_view(account, access=access) for account in accounts]

    async def get_account(self, account_id: int, *, access: str = FULL) -> dict[str, Any]:
        with internal_authority(self.db):
            return await self.account_view(await self._account(account_id), access=access)

    async def ledger(self, account_id: int, *, access: str = FULL, before_id: Optional[int] = None,
                     limit: int = 50) -> dict[str, Any]:
        if access == PERCENT:
            raise AuthorityError("ledger_read_not_permitted", "The quota ledger is visible to operators and PM agents.")
        with internal_authority(self.db):
            await self._account(account_id)
            query = select(SupplierQuotaLedgerEntry, SupplierQuotaWindow.key).outerjoin(
                SupplierQuotaWindowState, SupplierQuotaWindowState.id == SupplierQuotaLedgerEntry.window_state_id,
            ).outerjoin(SupplierQuotaWindow, SupplierQuotaWindow.id == SupplierQuotaWindowState.window_id).where(
                SupplierQuotaLedgerEntry.account_id == account_id)
            if before_id is not None:
                query = query.where(SupplierQuotaLedgerEntry.id < before_id)
            rows = (await self.db.execute(query.order_by(SupplierQuotaLedgerEntry.id.desc()).limit(limit + 1))).all()
        items = []
        for entry, window_key in rows[:limit]:
            items.append({
                "id": entry.id, "account_id": entry.account_id, "window_key": window_key,
                "window_state_id": entry.window_state_id, "kind": entry.kind, "amount": entry.amount,
                "used_after": entry.used_after, "source_ref": entry.source_ref, "run_id": entry.run_id,
                "actor_id": entry.actor_id, "catalog_entry_id": entry.catalog_entry_id, "estimate": entry.estimate,
                "price_snapshot": entry.price_snapshot,
                "principal_id": entry.principal_id if access == FULL else None,
                "reason": entry.reason, "details": entry.details or {}, "created_at": entry.created_at,
            })
        has_more = len(rows) > limit
        return {"items": items, "has_more": has_more, "next_before_id": items[-1]["id"] if has_more else None,
                "limit": limit}

    async def resolve(self, *, actor_id: Optional[int] = None, catalog_key: Optional[str] = None) -> dict[str, Any]:
        """Which single account an actor or a catalog model draws on, or why there is none."""
        if (actor_id is None) == (catalog_key is None):
            raise SupplierQuotaError("supplier_resolution_target", "Name exactly one actor or catalog key.", 422)
        with internal_authority(self.db):
            if actor_id is not None:
                actor = await self.db.get(AgentActor, actor_id)
                if actor is None:
                    raise LookupError("Agent actor not found")
                account = await self.db.get(SupplierAccount, actor.supplier_account_id) if actor.supplier_account_id else None
                reason = None
                if account is None:
                    reason = "supplier_account_unlinked" if actor.supplier_account_opt_out else "supplier_account_not_set"
                return {"status": "set" if account else "none", "reason": reason, "actor_id": actor.id,
                        "account_id": account.id if account else None, "account_key": account.key if account else None,
                        "candidates": [], "session_limited_until": self.session_limit(actor)}
            key = catalog_key.strip().lower()
            entry = await self.db.scalar(select(AgentModelCatalogEntry).where(AgentModelCatalogEntry.key == key))
            if entry is None:
                raise LookupError("Catalog entry not found")
            if entry.local_first:
                return {"status": "none", "reason": "local_model", "catalog_key": entry.key, "account_id": None,
                        "account_key": None, "candidates": []}
            rows = (await self.db.execute(
                select(SupplierAccount.id, SupplierAccount.key, func.count(AgentActor.id))
                .join(AgentActor, AgentActor.supplier_account_id == SupplierAccount.id)
                .join(AgentModelBinding, AgentModelBinding.actor_id == AgentActor.id)
                .where(AgentModelBinding.model_catalog_id == entry.id, AgentModelBinding.enabled.is_(True),
                       AgentActor.enabled.is_(True), SupplierAccount.state == "active")
                .group_by(SupplierAccount.id, SupplierAccount.key).order_by(SupplierAccount.key))).all()
        candidates = [{"account_id": row[0], "account_key": row[1], "actor_count": row[2]} for row in rows]
        if len(candidates) == 1:
            return {"status": "set", "reason": None, "catalog_key": entry.key, "account_id": candidates[0]["account_id"],
                    "account_key": candidates[0]["account_key"], "candidates": candidates}
        return {"status": "ambiguous" if candidates else "none",
                "reason": "supplier_account_ambiguous" if candidates else "supplier_account_not_set",
                "catalog_key": entry.key, "account_id": None, "account_key": None, "candidates": candidates}

    # ------------------------------------------------------------------ agent measurement
    async def _unassigned_measurement_reason(self, actor: AgentActor, harness: Optional[str]) -> str:
        """Explain why an unassigned agent cannot update a quota window."""
        with internal_authority(self.db):
            binding = await self.db.scalar(
                select(AgentModelBinding).where(AgentModelBinding.actor_id == actor.id, AgentModelBinding.enabled.is_(True))
                .order_by(AgentModelBinding.is_default.desc(), AgentModelBinding.id).limit(1))
            entry = await self.db.get(AgentModelCatalogEntry, binding.model_catalog_id) if binding else None
            if harness is None:
                harness = await self.db.scalar(
                    select(AgentRun.harness_kind).where(AgentRun.actor_id == actor.id, AgentRun.harness_kind.is_not(None))
                    .order_by(AgentRun.id.desc()).limit(1))
        if entry is None:
            return "supplier_provider_unknown"
        if entry.local_first:
            return "local_model"
        if harness is None:
            return "supplier_harness_unknown"
        return "supplier_account_not_set"

    @atomic_command
    async def record_measurement(self, actor: AgentActor, data: SupplierQuotaMeasurement) -> dict[str, Any]:
        """Record what the authenticated agent's harness shows against its saved account."""
        require_quota_report_scope(actor)
        now = utc_now()
        observed_at = as_utc(data.observed_at)
        if observed_at > now + CLOCK_SKEW:
            raise SupplierQuotaError("supplier_measurement_in_future", "observed_at is in the future.", 422)
        for window in data.windows:
            resets_at = as_utc(window.resets_at)
            if not observed_at < resets_at <= observed_at + MAX_RESET_AHEAD:
                raise SupplierQuotaError(
                    "supplier_window_reset_invalid",
                    f"Window {window.key} must reset after observed_at and within 31 days.", 422, window_key=window.key)
        if data.session_limited_until is not None and as_utc(data.session_limited_until) > observed_at + MAX_SESSION_LIMIT_AHEAD:
            raise SupplierQuotaError("supplier_session_limit_invalid",
                                     "session_limited_until must be at most 7 days after observed_at.", 422)
        self.db.info[MEASUREMENT_AUTHORIZATION] = actor.id
        # The actor row first, then the account: the order usage reports and run starts use.
        locked = (await lock_actors(self.db, [actor.id])).get(actor.id)
        if locked is None:
            raise LookupError("Agent actor not found")
        actor = locked
        account = None
        reason = None
        if actor.supplier_account_opt_out:
            reason = "supplier_account_unlinked"
        elif actor.supplier_account_id is None:
            reason = await self._unassigned_measurement_reason(actor, data.harness)
            if reason in {"supplier_provider_unknown", "supplier_harness_unknown"} and data.windows:
                message = ("Bind a catalog model to the agent first." if reason == "supplier_provider_unknown"
                           else "Report the harness that measured the quota.")
                raise SupplierQuotaError(reason, message, 422)
        else:
            # Decide under the account lock: a concurrent unlink, merge or disable either
            # finished before this point (and is seen here) or waits for this measurement.
            account = await lock_supplier_account(self.db, actor.supplier_account_id)
            actor = await self._actor(actor.id, fresh=True)
            if actor.supplier_account_opt_out or actor.supplier_account_id is None:
                reason = "supplier_account_unlinked"
                account = None
            elif actor.supplier_account_id != account.id:
                reason = "supplier_account_changed"
                account = None
            elif actor.supplier_account_assigned_at is not None and observed_at < actor.supplier_account_assigned_at:
                reason = "supplier_measurement_before_assignment"
            elif account.state != "active":
                reason = "supplier_account_disabled"
            elif account.kind != "subscription":
                reason = "supplier_account_not_measured"
        recorded = False
        if account is not None and reason is None and data.windows:
            weekly = None
            for measured in data.windows:
                applied, kept_only = await self._apply_measured_window(account, measured, observed_at, actor.id)
                if kept_only is None:
                    recorded = True
                reason = reason or kept_only
                if measured.key == SUBSCRIPTION_WINDOW:
                    weekly = applied
            from app.services.supplier_run_service import SupplierRunService
            await SupplierRunService(self.db, self).after_measurement(account, actor.id, observed_at, weekly)
        # Multiple actors can share a meter. Only this actor's newer observation can change
        # its session stop, including when a response was lost and a report is replayed.
        last_session = actor.session_limit_observed_at
        limit = data.session_limited_until
        if limit is not None and as_utc(limit) <= min(observed_at, now):
            limit = None  # It was over when the agent looked, so the agent reports no limit.
        # A limit that has ended waits for a reading. A report without a counted window is none.
        waits = (limit is None and not recorded and actor.session_limited_until is not None
                 and self.session_limit(actor) is None)
        if (reason not in {"supplier_account_changed", "supplier_measurement_before_assignment"}
                and (last_session is None or observed_at > as_utc(last_session)) and not waits):
            await self._set_actor(actor.id, session_limited_until=limit, session_limit_observed_at=observed_at)
        view = None
        if account is not None:
            with internal_authority(self.db):
                pm = any(actor_has_scope(actor, scope) for scope in ("planning:read", "team:read", "admin"))
                view = await self.account_view(account, access=AGENT if pm else WORKER, viewer=actor)
        return {"actor_id": actor.id, "quota_recorded": recorded, "reason": reason, "next_step": next_step_for(reason),
                "account_created": False, "account": view, "session_limited_until": self.session_limit(actor)}

    async def _reset_assumed(self, state: SupplierQuotaWindowState) -> bool:
        """Whether the instance's reset only follows from a passed one: nobody measured or entered it since."""
        if state.last_source in ("window_reset", "measured"):
            return state.last_source == "window_reset"
        rows = (await self.db.execute(select(SupplierQuotaLedgerEntry.kind, SupplierQuotaLedgerEntry.details).where(
            SupplierQuotaLedgerEntry.window_state_id == state.id,
            SupplierQuotaLedgerEntry.kind.in_(("window_reset", "observation", "person_entry"))))).all()
        entries = [(kind, details or {}) for kind, details in rows]
        return (any(kind == "window_reset" and not details.get("measured_reset") for kind, details in entries)
                and not any(kind == "observation" and not details.get("superseded")
                            or kind == "person_entry" and ("resets_at" in details or "previous_resets_at" in details)
                            for kind, details in entries))

    async def _move_reset(self, state: SupplierQuotaWindowState, resets_at: datetime) -> bool:
        """Set the instance's reset. One at or before its start moves the start too, up to the instance before it."""
        if resets_at <= as_utc(state.starts_at):
            closed = await self.db.scalar(select(func.max(SupplierQuotaWindowState.resets_at)).where(
                SupplierQuotaWindowState.window_id == state.window_id, SupplierQuotaWindowState.id != state.id))
            starts_at = resets_at - WEEK if closed is None else max(resets_at - WEEK, as_utc(closed))
            if starts_at >= resets_at:
                return False
            state.starts_at = starts_at
        state.resets_at = resets_at
        return True

    async def _apply_measured_window(self, account: SupplierAccount, measured, observed_at: datetime,
                                     actor_id: int) -> tuple[Optional[SupplierQuotaLedgerEntry], Optional[str]]:
        """Set the window from the measurement.

        Returns its observation entry when it set the state, and the reason when
        it was only kept for the record. A replay answers like the first call.
        """
        source_ref = f"measurement:{actor_id}:{observed_at.isoformat()}:{measured.key}"
        used = _amount(measured.used_percent)
        resets_at = as_utc(measured.resets_at)
        record = {"window_key": measured.key, "used_percent": used, "resets_at": resets_at, "observed_at": observed_at}
        previous = await self.db.scalar(select(SupplierQuotaLedgerEntry).where(
            SupplierQuotaLedgerEntry.account_id == account.id, SupplierQuotaLedgerEntry.kind == "observation",
            SupplierQuotaLedgerEntry.source_ref == source_ref))
        if previous is not None:
            sent = previous.details or {}
            if sent.get("used_percent") != _json(used) or sent.get("resets_at") != _json(resets_at):
                raise SupplierQuotaError("supplier_measurement_conflict",
                                         f"A different measurement of {measured.key} at this time was recorded.",
                                         window_key=measured.key)
            return None, sent.get("superseded_reason") or (NEWER_READING_RECORDED if sent.get("superseded") else None)
        window = await self.db.scalar(select(SupplierQuotaWindow).where(
            SupplierQuotaWindow.account_id == account.id, SupplierQuotaWindow.key == measured.key))
        if window is None:
            await self._window_capacity(account)
            window = SupplierQuotaWindow(account_id=account.id, key=measured.key, applies_to=measured.applies_to or [],
                                         quota_limit=HUNDRED, revision=1)
            self.db.add(window)
            await self.db.flush()
            self._entry(account, "configuration", actor_id=actor_id,
                        details={"action": "window_created", "window_key": window.key, "applies_to": window.applies_to})
        state = await self._latest_state(window.id)
        superseded, effect = None, "apply"
        if state is not None:
            last = as_utc(state.last_observed_at) if state.last_observed_at else None
            if last is not None and observed_at < last:
                superseded = NEWER_READING_RECORDED
            else:
                effect = reading_effect(as_utc(state.resets_at), state.used, observed_at, resets_at, used)
                if effect == "superseded":
                    superseded = POSSIBLE_SESSION_WINDOW
        if superseded is not None:
            self._entry(account, "observation", ZERO, state=state, used_after=state.used, source_ref=source_ref,
                        actor_id=actor_id, details={**record, "superseded": True, "superseded_reason": superseded})
            return None, superseded
        if measured.applies_to is not None and sorted(measured.applies_to) != sorted(window.applies_to or []):
            self._entry(account, "configuration", actor_id=actor_id, details={
                "action": "window_changed", "window_key": window.key,
                "applies_to": [window.applies_to, measured.applies_to]})
            window.applies_to = measured.applies_to
            window.revision += 1
        if state is None:
            state = await self._new_state(window, resets_at - WEEK, resets_at, source="measured",
                                          observed_at=observed_at, used=used)
            return self._entry(account, "observation", used, state=state, used_after=used, source_ref=source_ref,
                               actor_id=actor_id, details={**record, "first_measurement": True}), None
        stored_reset = as_utc(state.resets_at)
        if observed_at >= stored_reset or resets_at >= stored_reset + EARLY_RESET:
            if observed_at < stored_reset:
                # The supplier reset the window early: the old instance ends now.
                state.resets_at = observed_at
                state.revision += 1
                starts_at = observed_at
            else:
                starts_at = max(stored_reset, resets_at - WEEK)
            state = await self._close(account, window, state, starts_at, resets_at, actor_id=actor_id,
                                      details={"measured_reset": True, "previous_resets_at": stored_reset})
            drift = used
            previous_used = ZERO
        else:
            drift = used - state.used - state.estimated
            previous_used = state.used
            record["previous_estimated"] = state.estimated
            if effect == "keep_reset" and not await self._reset_assumed(state):
                record["kept_resets_at"] = stored_reset
            elif resets_at != stored_reset:
                record["previous_resets_at"] = stored_reset
                await self._move_reset(state, resets_at)
        state.used, state.estimated = used, ZERO
        state.last_source, state.last_observed_at = "measured", observed_at
        state.revision += 1
        return self._entry(account, "observation", drift, state=state, used_after=used, source_ref=source_ref,
                           actor_id=actor_id, details={**record, "previous_used": previous_used}), None

    # ------------------------------------------------------------------ admin commands
    def _check_revision(self, account: SupplierAccount, expected: Optional[int]) -> None:
        if expected is not None and expected != account.revision:
            raise SupplierQuotaError("supplier_account_revision_conflict",
                                     "The account changed. Reload it before applying this change.",
                                     expected_revision=expected, current_revision=account.revision)

    async def _key_free(self, key: str, account_id: Optional[int] = None) -> None:
        taken = await self.db.scalar(select(SupplierAccount.id).where(SupplierAccount.key == key))
        if taken is not None and taken != account_id:
            raise SupplierQuotaError("supplier_account_key_taken", f"Another account uses the key {key}.",
                                     account_key=key)

    @atomic_command
    async def create_account(self, data: SupplierAccountCreate) -> dict[str, Any]:
        require_admin(self._authority)
        if data.kind == "api":
            from app.services.supplier_limit_service import require_person_admin
            # The month limit of an API account is the cost total a person sets.
            require_person_admin(self._authority)
        provider = data.provider
        key = data.key
        if key is None:
            prefix = f"{provider}-{data.harness}-subscription" if data.kind == "subscription" else f"{provider}-api"
            suffix = uuid4().hex
            key = f"{prefix[:120 - len(suffix) - 1]}-{suffix}"
        await self._key_free(key)
        account = SupplierAccount(
            key=key, name=data.name, provider=provider, harness=data.harness, kind=data.kind,
            quota_unit="percent" if data.kind == "subscription" else "cost", currency=data.currency,
            billing_cycle_day=data.billing_cycle_day, created_by="person", revision=1,
            default_target_utilization_percent=data.default_target_utilization_percent or Decimal("80"),
            default_run_percent=data.default_run_percent if data.default_run_percent is not None else Decimal("2"),
            default_run_charge=data.default_run_charge, min_reservation=data.min_reservation,
        )
        self.db.add(account)
        try:
            await self.db.flush()
        except IntegrityError as exc:
            raise SupplierQuotaError("supplier_account_key_taken", f"Another account uses the key {key}.",
                                     account_key=key) from exc
        account = await lock_supplier_account(self.db, account.id)
        self._touched.add(account.id)  # A new account starts at revision 1.
        details = {"action": "created", "key": key, "kind": data.kind, "provider": provider, "harness": data.harness,
                   "currency": data.currency, "billing_cycle_day": data.billing_cycle_day}
        self._entry(account, "configuration", reason=data.reason, details=details)
        if data.kind == "api":
            window = SupplierQuotaWindow(account_id=account.id, key=API_WINDOW, applies_to=[],
                                         quota_limit=data.month_limit, revision=1)
            self.db.add(window)
            await self.db.flush()
            starts_at, resets_at = month_bounds(utc_now(), data.billing_cycle_day)
            await self._new_state(window, starts_at, resets_at, source="person", observed_at=None)
            self._entry(account, "configuration", reason=data.reason,
                        details={"action": "window_created", "window_key": API_WINDOW, "limit": data.month_limit})
        else:
            window = SupplierQuotaWindow(account_id=account.id, key=SUBSCRIPTION_WINDOW, applies_to=[],
                                         quota_limit=HUNDRED, revision=1)
            self.db.add(window)
            await self.db.flush()
            self._entry(account, "configuration", reason=data.reason,
                        details={"action": "window_created", "window_key": SUBSCRIPTION_WINDOW})
        await self.db.flush()
        return await self.account_view(account)

    @atomic_command
    async def update_account(self, account_id: int, data: SupplierAccountUpdate) -> dict[str, Any]:
        require_admin(self._authority)
        if data.state == "disabled":
            with internal_authority(self.db):
                linked = select(AgentActor.id).where(AgentActor.supplier_account_id == account_id)
                actors = await lock_actors(self.db, (await self.db.scalars(linked)).all())
        account = await lock_supplier_account(self.db, account_id)
        self._check_revision(account, data.expected_revision)
        if data.state == "disabled" and account.state == "active":
            from app.services.quota_coverage import guard_account_removal
            with internal_authority(self.db):
                for actor_id in await self.db.scalars(linked):
                    if actor_id not in actors:
                        raise SupplierQuotaError("supplier_actor_changed", "Reload the account and its agents.")
                    await guard_account_removal(self.db, actors[actor_id])
        changes: dict[str, list[Any]] = {}
        values = data.model_dump(exclude_unset=True, exclude={"expected_revision", "reason"})
        if account.kind == "subscription" and ("billing_cycle_day" in values or values.get("default_run_charge") is not None
                                               or values.get("min_reservation") is not None):
            raise SupplierQuotaError("supplier_account_kind_mismatch",
                                     "A subscription account has no billing day, run charge or minimum reservation.",
                                     422)
        if "key" in values and values["key"] is not None:
            await self._key_free(values["key"], account.id)
        for field, value in values.items():
            if field == "billing_cycle_day":
                value = value or None
            elif value is None and field not in {"default_run_charge", "min_reservation"}:
                continue
            if getattr(account, field) != value:
                changes[field] = [getattr(account, field), value]
                setattr(account, field, value)
        if "min_reservation" in changes:
            from app.services.supplier_limit_service import require_person_admin
            # The smallest reservation decides when an API agent stops getting work: a cost limit.
            require_person_admin(self._authority)
        if changes:
            self._entry(account, "configuration", reason=data.reason, details={"action": "account_changed",
                                                                               "changes": changes})
            await self._limits_changed(account)
        await self.db.flush()
        return await self.account_view(account)

    async def _limits_changed(self, account: SupplierAccount) -> None:
        from app.services.supplier_limit_service import SupplierLimitService
        await SupplierLimitService(self.db, self).after_change(account)

    @atomic_command
    async def update_window(self, account_id: int, key: str, data: SupplierWindowUpdate) -> dict[str, Any]:
        require_admin(self._authority)
        account = await lock_supplier_account(self.db, account_id)
        self._check_revision(account, data.expected_revision)
        if account.kind == "subscription" and data.limit is not None:
            raise SupplierQuotaError("supplier_window_limit_fixed",
                                     "A subscription window is measured in percent; its limit is always 100.", 422)
        window = await self.db.scalar(select(SupplierQuotaWindow).where(
            SupplierQuotaWindow.account_id == account.id, SupplierQuotaWindow.key == key))
        if window is None:
            if account.kind == "api":
                raise SupplierQuotaError("supplier_window_not_found", "An API account has only its month window.",
                                         404, window_key=key)
            await self._window_capacity(account)
            window = SupplierQuotaWindow(account_id=account.id, key=key, applies_to=data.applies_to or [],
                                         quota_limit=HUNDRED, revision=1)
            self.db.add(window)
            await self.db.flush()
            self._entry(account, "configuration", reason=data.reason,
                        details={"action": "window_created", "window_key": key, "applies_to": window.applies_to})
        else:
            changes: dict[str, list[Any]] = {}
            if data.limit is not None and data.limit != window.quota_limit:
                from app.services.supplier_limit_service import SupplierLimitService
                # The API month limit is the cost total: a person sets it, with a reason to raise it.
                await SupplierLimitService(self.db, self).check_total_change(account, window.quota_limit, data.limit,
                                                                             data.reason)
                changes["limit"] = [window.quota_limit, data.limit]
                window.quota_limit = data.limit
            if data.applies_to is not None and data.applies_to != list(window.applies_to or []):
                changes["applies_to"] = [list(window.applies_to or []), data.applies_to]
                window.applies_to = data.applies_to
            if changes:
                window.revision += 1
                self._entry(account, "configuration", reason=data.reason,
                            details={"action": "window_changed", "window_key": key, "changes": changes})
                await self._limits_changed(account)
        await self.db.flush()
        return await self.account_view(account)

    @atomic_command
    async def record_observation(self, account_id: int, data: SupplierObservationCreate) -> dict[str, Any]:
        """A person's observation of a window: it sets the state like a measurement does."""
        require_admin(self._authority)
        now = utc_now()
        observed_at = as_utc(data.observed_at or now)
        if observed_at > now + CLOCK_SKEW:
            raise SupplierQuotaError("supplier_measurement_in_future", "observed_at is in the future.", 422)
        # An entry can be stamped a little ahead of the clock. A limit that still runs is not over for that.
        limited = await self._lock_ended_session_limits(account_id, min(observed_at, now))
        account = await lock_supplier_account(self.db, account_id)
        window = await self._window(account, data.window_key)
        used = data.used if data.used is not None else window.quota_limit - data.remaining
        if used < 0 or account.kind == "subscription" and used > HUNDRED:
            raise SupplierQuotaError("supplier_observation_out_of_range",
                                     "The observation is outside the window's limit.", 422)
        state = await self.current_state(account, window, observed_at)
        resets_at = as_utc(data.resets_at) if data.resets_at else None
        if state is None:
            if account.kind == "api":
                starts_at, resets_at = month_bounds(observed_at, account.billing_cycle_day)
            elif resets_at is None or resets_at <= observed_at:
                raise SupplierQuotaError("supplier_window_reset_required",
                                         "The first observation of a subscription window needs its reset time.", 422)
            else:
                starts_at = resets_at - WEEK
            state = await self._new_state(window, starts_at, resets_at, source="person", observed_at=observed_at)
        record: dict[str, Any] = {"window_key": window.key, "observed_at": observed_at,
                                  "previous_used": state.used, "previous_estimated": state.estimated}
        if data.remaining is not None:
            record["remaining"] = data.remaining
        if resets_at is not None and account.kind == "subscription":
            # Named also when it equals the recorded one: from now on a person vouches for it.
            record["resets_at"] = resets_at
            previous = as_utc(state.resets_at)
            if resets_at != previous:
                if (resets_at <= as_utc(state.starts_at) and resets_at <= observed_at
                        or not await self._move_reset(state, resets_at)):
                    raise SupplierQuotaError("supplier_window_reset_invalid", "The reset time precedes the window.", 422)
                record["previous_resets_at"] = previous
        drift = _amount(used) - state.used - state.estimated
        state.used, state.estimated = _amount(used), ZERO
        state.last_source, state.last_observed_at = "person", observed_at
        state.revision += 1
        self._entry(account, "person_entry", drift, state=state, used_after=state.used, reason=data.reason,
                    details=record)
        await self._clear_session_limits(limited, window)
        # The observation replaces the estimates of runs that ended before it; runs still in flight count again.
        from app.services.supplier_run_service import SupplierRunService
        await SupplierRunService(self.db, self).after_measurement(account, None, observed_at, None, agent=False)
        await self.db.flush()
        return await self.account_view(account)

    async def _lock_ended_session_limits(self, account_id: int, ended_by: datetime) -> list[int]:
        """Lock the account's agents whose session limit was over by then, before the account as every path does."""
        ended = (AgentActor.supplier_account_id == account_id, AgentActor.session_limited_until <= ended_by)
        with internal_authority(self.db):
            candidates = (await self.db.scalars(select(AgentActor.id).where(*ended))).all()
        # The rows are read again under the lock: a report or a move that came first is kept.
        return [actor.id for actor in (await lock_actors(self.db, candidates)).values()
                if actor.supplier_account_id == account_id and actor.session_limited_until is not None
                and as_utc(actor.session_limited_until) <= ended_by]

    async def _clear_session_limits(self, actor_ids: list[int], window: SupplierQuotaWindow) -> None:
        """A person's reading answers for the agents that can use a model of its window."""
        if actor_ids and window.applies_to:
            with internal_authority(self.db):
                actor_ids = (await self.db.scalars(
                    select(AgentModelBinding.actor_id).distinct()
                    .join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == AgentModelBinding.model_catalog_id)
                    .where(AgentModelBinding.actor_id.in_(actor_ids), AgentModelBinding.enabled.is_(True),
                           AgentModelCatalogEntry.key.in_(window.applies_to)))).all()
        for actor_id in actor_ids:
            await self._set_actor(actor_id, session_limited_until=None)

    @atomic_command
    async def record_correction(self, account_id: int, data: SupplierCorrectionCreate) -> dict[str, Any]:
        require_admin(self._authority)
        account = await lock_supplier_account(self.db, account_id)
        window = await self._window(account, data.window_key)
        state = await self.current_state(account, window, utc_now())
        if state is None:
            raise SupplierQuotaError("supplier_window_unmeasured", "The window has no state to correct yet.", 422,
                                     window_key=window.key)
        used = state.used + data.amount
        if used < 0:
            raise SupplierQuotaError("supplier_correction_below_zero", "The correction would make usage negative.", 422,
                                     used=format(state.used, "f"))
        if data.run_id is not None:
            with internal_authority(self.db):
                if await self.db.get(AgentRun, data.run_id) is None:
                    raise SupplierQuotaError("supplier_run_not_found", "The referenced run does not exist.", 404)
        state.used = _amount(used)
        state.revision += 1
        self._entry(account, "correction", data.amount, state=state, used_after=state.used, run_id=data.run_id,
                    reason=data.reason, details={"window_key": window.key, "previous_used": used - data.amount})
        from app.services.supplier_run_service import SupplierRunService
        await SupplierRunService(self.db, self).refresh_estimates(account, at=utc_now(), cause="correction")
        await self._limits_changed(account)
        await self.db.flush()
        return await self.account_view(account)

    async def _actor(self, actor_id: int, *, fresh: bool = False) -> AgentActor:
        with internal_authority(self.db):
            actor = await self.db.get(AgentActor, actor_id, populate_existing=fresh)
        if actor is None:
            raise LookupError("Agent actor not found")
        return actor

    @atomic_command
    async def link_actor(self, account_id: int, actor_id: int, data: SupplierActorLink) -> dict[str, Any]:
        require_admin(self._authority)
        await lock_actors(self.db, [actor_id])
        actor = await self._actor(actor_id)
        previous = actor.supplier_account_id
        # Lock both accounts in id order so opposite moves of two actors cannot deadlock.
        locked = {key: await lock_supplier_account(self.db, key) for key in sorted({account_id, previous} - {None})}
        account = locked[account_id]
        self._check_revision(account, data.expected_revision)
        actor = await self._actor(actor_id, fresh=True)
        if (actor.supplier_account_id != previous
                or "expected_account_id" in data.model_fields_set and data.expected_account_id != previous):
            raise SupplierQuotaError("supplier_actor_changed", "The actor's account changed. Try again.")
        if account.state != "active":
            raise SupplierQuotaError("supplier_account_disabled", "Choose an active supplier account.")
        if previous != account.id or actor.supplier_account_opt_out:
            if previous is not None and previous != account.id:
                other = locked[previous]
                self._entry(other, "configuration", actor_id=actor.id, reason=data.reason,
                            details={"action": "actor_unlinked", "actor_id": actor.id, "moved_to_account_id": account.id})
                await self._drop_allocations(other, [actor.id], data.reason, "actor_moved")
            await self._set_actor(actor.id, supplier_account_id=account.id, supplier_account_opt_out=False,
                                  supplier_account_assignment_source="admin", supplier_account_assigned_at=utc_now(),
                                  session_limited_until=None, session_limit_observed_at=None)
            self._entry(account, "configuration", actor_id=actor.id, reason=data.reason,
                        details={"action": "actor_linked", "actor_id": actor.id, "previous_account_id": previous})
        elif actor.supplier_account_assignment_source != "admin":
            previous_source = actor.supplier_account_assignment_source or "unknown"
            await self._set_actor(actor.id, supplier_account_assignment_source="admin")
            self._entry(account, "configuration", actor_id=actor.id, reason=data.reason, details={
                "action": "actor_link_confirmed", "actor_id": actor.id,
                "previous_assignment_source": previous_source,
            })
        await self.db.flush()
        return await self.account_view(account)

    @atomic_command
    async def unlink_actor(self, account_id: int, actor_id: int, data: SupplierActorLink) -> dict[str, Any]:
        """Record that this agent was deliberately unlinked."""
        require_admin(self._authority)
        await lock_actors(self.db, [actor_id])
        account = await lock_supplier_account(self.db, account_id)
        self._check_revision(account, data.expected_revision)
        actor = await self._actor(actor_id)
        if actor.supplier_account_id != account.id:
            raise SupplierQuotaError("supplier_actor_not_linked", "The actor is not linked to this account.", 404)
        from app.services.quota_coverage import guard_account_removal
        await guard_account_removal(self.db, actor)
        await self._set_actor(actor.id, supplier_account_id=None, supplier_account_opt_out=True,
                              supplier_account_assignment_source=None, supplier_account_assigned_at=None,
                              session_limited_until=None, session_limit_observed_at=None)
        self._entry(account, "configuration", actor_id=actor.id, reason=data.reason,
                    details={"action": "actor_unlinked", "actor_id": actor.id})
        await self._drop_allocations(account, [actor.id], data.reason, "actor_unlinked")
        await self.db.flush()
        return await self.account_view(account)

    async def _drop_allocations(self, account: SupplierAccount, actor_ids, reason: Optional[str], cause: str) -> None:
        """An agent leaving an account gives its cost allocation back to the account's total."""
        from app.services.supplier_limit_service import SupplierLimitService
        await SupplierLimitService(self.db, self).drop_allocations(account, actor_ids, reason=reason, cause=cause)

    @atomic_command
    async def merge_accounts(self, account_id: int, data: SupplierAccountMerge) -> dict[str, Any]:
        """Move every actor of the source account to this one and disable the source."""
        require_admin(self._authority)
        if data.source_account_id == account_id:
            raise SupplierQuotaError("supplier_merge_same_account", "An account cannot merge into itself.", 422)
        first, second = sorted((account_id, data.source_account_id))
        with internal_authority(self.db):
            members = (await self.db.scalars(select(AgentActor.id).where(
                AgentActor.supplier_account_id == data.source_account_id))).all()
        actors_locked = set(await lock_actors(self.db, members))
        locked = {first: await lock_supplier_account(self.db, first), second: await lock_supplier_account(self.db, second)}
        account, source = locked[account_id], locked[data.source_account_id]
        self._check_revision(account, data.expected_revision)
        if account.state != "active":
            raise SupplierQuotaError("supplier_account_disabled", "Choose an active supplier account.")
        if (account.kind, account.quota_unit, account.currency) != (source.kind, source.quota_unit, source.currency):
            raise SupplierQuotaError("supplier_merge_incompatible",
                                     "Only accounts of the same kind, unit and currency merge.", 422)
        with internal_authority(self.db):
            moved = list((await self.db.scalars(select(AgentActor.id).where(
                AgentActor.supplier_account_id == source.id).order_by(AgentActor.id))).all())
        if set(moved) - actors_locked:
            raise SupplierQuotaError("supplier_actor_changed", "An actor joined the source account. Try again.")
        assigned_at = utc_now()
        for actor_id in moved:
            await self._set_actor(actor_id, supplier_account_id=account.id, supplier_account_opt_out=False,
                                  supplier_account_assignment_source="admin", supplier_account_assigned_at=assigned_at,
                                  session_limited_until=None, session_limit_observed_at=None)
        source.state = "disabled"
        self._entry(source, "configuration", reason=data.reason, details={
            "action": "merged_into", "account_id": account.id, "actor_ids": moved})
        # Shares of the source's total do not carry over: an admin allocates the merged account's total.
        await self._drop_allocations(source, moved, data.reason, "accounts_merged")
        self._entry(account, "configuration", reason=data.reason, details={
            "action": "merged_from", "account_id": source.id, "actor_ids": moved})
        await self.db.flush()
        return await self.account_view(account)
