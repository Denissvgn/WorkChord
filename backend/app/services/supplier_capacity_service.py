"""Model capacity: how much planned work a catalog model, and each agent bound to it, can still take.

A model's consumption weight on an account is the quota units one hour of
planned work uses (subscription: percent of the weekly window per hour; API:
money per hour). It is learned from recorded usage: the median of the model's
last 10 samples once at least 3 exist (``weight_source: measured``). A weight a
person enters wins until it is cleared (``weight_source: person``); the
measured median stays visible beside it as the suggested weight. Until a weight
exists the model is ``learning``.

Subscription samples are the weight samples written when a run is measured on
its own. API samples are settled runs: booked cost ÷ run hours.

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

from sqlalchemy import select

from app.authority import internal_authority
from app.commands import atomic_command
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry, AgentRun
from app.models.supplier_quota import (
    SupplierAccount,
    SupplierModelSetting,
    SupplierQuotaWindow,
    SupplierRunCharge,
    SupplierWeightSample,
)
from app.models.task import Task
from app.schemas.supplier_quota import SupplierModelSettingUpdate
from app.services.supplier_quota_service import (
    API_WINDOW,
    FULL,
    PERCENT,
    ZERO,
    SupplierQuotaError,
    SupplierQuotaService,
    _amount,
    lock_supplier_account,
    require_admin,
)
from app.utils.time import as_utc, utc_now

SAMPLES_REQUIRED = 3
SAMPLE_WINDOW = 10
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
    "target_utilization_percent": None,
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


class SupplierCapacityService:
    def __init__(self, db, quota: Optional[SupplierQuotaService] = None):
        self.db = db
        self.quota = quota or SupplierQuotaService(db)

    # ------------------------------------------------------------------ weights
    async def _setting(self, account_id: int, catalog_entry_id: int) -> Optional[SupplierModelSetting]:
        return await self.db.scalar(select(SupplierModelSetting).where(
            SupplierModelSetting.account_id == account_id, SupplierModelSetting.catalog_entry_id == catalog_entry_id))

    async def samples(self, account: SupplierAccount, catalog_entry_id: int) -> list[Decimal]:
        """The model's last samples, newest first (at most 10)."""
        if account.kind == "subscription":
            return [sample for sample in (await self.db.scalars(
                select(SupplierWeightSample.sample).where(
                    SupplierWeightSample.account_id == account.id,
                    SupplierWeightSample.catalog_entry_id == catalog_entry_id)
                .order_by(SupplierWeightSample.id.desc()).limit(SAMPLE_WINDOW))).all()]
        rows = (await self.db.execute(
            select(SupplierRunCharge.booked_total, SupplierRunCharge.run_started_at, SupplierRunCharge.run_ended_at)
            .where(SupplierRunCharge.account_id == account.id, SupplierRunCharge.catalog_entry_id == catalog_entry_id,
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
        setting = await self._setting(account_id, catalog_entry_id)
        return setting.weight_per_hour if setting is not None else None

    async def expected_charge(self, account: SupplierAccount, run: AgentRun,
                              catalog_entry_id: Optional[int]) -> tuple[Decimal, dict[str, Any]]:
        """Weight × the task's remaining effort (at most 8 h) when both are known, else the account default."""
        default = account.default_run_percent if account.kind == "subscription" else (account.default_run_charge or ZERO)
        weight = await self.weight(account.id, catalog_entry_id)
        effort = None
        if run.task_id is not None:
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
    def _window_view(self, view: Optional[dict], window: SupplierQuotaWindow) -> dict[str, Any]:
        view = view or {}
        return {"key": window.key, "applies_to": list(window.applies_to or []), "limit": window.quota_limit,
                "used": view.get("used"), "estimated": view.get("estimated"), "reserved": view.get("reserved"),
                "remaining": view.get("remaining"), "remaining_percent": view.get("remaining_percent"),
                "resets_at": view.get("resets_at"), "source": view.get("source"),
                "observed_at": view.get("observed_at"), "stale": view.get("stale", True),
                "reset_pending": view.get("reset_pending", False)}

    @staticmethod
    def _unknown(reason: str, now: datetime, **values: Any) -> dict[str, Any]:
        return {"status": "unknown", "reason": reason, "computed_at": now, "windows": [], **values}

    async def capacity(self, account: Optional[SupplierAccount], entry: Optional[AgentModelCatalogEntry], *,
                       actor: Optional[AgentActor] = None, reason: Optional[str] = None, access: str = FULL,
                       now: Optional[datetime] = None) -> dict[str, Any]:
        """The capacity of one model on one account, for one agent when ``actor`` is given."""
        now = as_utc(now or utc_now())
        with internal_authority(self.db):
            result = {**EMPTY_CAPACITY, **await self._capacity(account, entry, actor=actor, reason=reason, now=now)}
        return self._mask(result) if access == PERCENT else result

    async def _capacity(self, account, entry, *, actor, reason, now) -> dict[str, Any]:
        base: dict[str, Any] = {
            "actor_id": actor.id if actor is not None else None,
            "catalog_entry_id": entry.id if entry is not None else None,
            "catalog_key": entry.key if entry is not None else None,
        }
        if account is not None:
            base.update(account_id=account.id, account_key=account.key, account_kind=account.kind,
                        quota_unit=account.quota_unit, currency=account.currency, account_revision=account.revision)
            if actor is not None:
                base["share"] = "pool" if account.kind == "subscription" else "allocation"
        if entry is None:
            return self._unknown(reason or "model_binding_missing", now, **base)
        if entry.local_first:
            return self._unknown("local_model", now, **base)
        if account is None:
            return self._unknown(reason or "supplier_account_not_set", now, **base)
        setting = await self._setting(account.id, entry.id)
        base["weight"] = {
            "weight_per_hour": setting.weight_per_hour if setting else None,
            "source": setting.weight_source if setting else None,
            "person_weight": setting.person_weight if setting else None,
            "suggested_weight_per_hour": setting.measured_weight if setting else None,
            "sample_count": setting.sample_count if setting else 0,
            "samples_required": SAMPLES_REQUIRED,
            "revision": setting.revision if setting else None,
        }
        base["target_utilization_percent"] = (
            setting.default_target_utilization_percent
            if setting is not None and setting.default_target_utilization_percent is not None
            else account.default_target_utilization_percent)
        if account.state != "active":
            return self._unknown("supplier_account_disabled", now, **base)
        windows = [window for window in await self.quota._windows(account.id)
                   if (window.key == API_WINDOW if account.kind == "api" else _applies(window, entry.key))]
        views, remaining, binding = [], None, None
        measured = bool(windows)
        for window in windows:
            state = await self.quota._latest_state(window.id)
            view = self.quota._state_view(account, window, state, now, True)
            views.append(self._window_view(view, window))
            if view is None:
                measured = False
                continue
            if remaining is None or view["remaining"] < remaining:
                remaining, binding = view["remaining"], window.key
        base["windows"] = views
        if not measured:
            return {**base, "status": "unknown", "reason": "quota_not_measured", "computed_at": now}
        # Allocations are not kept yet: an agent draws on the whole remainder of its account.
        allocation = None
        available = max(remaining, ZERO)
        if allocation is not None:
            available = min(available, max(allocation, ZERO))
        base.update(binding_window=binding, account_remaining_units=_amount(remaining),
                    allocation_remaining=allocation, available_units=_amount(available))
        weight = base["weight"]["weight_per_hour"]
        if weight is None:
            return {**base, "status": "learning", "reason": "weight_learning", "computed_at": now}
        return {**base, "status": "available", "reason": None, "available_hours": _amount(available / weight),
                "computed_at": now}

    @staticmethod
    def _mask(result: dict[str, Any]) -> dict[str, Any]:
        """Planning readers see hours and percentages, never money or weights."""
        result = dict(result)
        if result.get("weight") is not None:
            result["weight"] = {**result["weight"], "weight_per_hour": None, "person_weight": None,
                                "suggested_weight_per_hour": None}
        if result.get("account_kind") == "api":
            result["account_remaining_units"] = result["available_units"] = result["allocation_remaining"] = None
            result["windows"] = [{**window, "limit": None, "used": None, "estimated": None, "reserved": None,
                                  "remaining": None} for window in result.get("windows", [])]
        return result

    async def _account_or_reason(self, actor: AgentActor) -> tuple[Optional[SupplierAccount], Optional[str]]:
        if actor.supplier_account_id is not None:
            account = await self.db.get(SupplierAccount, actor.supplier_account_id)
            if account is not None:
                return account, None
        return None, "supplier_account_unlinked" if actor.supplier_account_opt_out else "supplier_account_not_set"

    async def _default_entry(self, actor_id: int) -> Optional[AgentModelCatalogEntry]:
        return await self.db.scalar(
            select(AgentModelCatalogEntry).join(AgentModelBinding, AgentModelBinding.model_catalog_id == AgentModelCatalogEntry.id)
            .where(AgentModelBinding.actor_id == actor_id, AgentModelBinding.enabled.is_(True))
            .order_by(AgentModelBinding.is_default.desc(), AgentModelBinding.id).limit(1))

    async def agent_capacity(self, actor: AgentActor, entry: Optional[AgentModelCatalogEntry] = None, *,
                             access: str = FULL, now: Optional[datetime] = None) -> dict[str, Any]:
        """An agent's capacity on its default catalog model (or ``entry``, e.g. one of its bindings)."""
        with internal_authority(self.db):
            account, reason = await self._account_or_reason(actor)
            if entry is None:
                entry = await self._default_entry(actor.id)
        return await self.capacity(account, entry, actor=actor, reason=reason, access=access, now=now)

    async def model_capacity(self, entry: AgentModelCatalogEntry, *, access: str = FULL,
                             now: Optional[datetime] = None) -> dict[str, Any]:
        """A catalog model's capacity on the one account its agents draw on, or why there is none."""
        if entry.local_first:
            return await self.capacity(None, entry, access=access, now=now)
        resolution = await self.quota.resolve(catalog_key=entry.key)
        with internal_authority(self.db):
            account = await self.db.get(SupplierAccount, resolution["account_id"]) if resolution["account_id"] else None
        return await self.capacity(account, entry, reason=resolution["reason"], access=access, now=now)

    async def read(self, *, account_id: Optional[int] = None, catalog_key: Optional[str] = None,
                   actor_id: Optional[int] = None, access: str = FULL) -> dict[str, Any]:
        """Capacity per model and per agent, narrowed by account, catalog model or agent."""
        now = as_utc(utc_now())
        models: list[dict[str, Any]] = []
        agents: list[dict[str, Any]] = []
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
                agent = await self.agent_capacity(actor, entry, access=access, now=now)
                agents.append(agent)
                model_entry = entry or (await self.db.get(AgentModelCatalogEntry, agent["catalog_entry_id"])
                                        if agent["catalog_entry_id"] else None)
                if model_entry is not None:
                    owner, _ = await self._account_or_reason(actor)
                    models.append(await self.capacity(owner, model_entry, reason=agent["reason"] if owner is None else None,
                                                      access=access, now=now))
                return {"computed_at": now, "models": models, "agents": agents}
            if entry is not None:
                if account is not None:
                    models.append(await self.capacity(account, entry, access=access, now=now))
                else:
                    models.append(await self.model_capacity(entry, access=access, now=now))
                query = (select(AgentActor).join(AgentModelBinding, AgentModelBinding.actor_id == AgentActor.id)
                         .where(AgentModelBinding.model_catalog_id == entry.id, AgentModelBinding.enabled.is_(True),
                                AgentActor.supplier_account_id.is_not(None)))
                if account is not None:
                    query = query.where(AgentActor.supplier_account_id == account.id)
                for actor in (await self.db.scalars(query.order_by(AgentActor.id).limit(MAX_LISTED))).unique().all():
                    agents.append(await self.agent_capacity(actor, entry, access=access, now=now))
                return {"computed_at": now, "models": models, "agents": agents}
            accounts = [account] if account is not None else list((await self.db.scalars(
                select(SupplierAccount).where(SupplierAccount.state == "active").order_by(SupplierAccount.key)
                .limit(MAX_LISTED))).all())
            for item in accounts:
                actors = list((await self.db.scalars(select(AgentActor).where(
                    AgentActor.supplier_account_id == item.id).order_by(AgentActor.id).limit(MAX_LISTED))).all())
                entry_ids = set((await self.db.scalars(select(SupplierModelSetting.catalog_entry_id).where(
                    SupplierModelSetting.account_id == item.id))).all())
                if actors:
                    entry_ids.update((await self.db.scalars(select(AgentModelBinding.model_catalog_id).where(
                        AgentModelBinding.actor_id.in_([actor.id for actor in actors]),
                        AgentModelBinding.enabled.is_(True)))).all())
                entries = (await self.db.scalars(select(AgentModelCatalogEntry).where(
                    AgentModelCatalogEntry.id.in_(entry_ids)).order_by(AgentModelCatalogEntry.key))).all() \
                    if entry_ids else []
                for model_entry in entries:
                    models.append(await self.capacity(item, model_entry, access=access, now=now))
                for actor in actors:
                    agents.append(await self.agent_capacity(actor, access=access, now=now))
        return {"computed_at": now, "models": models, "agents": agents}
