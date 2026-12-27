"""Model capacity: how much planned work a catalog model, and each agent bound to it, can still take.

A model's consumption weight on an account is the quota units one hour of
planned work uses (subscription: percent of the weekly window per hour; API:
money per hour). Subscription rates need enough independently reviewed active
time and meter precision. API rates use the median of settled costs per hour.
The last ten samples inform a suggestion. An explicit person weight wins until
cleared and is shown alongside the suggestion.

Available capacity follows the approved formula: the account's remaining units
now (the smallest remainder of the windows that apply to the model), capped by
the agent's allocation where one exists, divided by the weight. A missing
account or measurement reads as ``unknown`` and a missing weight as
``learning``, never as zero. Reads write nothing.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any, Optional

from sqlalchemy import func, select

from app.authority import AuthorityError, internal_authority
from app.commands import atomic_command
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry, AgentRun
from app.models.supplier_quota import (
    SupplierAccount,
    SupplierModelSetting,
    SupplierQuotaWindow,
    SupplierQuotaWindowState,
    SupplierRunCharge,
)
from app.models.task import Task
from app.schemas.supplier_quota import SupplierModelSettingUpdate
from app.services.quota_coverage import runs_free_locally
from app.services.subscription_learning import Estimate, SAMPLE_WINDOW, SAMPLES_REQUIRED, estimate, recent_intervals
from app.services.supplier_quota_service import (
    API_WINDOW,
    FULL,
    PERCENT,
    WORKER,
    ZERO,
    SupplierQuotaError,
    SupplierQuotaService,
    _amount,
    lock_supplier_account,
    observe_window,
    quota_observation,
    require_admin,
    worst_observation,
)
from app.utils.time import as_utc, utc_now

# An expected charge never plans more than this many hours of a run.
MAX_EXPECTED_HOURS = Decimal(8)
# Settled API runs whose booked cost came from a report (not a provisional default) teach the weight.
API_SAMPLE_BASES = ("reported_cost", "card_estimate", "pricing_basis")
MIN_SAMPLE_HOURS = Decimal("0.1")
HOUR = Decimal(3600)
MAX_LISTED = 500
# Every field of a capacity result; what a calculation does not reach stays null.
EMPTY_CAPACITY: dict[str, Any] = {
    "reason": None, "account_id": None, "account_key": None, "account_kind": None, "quota_unit": None,
    "currency": None, "account_revision": None, "catalog_entry_id": None, "catalog_key": None, "actor_id": None,
    "share": None, "windows": [], "binding_window": None, "account_remaining_units": None,
    "allocation_remaining": None, "available_units": None, "weight": None, "available_hours": None,
    "target_utilization_percent": None, "observation": None,
}


def median(values: list[Decimal]) -> Decimal:
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return _amount(ordered[middle])
    return _amount((ordered[middle - 1] + ordered[middle]) / 2)


def _applies(window: SupplierQuotaWindow, catalog_key: Optional[str]) -> bool:
    keys = list(window.applies_to or [])
    return not keys or catalog_key in keys


async def planning_weights(db, account_ids, catalog_entry_id: int | None = None) -> dict[tuple[int, int], Decimal | None]:
    """Resolve all settings in one batch, including previously learned rates now lacking evidence."""
    if not account_ids:
        return {}
    query = (select(SupplierModelSetting, SupplierAccount.kind)
             .join(SupplierAccount, SupplierAccount.id == SupplierModelSetting.account_id)
             .where(SupplierAccount.id.in_(account_ids)))
    if catalog_entry_id is not None:
        query = query.where(SupplierModelSetting.catalog_entry_id == catalog_entry_id)
    rows = (await db.execute(query)).all()
    accounts = {row.account_id for row, kind in rows if kind == "subscription" and row.person_weight is None}
    intervals = await recent_intervals(db, accounts, catalog_entry_id)
    result = {}
    for row, kind in rows:
        key = row.account_id, row.catalog_entry_id
        if kind == "subscription":
            result[key] = row.person_weight or estimate(intervals.get(key, [])).rate
        elif row.weight_per_hour is not None:
            result[key] = row.weight_per_hour
    return result


class SupplierCapacityService:
    def __init__(self, db, quota: Optional[SupplierQuotaService] = None):
        self.db = db
        self.quota = quota or SupplierQuotaService(db)
        # Rows loaded once per request by capacity reads.
        self._accounts: dict[int, SupplierAccount] = {}
        self._windows: dict[int, list[SupplierQuotaWindow]] = {}
        self._states: dict[int, SupplierQuotaWindowState] = {}
        self._hold_ends: dict[int, datetime] = {}
        self._settings: dict[tuple[int, int], SupplierModelSetting] = {}
        self._learning: dict[tuple[int, int], Estimate] = {}
        # (account, API agent) → allocation remaining; None when the agent has no allocation.
        self._allocations: dict[tuple[int, int], Optional[Decimal]] = {}

    # ------------------------------------------------------------------ weights
    async def _setting(self, account_id: int, catalog_entry_id: int) -> Optional[SupplierModelSetting]:
        return await self.db.scalar(select(SupplierModelSetting).where(
            SupplierModelSetting.account_id == account_id, SupplierModelSetting.catalog_entry_id == catalog_entry_id))

    async def samples(self, account: SupplierAccount, catalog_entry_id: int) -> list[Decimal]:
        """The latest point samples. Flat subscription intervals only contribute to exposure and bounds."""
        entry = await self.db.get(AgentModelCatalogEntry, catalog_entry_id)
        if entry is None:
            return []
        # A catalog key can outlive its runtime. Only learn from comparable
        # charges. Pre-snapshot charges cannot identify a revised model.
        identity = SupplierRunCharge.details
        same_model = (
            (identity["configured_model_alias"].as_string() == entry.configured_model_alias)
            & (identity["provider"].as_string() == entry.provider)
            & (identity["effort"].as_string() == entry.effort)
        )
        if entry.revision == 1:
            same_model = same_model | identity["configured_model_alias"].as_string().is_(None)
        if account.kind == "subscription":
            rows = await recent_intervals(self.db, {account.id}, catalog_entry_id)
            return [_amount(x.delta / x.hours) for x in rows.get((account.id, catalog_entry_id), []) if x.delta > 0]
        rows = (await self.db.execute(
            select(SupplierRunCharge.booked_total, SupplierRunCharge.run_started_at, SupplierRunCharge.run_ended_at)
            .where(same_model, SupplierRunCharge.account_id == account.id, SupplierRunCharge.catalog_entry_id == catalog_entry_id,
                   SupplierRunCharge.state == "settled", SupplierRunCharge.basis.in_(API_SAMPLE_BASES),
                   SupplierRunCharge.run_ended_at.is_not(None))
            .order_by(SupplierRunCharge.id.desc()).limit(SAMPLE_WINDOW * 5))).all()
        values = []
        for booked, started, ended in rows:
            hours = Decimal((as_utc(ended) - as_utc(started)).total_seconds()) / HOUR
            if hours >= MIN_SAMPLE_HOURS:
                values.append(_amount(booked / hours))
            if len(values) == SAMPLE_WINDOW:
                break
        return values

    @staticmethod
    def _apply_weight(setting: SupplierModelSetting) -> None:
        if setting.person_weight is not None:
            setting.weight_per_hour, setting.weight_source = setting.person_weight, "person"
        elif setting.measured_weight is not None and setting.measured_weight > 0:
            setting.weight_per_hour, setting.weight_source = setting.measured_weight, "measured"
        else:
            setting.weight_per_hour, setting.weight_source = None, None

    async def _measure(self, account: SupplierAccount, setting: SupplierModelSetting) -> None:
        if account.kind == "subscription":
            rows = await recent_intervals(self.db, {account.id}, setting.catalog_entry_id)
            basis = estimate(rows.get((account.id, setting.catalog_entry_id), []))
            setting.sample_count, setting.measured_weight = basis.count, basis.rate
        else:
            values = await self.samples(account, setting.catalog_entry_id)
            setting.sample_count = len(values)
            setting.measured_weight = median(values) if len(values) >= SAMPLES_REQUIRED else None
        self._apply_weight(setting)

    async def refresh_weight(self, account: SupplierAccount, catalog_entry_id: Optional[int]) -> None:
        """Recalculate the model's measured weight after a new sample. Call under the account lock."""
        if catalog_entry_id is None:
            return
        await self.db.flush()
        with internal_authority(self.db):
            setting = await self._setting(account.id, catalog_entry_id)
            if setting is None:
                setting = SupplierModelSetting(account_id=account.id, catalog_entry_id=catalog_entry_id,
                                               sample_count=0, revision=1)
                self.db.add(setting)
                before = None
            else:
                before = (setting.weight_per_hour, setting.weight_source, setting.measured_weight,
                          setting.sample_count)
            await self._measure(account, setting)
            after = (setting.weight_per_hour, setting.weight_source, setting.measured_weight, setting.sample_count)
            if before is not None and before != after:
                setting.revision += 1
            await self.db.flush()

    async def weight(self, account_id: int, catalog_entry_id: Optional[int]) -> Optional[Decimal]:
        if catalog_entry_id is None:
            return None
        return (await planning_weights(self.db, {account_id}, catalog_entry_id)).get((account_id, catalog_entry_id))

    async def expected_charge(self, account: SupplierAccount, run: AgentRun,
                              catalog_entry_id: Optional[int]) -> tuple[Decimal, dict[str, Any]]:
        """Weight × the task's remaining effort (at most 8 h) when both are known, else the account default."""
        default = account.default_run_percent if account.kind == "subscription" else (account.default_run_charge or ZERO)
        weight = await self.weight(account.id, catalog_entry_id)
        effort = None
        if run.task_id is not None:
            from app.services.retained_work import recovery_hours
            carried = (await recovery_hours(self.db, [run.task_id])).get(run.task_id) if run.assignment_id else None
            if carried and carried[0] == run.assignment_id:
                effort = carried[1]
            else:
                effort = await self.db.scalar(select(Task.effort_hours).where(Task.id == run.task_id))
        if weight is None or effort is None or effort <= 0:
            reason = "weight_learning" if weight is None else "remaining_effort_unknown"
            return _amount(default), {"expected_basis": "account_default", "expected_reason": reason}
        hours = min(_amount(Decimal(str(effort))), MAX_EXPECTED_HOURS)
        return _amount(weight * hours), {"expected_basis": "weight", "weight_per_hour": format(weight, "f"),
                                         "planned_hours": format(hours, "f")}

    # ------------------------------------------------------------------ person settings
    async def _entry(self, catalog_key: str) -> AgentModelCatalogEntry:
        entry = await self.db.scalar(select(AgentModelCatalogEntry).where(
            AgentModelCatalogEntry.key == catalog_key.strip().lower()))
        if entry is None:
            raise LookupError("Catalog entry not found")
        return entry

    @atomic_command
    async def set_model(self, account_id: int, catalog_key: str, data: SupplierModelSettingUpdate) -> dict[str, Any]:
        """Set or clear a person weight and the model's target utilization on one account."""
        require_admin(self.quota._authority)
        account = await lock_supplier_account(self.db, account_id)
        entry = await self._entry(catalog_key)
        if entry.local_first:
            raise SupplierQuotaError("supplier_local_model", "A local model has no supplier quota.", 422,
                                     catalog_key=entry.key)
        setting = await self._setting(account.id, entry.id)
        current = setting.revision if setting is not None else None
        if data.expected_revision is not None and data.expected_revision != current:
            raise SupplierQuotaError("supplier_model_revision_conflict",
                                     "The model's weight changed. Reload it before applying this change.",
                                     expected_revision=data.expected_revision, current_revision=current)
        if setting is None:
            setting = SupplierModelSetting(account_id=account.id, catalog_entry_id=entry.id, sample_count=0,
                                           revision=1)
            self.db.add(setting)
            await self.db.flush()
            created = True
        else:
            created = False
        changes: dict[str, list[Any]] = {}
        for field in data.model_fields_set.intersection({"person_weight", "default_target_utilization_percent"}):
            value = getattr(data, field)
            if getattr(setting, field) != value:
                changes[field] = [getattr(setting, field), value]
                setattr(setting, field, value)
        previous_weight = (setting.weight_per_hour, setting.weight_source)
        await self._measure(account, setting)
        if (setting.weight_per_hour, setting.weight_source) != previous_weight:
            changes["weight_per_hour"] = [previous_weight[0], setting.weight_per_hour]
            changes["weight_source"] = [previous_weight[1], setting.weight_source]
        if changes and not created:
            setting.revision += 1
        if changes:
            ledger =self.quota._entry(account, "configuration", reason=data.reason,
                                       details={"action": "model_setting_changed", "catalog_key": entry.key,
                                                "changes": changes})
            ledger.catalog_entry_id = entry.id
        await self.db.flush()
        return await self.capacity(account, entry)

    # ------------------------------------------------------------------ capacity
    # Reads load everything an account needs once per request (accounts, windows,
    # the current state of each window, model settings) and compute in memory, so
    # the number of queries does not grow with the number of models or agents.
    async def _load(self, account_ids) -> None:
        missing = {account_id for account_id in account_ids if account_id is not None} - set(self._windows)
        if not missing:
            return
        for account in (await self.db.scalars(select(SupplierAccount).where(SupplierAccount.id.in_(missing)))).all():
            self._accounts[account.id] = account
        for account_id in missing:
            self._windows[account_id] = []
        windows = (await self.db.scalars(select(SupplierQuotaWindow).where(
            SupplierQuotaWindow.account_id.in_(missing)).order_by(SupplierQuotaWindow.account_id,
                                                                  SupplierQuotaWindow.key))).all()
        for window in windows:
            self._windows[window.account_id].append(window)
        if windows:
            ranked = select(
                SupplierQuotaWindowState.id,
                func.row_number().over(
                    partition_by=SupplierQuotaWindowState.window_id,
                    order_by=(SupplierQuotaWindowState.starts_at.desc(), SupplierQuotaWindowState.id.desc()),
                ).label("position"),
            ).where(SupplierQuotaWindowState.window_id.in_([window.id for window in windows])).subquery()
            states = (await self.db.scalars(select(SupplierQuotaWindowState).join(
                ranked, ranked.c.id == SupplierQuotaWindowState.id).where(ranked.c.position == 1))).all()
            for state in states:
                self._states[state.window_id] = state
            from app.services.supplier_limit_service import SupplierLimitService
            self._hold_ends.update(await SupplierLimitService(self.db, self.quota).hold_ends(
                [window.id for window in windows]))
        for setting in (await self.db.scalars(select(SupplierModelSetting).where(
                SupplierModelSetting.account_id.in_(missing)))).all():
            self._settings[(setting.account_id, setting.catalog_entry_id)] = setting
        subscriptions = {key for key in missing if key in self._accounts and self._accounts[key].kind == "subscription"}
        history = await recent_intervals(self.db, subscriptions)
        self._learning.update({pair: estimate(intervals) for pair, intervals in history.items()})
        api = {account_id for account_id in missing
               if account_id in self._accounts and self._accounts[account_id].kind == "api"}
        if api:
            # Each API agent's share of its account: allocation − spent − reserved, read once for all its agents.
            from app.services.supplier_limit_service import SupplierLimitService

            members = (await self.db.execute(select(AgentActor.id, AgentActor.supplier_account_id).where(
                AgentActor.supplier_account_id.in_(api)))).all()
            positions = await SupplierLimitService(self.db, self.quota).agent_positions(
                {actor_id: self._accounts[account_id] for actor_id, account_id in members})
            for actor_id, position in positions.items():
                self._allocations[(position.account_id, actor_id)] = position.agent_remaining

    def _window_view(self, view: Optional[dict], window: SupplierQuotaWindow) -> dict[str, Any]:
        view = view or {}
        return {"key": window.key, "applies_to": list(window.applies_to or []), "limit": window.quota_limit,
                "used": view.get("used"), "estimated": view.get("estimated"), "reserved": view.get("reserved"),
                "remaining": view.get("remaining"), "remaining_percent": view.get("remaining_percent"),
                "resets_at": view.get("resets_at"), "source": view.get("source"),
                "observed_at": view.get("observed_at"), "stale": view.get("stale", True),
                "reset_pending": view.get("reset_pending", False)}

    @staticmethod
    def _unknown(reason: str, **values: Any) -> dict[str, Any]:
        return {**values, "status": "unknown", "reason": reason}

    def _compute(self, account: Optional[SupplierAccount], entry: Optional[AgentModelCatalogEntry], *,
                 actor: Optional[AgentActor], reason: Optional[str], now: datetime, access: str) -> dict[str, Any]:
        """One capacity from loaded rows; call ``_load`` for the account first."""
        result = {**EMPTY_CAPACITY, **self._calculate(account, entry, actor=actor, reason=reason, now=now),
                  "observation": self._observe(account, entry, actor=actor, reason=reason, now=now)}
        if access == WORKER:
            return self._mask(self._own_allocation(result), own=True)
        return self._mask(result) if access == PERCENT else result

    def _observe(self, account, entry, *, actor, reason, now) -> dict[str, Any]:
        """Whether the recorded quota evidence of this model, and of this agent, allows a start."""
        if actor is not None and runs_free_locally(actor, entry):
            return quota_observation("not_applicable", "free_local")
        if entry is None:
            return quota_observation("unavailable", reason or "model_binding_missing", "link_account")
        if entry.local_first:
            if actor is None:
                return quota_observation("not_applicable", "local_model")
            return quota_observation("unavailable", "quota_local_approval_required", "link_account")
        if account is None:
            return quota_observation("unavailable", reason or "supplier_account_not_set", "link_account")
        found = self.observe_account(account, entry.key, now)
        if actor is None:
            return found
        if account.kind == "api" and found["state"] == "current":
            found = self._observe_allocation(account, actor, found)
        until = self.quota.session_limit(actor, now)
        if until is None:
            if account.kind == "subscription" and found["state"] == "current" and actor.session_limited_until is not None:
                # Only the clock has ended the pause. No reading that answers for this agent has followed.
                return {**found, "state": "reset", "reason": "session_limited", "expires_at": None,
                        "next_action": "report_reading"}
            return found
        return worst_observation([found, {**found, "state": "paused", "reason": "session_limited",
                                          "expires_at": until, "next_action": "wait_for_session"}])

    def _observe_allocation(self, account: SupplierAccount, actor: AgentActor, found: dict[str, Any]) -> dict[str, Any]:
        """An API agent also needs its own share of the total, by the same rule that refuses its work."""
        from app.services import supplier_limit_service as limits

        allocation = self._allocations.get((account.id, actor.id))
        if allocation is None:
            return {**found, "state": "unavailable", "reason": limits.AGENT_COST_ALLOCATION_MISSING,
                    "next_action": "review_cost_limit"}
        total = next(window.quota_limit for window in self._windows[account.id] if window.key == API_WINDOW)
        if allocation < limits.default_min_reservation(account, total):
            return {**found, "state": "exhausted", "reason": limits.AGENT_COST_ALLOCATION_REACHED,
                    "next_action": "review_cost_limit"}
        return found

    def observe_account(self, account: SupplierAccount, catalog_key: Optional[str], now: datetime) -> dict[str, Any]:
        """The deciding observation of the windows that apply to the model; call ``_load`` for the account first."""
        if account.state != "active":
            return quota_observation("unavailable", "supplier_account_disabled", "link_account")
        windows = self._model_windows(account, catalog_key)
        if not windows:
            return quota_observation("unavailable", "window_not_applicable", "link_account")
        return worst_observation([self.observe_window(account, window, now) for window in windows])

    def observe_window(self, account: SupplierAccount, window: SupplierQuotaWindow, now: datetime) -> dict[str, Any]:
        return observe_window(account, window, self.quota._state_view(
            account, window, self._states.get(window.id), now, True), now, self._hold_ends.get(window.id))

    def _model_windows(self, account: SupplierAccount, catalog_key: Optional[str]) -> list[SupplierQuotaWindow]:
        """A window whose catalog keys exclude the model is not an input of its capacity."""
        return [window for window in self._windows.get(account.id, [])
                if (window.key == API_WINDOW if account.kind == "api" else _applies(window, catalog_key))]

    def _calculate(self, account, entry, *, actor, reason, now) -> dict[str, Any]:
        base: dict[str, Any] = {
            "actor_id": actor.id if actor is not None else None,
            "catalog_entry_id": entry.id if entry is not None else None,
            "catalog_key": entry.key if entry is not None else None,
            "configured_model_alias": entry.configured_model_alias if entry is not None else None,
            "effort": entry.effort if entry is not None else None,
        }
        if account is not None:
            base.update(account_id=account.id, account_key=account.key, account_kind=account.kind,
                        quota_unit=account.quota_unit, currency=account.currency, account_revision=account.revision)
            if actor is not None:
                base["share"] = "pool" if account.kind == "subscription" else "allocation"
        if entry is None:
            return self._unknown(reason or "model_binding_missing", **base)
        if entry.local_first:
            return self._unknown("local_model", **base)
        if account is None:
            return self._unknown(reason or "supplier_account_not_set", **base)
        setting = self._settings.get((account.id, entry.id))
        base["weight"] = {
            "weight_per_hour": setting.weight_per_hour if setting else None,
            "source": setting.weight_source if setting else None,
            "person_weight": setting.person_weight if setting else None,
            "suggested_weight_per_hour": setting.measured_weight if setting else None,
            "sample_count": setting.sample_count if setting else 0,
            "samples_required": SAMPLES_REQUIRED,
            "revision": setting.revision if setting else None,
        }
        if account.kind == "subscription":
            # Never serve a historical median merely because it was cached before attribution checks existed.
            basis = self._learning.get((account.id, entry.id), Estimate())
            weight = base["weight"]
            weight.update(sample_count=basis.count, suggested_weight_per_hour=basis.rate,
                          subscription_learning=basis.summary())
            if weight["person_weight"] is not None:
                weight.update(weight_per_hour=weight["person_weight"], source="person")
            else:
                weight.update(weight_per_hour=basis.rate, source="measured" if basis.rate else None)
        base["target_utilization_percent"] = (
            setting.default_target_utilization_percent
            if setting is not None and setting.default_target_utilization_percent is not None
            else account.default_target_utilization_percent)
        if account.state != "active":
            return self._unknown("supplier_account_disabled", **base)
        windows = self._model_windows(account, entry.key)
        if not windows:
            return self._unknown("window_not_applicable", **base)
        views, remaining, binding, measured = [], None, None, True
        for window in windows:
            view = self.quota._state_view(account, window, self._states.get(window.id), now, True)
            views.append(self._window_view(view, window))
            if view is None:
                measured = False
                continue
            if remaining is None or view["remaining"] < remaining:
                remaining, binding = view["remaining"], window.key
        base["windows"] = views
        if not measured:
            return self._unknown("quota_not_measured", **base)
        # An API agent draws on the lesser of its account's remainder and its own allocation's remainder;
        # an API agent without an allocation is handed no work, so it has nothing available.
        allocation, no_allocation = None, False
        if actor is not None and account.kind == "api":
            allocation = self._allocations.get((account.id, actor.id))
            no_allocation = allocation is None
        available = max(remaining, ZERO)
        if no_allocation:
            available = ZERO
        elif allocation is not None:
            available = min(available, max(allocation, ZERO))
        base.update(binding_window=binding, account_remaining_units=_amount(remaining),
                    allocation_remaining=allocation, available_units=_amount(available))
        if no_allocation:
            learning = base["weight"]["weight_per_hour"] is None
            return {**base, "status": "learning" if learning else "available",
                    "reason": "agent_cost_allocation_missing", "available_hours": None if learning else ZERO}
        weight = base["weight"]["weight_per_hour"]
        if weight is None:
            return {**base, "status": "learning", "reason": "weight_learning"}
        return {**base, "status": "available", "reason": None, "available_hours": _amount(available / weight)}

    @staticmethod
    def _own_allocation(result: dict[str, Any]) -> dict[str, Any]:
        """A worker's available units and hours come from its own allocation only.

        The account's remainder would reveal the account; ``limited_by`` says only that it is the tighter limit."""
        allocation = result.get("allocation_remaining")
        if result.get("account_kind") != "api" or allocation is None:
            return result
        units = max(allocation, ZERO)
        remaining = result.get("account_remaining_units")
        result = {**result, "available_units": _amount(units),
                  "limited_by": "account" if remaining is not None and max(remaining, ZERO) < units else None}
        weight = (result.get("weight") or {}).get("weight_per_hour")
        if result.get("status") == "available" and weight:
            result["available_hours"] = _amount(units / weight)
        return result

    @staticmethod
    def _mask(result: dict[str, Any], own: bool = False) -> dict[str, Any]:
        """Planning readers see hours and percentages, never money or weights.

        A worker's own capacity (``own``) keeps its own allocation and available units."""
        result = dict(result)
        if result.get("weight") is not None:
            result["weight"] = {**result["weight"], "weight_per_hour": None, "person_weight": None,
                                "suggested_weight_per_hour": None, "subscription_learning": None}
        if result.get("account_kind") == "api":
            result["account_remaining_units"] = None
            if not own:
                result["available_units"] = result["allocation_remaining"] = None
            result["windows"] = [{**window, "limit": None, "used": None, "estimated": None, "reserved": None,
                                  "remaining": None} for window in result.get("windows", [])]
        return result

    async def capacity(self, account: Optional[SupplierAccount], entry: Optional[AgentModelCatalogEntry], *,
                       actor: Optional[AgentActor] = None, reason: Optional[str] = None, access: str = FULL,
                       now: Optional[datetime] = None) -> dict[str, Any]:
        """The capacity of one model on one account, for one agent when ``actor`` is given."""
        now = as_utc(now or utc_now())
        with internal_authority(self.db):
            await self._load([account.id] if account is not None else [])
        return self._compute(account, entry, actor=actor, reason=reason, now=now, access=access)

    def _actor_account(self, actor: AgentActor) -> tuple[Optional[SupplierAccount], Optional[str]]:
        account = self._accounts.get(actor.supplier_account_id) if actor.supplier_account_id is not None else None
        if account is not None:
            return account, None
        return None, "supplier_account_unlinked" if actor.supplier_account_opt_out else "supplier_account_not_set"

    async def agent_capacities(self, pairs: list[tuple[AgentActor, Optional[AgentModelCatalogEntry]]], *,
                               access: str = FULL, now: Optional[datetime] = None) -> list[dict[str, Any]]:
        """Each agent's capacity on the given model, or on its default catalog model when none is given."""
        now = as_utc(now or utc_now())
        with internal_authority(self.db):
            defaults: dict[int, AgentModelCatalogEntry] = {}
            needed = sorted({actor.id for actor, entry in pairs if entry is None})
            if needed:
                rows = (await self.db.execute(
                    select(AgentModelBinding.actor_id, AgentModelCatalogEntry)
                    .join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == AgentModelBinding.model_catalog_id)
                    .where(AgentModelBinding.actor_id.in_(needed), AgentModelBinding.enabled.is_(True))
                    .order_by(AgentModelBinding.actor_id, AgentModelBinding.is_default.desc(),
                              AgentModelBinding.id))).all()
                for actor_id, entry in rows:
                    defaults.setdefault(actor_id, entry)
            await self._load({actor.supplier_account_id for actor, _ in pairs})
        results = []
        for actor, entry in pairs:
            account, reason = self._actor_account(actor)
            results.append(self._compute(account, entry or defaults.get(actor.id), actor=actor, reason=reason,
                                         now=now, access=access))
        return results

    async def agent_capacity(self, actor: AgentActor, entry: Optional[AgentModelCatalogEntry] = None, *,
                             access: str = FULL, now: Optional[datetime] = None) -> dict[str, Any]:
        """An agent's capacity on its default catalog model (or ``entry``, e.g. one of its bindings)."""
        return (await self.agent_capacities([(actor, entry)], access=access, now=now))[0]

    async def binding_capacities(self, bindings: list[AgentModelBinding], *,
                                 access: str = FULL) -> list[Optional[dict[str, Any]]]:
        """Each bound agent's capacity on the binding's model; None for a binding without its model."""
        actor_ids = sorted({binding.actor_id for binding in bindings})
        with internal_authority(self.db):
            actors = {actor.id: actor for actor in (await self.db.scalars(
                select(AgentActor).where(AgentActor.id.in_(actor_ids)))).all()} if actor_ids else {}
        pairs = [(actors[binding.actor_id], binding.model_catalog) for binding in bindings
                 if binding.actor_id in actors and binding.model_catalog is not None]
        computed = iter(await self.agent_capacities(pairs, access=access))
        return [next(computed) if binding.actor_id in actors and binding.model_catalog is not None else None
                for binding in bindings]

    async def _resolve_entries(self, entries: list[AgentModelCatalogEntry]) -> dict[int, tuple[Optional[int], Optional[str]]]:
        """The one active account whose enabled agents are bound to each model, as ``resolve`` decides it."""
        ids = [entry.id for entry in entries if not entry.local_first]
        accounts: dict[int, set[int]] = {entry_id: set() for entry_id in ids}
        if ids:
            rows = (await self.db.execute(
                select(AgentModelBinding.model_catalog_id, SupplierAccount.id)
                .join(AgentActor, AgentActor.supplier_account_id == SupplierAccount.id)
                .join(AgentModelBinding, AgentModelBinding.actor_id == AgentActor.id)
                .where(AgentModelBinding.model_catalog_id.in_(ids), AgentModelBinding.enabled.is_(True),
                       AgentActor.enabled.is_(True), SupplierAccount.state == "active")
                .group_by(AgentModelBinding.model_catalog_id, SupplierAccount.id))).all()
            for entry_id, account_id in rows:
                accounts[entry_id].add(account_id)
        resolved = {}
        for entry_id, found in accounts.items():
            if len(found) == 1:
                resolved[entry_id] = (next(iter(found)), None)
            else:
                resolved[entry_id] = (None, "supplier_account_ambiguous" if found else "supplier_account_not_set")
        return resolved

    async def model_capacities(self, entries: list[AgentModelCatalogEntry], *, access: str = FULL,
                               now: Optional[datetime] = None) -> list[dict[str, Any]]:
        """Each catalog model's capacity on the one account its agents draw on, or why there is none."""
        now = as_utc(now or utc_now())
        with internal_authority(self.db):
            resolved = await self._resolve_entries(entries)
            await self._load({account_id for account_id, _ in resolved.values()})
        results = []
        for entry in entries:
            account_id, reason = resolved.get(entry.id, (None, None))
            account = self._accounts.get(account_id) if account_id is not None else None
            results.append(self._compute(account, entry, actor=None, reason=reason, now=now, access=access))
        return results

    async def model_capacity(self, entry: AgentModelCatalogEntry, *, access: str = FULL,
                             now: Optional[datetime] = None) -> dict[str, Any]:
        return (await self.model_capacities([entry], access=access, now=now))[0]

    async def read(self, *, account_id: Optional[int] = None, catalog_key: Optional[str] = None,
                   actor_id: Optional[int] = None, access: str = FULL,
                   viewer_id: Optional[int] = None) -> dict[str, Any]:
        """Capacity per model and per agent, narrowed by account, catalog model or agent.

        A worker (``access`` worker) reads only its own agent: its available hours and own allocation."""
        now = as_utc(utc_now())
        if access == WORKER:
            if viewer_id is None or actor_id not in (None, viewer_id) or account_id is not None or catalog_key is not None:
                raise AuthorityError("agent_scope_required",
                                     "A worker reads only its own capacity; reading others needs planning:read or team:read.")
            actor_id = viewer_id
        with internal_authority(self.db):
            account = None
            if account_id is not None:
                account = await self.db.get(SupplierAccount, account_id)
                if account is None:
                    raise LookupError("Supplier account not found")
            entry = await self._entry(catalog_key) if catalog_key is not None else None
            if actor_id is not None:
                actor = await self.db.get(AgentActor, actor_id)
                if actor is None:
                    raise LookupError("Agent actor not found")
                if account is not None and actor.supplier_account_id != account.id:
                    raise SupplierQuotaError("supplier_actor_not_linked", "The agent does not draw on this account.",
                                             422, actor_id=actor.id, account_id=account.id)
        if actor_id is not None:
            agent = (await self.agent_capacities([(actor, entry)], access=access, now=now))[0]
            models = []
            with internal_authority(self.db):
                model_entry = entry or (await self.db.get(AgentModelCatalogEntry, agent["catalog_entry_id"])
                                        if agent["catalog_entry_id"] else None)
            if model_entry is not None:
                owner, reason = self._actor_account(actor)
                models.append(self._compute(owner, model_entry, actor=None, reason=reason, now=now, access=access))
            return {"computed_at": now, "models": [] if access == WORKER else models, "agents": [agent]}
        if entry is not None:
            if account is not None:
                models = [await self.capacity(account, entry, access=access, now=now)]
            else:
                models = await self.model_capacities([entry], access=access, now=now)
            with internal_authority(self.db):
                query = (select(AgentActor).join(AgentModelBinding, AgentModelBinding.actor_id == AgentActor.id)
                         .where(AgentModelBinding.model_catalog_id == entry.id, AgentModelBinding.enabled.is_(True),
                                AgentActor.supplier_account_id.is_not(None)))
                if account is not None:
                    query = query.where(AgentActor.supplier_account_id == account.id)
                actors = (await self.db.scalars(query.order_by(AgentActor.id).limit(MAX_LISTED))).unique().all()
            agents = await self.agent_capacities([(actor, entry) for actor in actors], access=access, now=now)
            return {"computed_at": now, "models": models, "agents": agents}
        with internal_authority(self.db):
            accounts = [account] if account is not None else list((await self.db.scalars(
                select(SupplierAccount).where(SupplierAccount.state == "active").order_by(SupplierAccount.key)
                .limit(MAX_LISTED))).all())
            ids = [item.id for item in accounts]
            actors = list((await self.db.scalars(select(AgentActor).where(
                AgentActor.supplier_account_id.in_(ids)).order_by(AgentActor.id).limit(MAX_LISTED))).all()) \
                if ids else []
            pairs = set((await self.db.execute(select(SupplierModelSetting.account_id, SupplierModelSetting.catalog_entry_id)
                                               .where(SupplierModelSetting.account_id.in_(ids)))).all()) if ids else set()
            if actors:
                pairs.update((await self.db.execute(
                    select(AgentActor.supplier_account_id, AgentModelBinding.model_catalog_id)
                    .join(AgentModelBinding, AgentModelBinding.actor_id == AgentActor.id)
                    .where(AgentActor.id.in_([actor.id for actor in actors]),
                           AgentModelBinding.enabled.is_(True)))).all())
            entries = {item.id: item for item in (await self.db.scalars(select(AgentModelCatalogEntry).where(
                AgentModelCatalogEntry.id.in_({entry_id for _, entry_id in pairs})))).all()} if pairs else {}
            await self._load(ids)
        models = []
        for item in accounts:
            for model_entry in sorted((entries[entry_id] for account_ref, entry_id in pairs
                                       if account_ref == item.id and entry_id in entries), key=lambda value: value.key):
                models.append(self._compute(item, model_entry, actor=None, reason=None, now=now, access=access))
        agents = await self.agent_capacities([(actor, None) for actor in actors], access=access, now=now)
        return {"computed_at": now, "models": models, "agents": agents}
