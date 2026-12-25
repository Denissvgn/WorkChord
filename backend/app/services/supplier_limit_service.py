"""Limits on what agents may draw from their supplier account, and where work is refused because of them.

API accounts are billed by cost. Their month window's limit is the total a
person sets; each agent gets an allocation out of that total, and the
allocations never sum above it. Work is handed to an API agent only while both
its allocation and the total have at least ``min_reservation`` left (the
account field, else 1% of the total):

* at assignment creation and task lease (claim) the check runs without
  reserving anything;
* at run start it runs under the account lock and reserves
  ``min(expected charge, allocation remaining, total remaining)``. Parallel
  starts of one account serialize on that lock, so the only overshoot is a run
  whose actual cost exceeds its reservation. The reservation is released when
  the run's usage report is booked, or becomes its provisional charge.

Subscription accounts are measured by the agent. When a weekly window is
measured at 100% or more, the account gets a dispatch hold until the window's
measured reset: no new assignment, lease or run for its agents whose model the
window applies to. The hold ends by itself at the reset.

Reaching a limit is noticed once per window instance and limit: a notice names
the amounts and the PM actors and admins it is for, shows on the account, and
is sent as an ``agent.supplier_limit_reached`` event.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Any, Optional

from sqlalchemy import func, select

from app.authority import AuthorityError, internal_authority
from app.commands import atomic_command
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry
from app.models.supplier_quota import (
    SupplierAccount,
    SupplierCostAllocation,
    SupplierDispatchHold,
    SupplierLimitNotice,
    SupplierQuotaWindow,
    SupplierQuotaWindowState,
    SupplierRunCharge,
)
from app.services.supplier_quota_service import (
    API_WINDOW,
    FULL,
    HUNDRED,
    PERCENT,
    ZERO,
    SupplierQuotaError,
    SupplierQuotaService,
    _amount,
    _json,
    lock_actors,
    lock_supplier_account,
    month_bounds,
    require_admin,
)
from app.utils.time import as_utc, utc_now

SUPPLIER_COST_LIMIT_REACHED = "supplier_cost_limit_reached"
AGENT_COST_ALLOCATION_REACHED = "agent_cost_allocation_reached"
AGENT_COST_ALLOCATION_MISSING = "agent_cost_allocation_missing"
SUPPLIER_QUOTA_EXHAUSTED = "supplier_quota_exhausted"
COST_ALLOCATION_EXCEEDS_TOTAL = "cost_allocation_exceeds_total"
SUPPLIER_LIMIT_CODES = (SUPPLIER_COST_LIMIT_REACHED, AGENT_COST_ALLOCATION_REACHED, AGENT_COST_ALLOCATION_MISSING,
                        SUPPLIER_QUOTA_EXHAUSTED)
LIMIT_EVENT = "agent.supplier_limit_reached"
NOTICES_SHOWN = 20


def require_person_admin(authority) -> None:
    """Limits and allocations are set by a person with admin authority, never by an agent key."""
    require_admin(authority)
    if authority is not None and authority.kind == "agent":
        raise AuthorityError("person_admin_required",
                             "Only a person with admin authority sets supplier cost limits and allocations.")


def default_min_reservation(account: SupplierAccount, total: Decimal) -> Decimal:
    if account.min_reservation is not None:
        return _amount(account.min_reservation)
    return _amount(total / HUNDRED)


@dataclass
class CostPosition:
    """Where an API account (and one of its agents) stands in the current month, read fresh from the database."""

    account_id: int
    account_key: str
    currency: Optional[str]
    state_id: Optional[int]
    resets_at: datetime
    total: Decimal
    spent: Decimal
    reserved: Decimal
    min_reservation: Decimal
    actor_id: Optional[int] = None
    allocation: Optional[Decimal] = None
    agent_spent: Decimal = ZERO
    agent_reserved: Decimal = ZERO

    @property
    def remaining(self) -> Decimal:
        return _amount(self.total - self.spent - self.reserved)

    @property
    def agent_remaining(self) -> Optional[Decimal]:
        if self.allocation is None:
            return None
        return _amount(self.allocation - self.agent_spent - self.agent_reserved)

    @property
    def total_reached(self) -> bool:
        """No room for even the smallest reservation once what was spent is counted."""
        return self.total - self.spent < self.min_reservation

    @property
    def allocation_reached(self) -> bool:
        return self.allocation is not None and self.allocation - self.agent_spent < self.min_reservation

    def context(self, requested: Optional[Decimal] = None, limit: Optional[str] = None) -> dict[str, Any]:
        values: dict[str, Any] = {
            "account_id": self.account_id, "account_key": self.account_key, "actor_id": self.actor_id,
            "currency": self.currency, "total": self.total, "spent": self.spent, "reserved": self.reserved,
            "remaining": self.remaining, "allocation": self.allocation, "agent_spent": self.agent_spent,
            "agent_reserved": self.agent_reserved, "agent_remaining": self.agent_remaining,
            "min_reservation": self.min_reservation, "resets_at": self.resets_at,
        }
        if limit is not None:
            values["limit"] = limit
        if requested is not None:
            values["requested"] = requested
        return _json(values)


def _refusal(code: str, message: str, **context: Any):
    from app.services.agent_routing_service import AgentRoutingConflictError

    return AgentRoutingConflictError(code, message, **context)


class SupplierLimitService:
    def __init__(self, db, quota: Optional[SupplierQuotaService] = None):
        self.db = db
        self.quota = quota or SupplierQuotaService(db)

    @property
    def _authority(self):
        return self.db.info.get("authority")

    # ------------------------------------------------------------------ fresh reads
    async def _month_window(self, account_id: int) -> Optional[tuple[int, Decimal]]:
        row = (await self.db.execute(select(SupplierQuotaWindow.id, SupplierQuotaWindow.quota_limit).where(
            SupplierQuotaWindow.account_id == account_id, SupplierQuotaWindow.key == API_WINDOW))).first()
        return (row[0], _amount(Decimal(str(row[1])))) if row is not None else None

    async def position(self, account: SupplierAccount, actor_id: Optional[int] = None, *,
                       now: Optional[datetime] = None) -> Optional[CostPosition]:
        """The account's month (and the agent's share of it), as it stands at ``now``.

        Reads columns, not mapped rows, so a check made before the account lock
        never leaves a stale window state behind for the locked check after it.
        """
        now = as_utc(now or utc_now())
        window = await self._month_window(account.id)
        if window is None:
            return None
        window_id, total = window
        state = (await self.db.execute(
            select(SupplierQuotaWindowState.id, SupplierQuotaWindowState.starts_at, SupplierQuotaWindowState.resets_at,
                   SupplierQuotaWindowState.used)
            .where(SupplierQuotaWindowState.window_id == window_id)
            .order_by(SupplierQuotaWindowState.starts_at.desc(), SupplierQuotaWindowState.id.desc()).limit(1))).first()
        state_id: Optional[int] = None
        spent = ZERO
        if state is None or now >= as_utc(state.resets_at):
            # A passed reset: the next month starts empty; open reservations move into it.
            _, resets_at = month_bounds(now, account.billing_cycle_day)
        else:
            state_id, resets_at, spent = state.id, as_utc(state.resets_at), _amount(Decimal(str(state.used)))

        async def open_total(*conditions) -> Decimal:
            value = await self.db.scalar(select(func.coalesce(func.sum(SupplierRunCharge.expected_amount), 0)).where(
                SupplierRunCharge.account_id == account.id, SupplierRunCharge.estimate_open.is_(True), *conditions))
            return _amount(Decimal(str(value or 0)))

        position = CostPosition(
            account_id=account.id, account_key=account.key, currency=account.currency, state_id=state_id,
            resets_at=resets_at, total=total, spent=spent, reserved=await open_total(),
            min_reservation=default_min_reservation(account, total), actor_id=actor_id)
        if actor_id is not None:
            allocation = await self.db.scalar(select(SupplierCostAllocation.amount).where(
                SupplierCostAllocation.account_id == account.id, SupplierCostAllocation.actor_id == actor_id))
            position.allocation = _amount(Decimal(str(allocation))) if allocation is not None else None
            position.agent_reserved = await open_total(SupplierRunCharge.actor_id == actor_id)
            if state_id is not None:
                booked = await self.db.scalar(select(func.coalesce(func.sum(SupplierRunCharge.booked_total), 0)).where(
                    SupplierRunCharge.account_id == account.id, SupplierRunCharge.actor_id == actor_id,
                    SupplierRunCharge.window_state_id == state_id, SupplierRunCharge.estimate_open.is_(False)))
                position.agent_spent = _amount(Decimal(str(booked or 0)))
        return position

    async def _actor_account(self, actor: AgentActor) -> Optional[SupplierAccount]:
        account_id = await self.db.scalar(select(AgentActor.supplier_account_id).where(AgentActor.id == actor.id))
        if account_id is None:
            return None
        account = await self.db.get(SupplierAccount, account_id)
        return account if account is not None and account.state == "active" else None

    async def _catalog_key(self, actor_id: int) -> Optional[str]:
        return await self.db.scalar(
            select(AgentModelCatalogEntry.key).join(AgentModelBinding,
                                                    AgentModelBinding.model_catalog_id == AgentModelCatalogEntry.id)
            .where(AgentModelBinding.actor_id == actor_id, AgentModelBinding.enabled.is_(True))
            .order_by(AgentModelBinding.is_default.desc(), AgentModelBinding.id).limit(1))

    async def active_holds(self, account: SupplierAccount, *, catalog_key: Optional[str] = None,
                           any_model: bool = True, now: Optional[datetime] = None) -> list[dict[str, Any]]:
        """Weekly-exhausted holds in force; with ``any_model`` off, only those whose window applies to the model."""
        now = as_utc(now or utc_now())
        rows = (await self.db.execute(
            select(SupplierDispatchHold.id, SupplierDispatchHold.reason, SupplierDispatchHold.until,
                   SupplierDispatchHold.created_at, SupplierQuotaWindow.key, SupplierQuotaWindow.applies_to,
                   SupplierQuotaWindowState.used, SupplierQuotaWindowState.last_source,
                   SupplierQuotaWindowState.last_observed_at)
            .join(SupplierQuotaWindowState, SupplierQuotaWindowState.id == SupplierDispatchHold.window_state_id)
            .join(SupplierQuotaWindow, SupplierQuotaWindow.id == SupplierQuotaWindowState.window_id)
            .where(SupplierDispatchHold.account_id == account.id, SupplierDispatchHold.lifted_at.is_(None),
                   SupplierDispatchHold.until > now)
            .order_by(SupplierDispatchHold.until.desc(), SupplierDispatchHold.id))).all()
        holds = []
        for row in rows:
            applies_to = list(row.applies_to or [])
            if not any_model and applies_to and catalog_key not in applies_to:
                continue
            holds.append({"id": row.id, "reason": row.reason, "window_key": row.key, "applies_to": applies_to,
                          "used_percent": _amount(Decimal(str(row.used))), "resets_at": as_utc(row.until),
                          "since": as_utc(row.created_at), "source": row.last_source,
                          "observed_at": as_utc(row.last_observed_at) if row.last_observed_at else None})
        return holds

    async def hold_ends(self, window_ids) -> dict[int, datetime]:
        """The latest end of each window's dispatch holds that nothing lifted; one that lies ahead is in force.

        It includes the hold of an instance that an early reset closed: the server keeps it until its own end.
        """
        rows = (await self.db.execute(
            select(SupplierQuotaWindowState.window_id, func.max(SupplierDispatchHold.until))
            .join(SupplierDispatchHold, SupplierDispatchHold.window_state_id == SupplierQuotaWindowState.id)
            .where(SupplierQuotaWindowState.window_id.in_(window_ids), SupplierDispatchHold.lifted_at.is_(None))
            .group_by(SupplierQuotaWindowState.window_id))).all()
        return {window_id: as_utc(until) for window_id, until in rows}

    # ------------------------------------------------------------------ checks
    def _cost_refusal(self, position: CostPosition, requested: Decimal):
        if position.allocation is None:
            return _refusal(AGENT_COST_ALLOCATION_MISSING,
                             "This API agent has no cost allocation; an admin must give it a share of the total.",
                             **position.context(requested, "allocation"))
        if position.remaining < position.min_reservation:
            return _refusal(SUPPLIER_COST_LIMIT_REACHED,
                            "The supplier account's cost total for this period is reached.",
                            **position.context(requested, "total"))
        if position.agent_remaining < position.min_reservation:
            return _refusal(AGENT_COST_ALLOCATION_REACHED,
                            "This agent's cost allocation for this period is reached.",
                            **position.context(requested, "allocation"))
        return None

    def _hold_refusal(self, account: SupplierAccount, actor_id: int, holds: list[dict[str, Any]]):
        hold = holds[0]
        return _refusal(SUPPLIER_QUOTA_EXHAUSTED,
                        "The supplier's weekly quota is used up; no work is handed out until it resets.",
                        **_json({"account_id": account.id, "account_key": account.key, "actor_id": actor_id,
                                 "window_key": hold["window_key"], "used_percent": hold["used_percent"],
                                 "resets_at": hold["resets_at"], "source": hold["source"],
                                 "observed_at": hold["observed_at"]}))

    async def refusal_for(self, actor: AgentActor, *, now: Optional[datetime] = None, binding_id=None, decision=None):
        """Why no work may be handed to this agent now, as a refusal, or None. Reserves nothing."""
        now = as_utc(now or utc_now())
        with internal_authority(self.db):
            from app.services.quota_coverage import resolve_coverage
            decision = decision or await resolve_coverage(self.db, actor.id, binding_id)
            if decision.mode == "free_local":
                return None
            account = await self._actor_account(actor)
            if account is None:
                return None
            if account.kind == "subscription":
                holds = await self.active_holds(account, catalog_key=decision.catalog_key or await self._catalog_key(actor.id),
                                                any_model=False, now=now)
                return self._hold_refusal(account, actor.id, holds) if holds else None
            position = await self.position(account, actor.id, now=now)
            if position is None:
                return None
            return self._cost_refusal(position, _amount(account.default_run_charge or ZERO))

    async def require_dispatchable(self, actor: AgentActor, *, now: Optional[datetime] = None, binding_id=None) -> None:
        from app.services.quota_coverage import require_coverage
        decision = await require_coverage(self.db, actor.id, binding_id)
        refusal = await self.refusal_for(actor, now=now, binding_id=binding_id, decision=decision)
        if refusal is not None:
            raise refusal

    async def binding_blockers(self, coverage, *, now=None):
        """Check each reviewed binding against its own source and model-specific holds."""
        now = as_utc(now or utc_now())
        links = {key: item.account.id for key, item in coverage.items()
                 if item.account and item.account.state == "active"}
        accounts = {item.account.id: item.account for item in coverage.values() if item.account}
        api = [key for key, ident in links.items() if accounts[ident].kind == "api"]
        costs = {}
        with internal_authority(self.db):
            if api:
                await self._api_blockers(api, links, accounts, now, costs)
            holds = (await self.db.execute(
                select(SupplierDispatchHold.account_id, SupplierQuotaWindow.applies_to)
                .join(SupplierQuotaWindowState, SupplierQuotaWindowState.id == SupplierDispatchHold.window_state_id)
                .join(SupplierQuotaWindow, SupplierQuotaWindow.id == SupplierQuotaWindowState.window_id)
                .where(SupplierDispatchHold.account_id.in_(set(links.values())),
                       SupplierDispatchHold.lifted_at.is_(None), SupplierDispatchHold.until > now))).all() if links else []
        blocked = {}
        for key, item in coverage.items():
            for binding, entry in item.bindings:
                decision = item.resolve(binding.id)
                if decision.reason:
                    blocked[binding.id] = decision.reason
                elif decision.mode == "api" and costs.get(key):
                    blocked[binding.id] = costs[key]
                elif decision.mode == "subscription" and any(
                        account == decision.account_id and (not keys or entry.key in keys) for account, keys in holds):
                    blocked[binding.id] = SUPPLIER_QUOTA_EXHAUSTED
        return blocked

    async def blockers(self, actor_ids, *, now: Optional[datetime] = None) -> dict[int, Optional[str]]:
        """The refusal code (or None) for each agent, read in a fixed number of queries however many agents.

        For queue reads: the same rules as ``refusal_for``, evaluated in memory
        from one read of the agents' accounts, allocations, month states,
        open reservations, bookings, model bindings and holds.
        """
        now = as_utc(now or utc_now())
        ids = sorted({actor_id for actor_id in actor_ids if actor_id is not None})
        result: dict[int, Optional[str]] = {actor_id: None for actor_id in ids}
        if not ids:
            return result
        with internal_authority(self.db):
            links = {row.id: row.supplier_account_id for row in (await self.db.execute(
                select(AgentActor.id, AgentActor.supplier_account_id).where(
                    AgentActor.id.in_(ids), AgentActor.supplier_account_id.is_not(None)))).all()}
            if not links:
                return result
            accounts = {account.id: account for account in (await self.db.scalars(select(SupplierAccount).where(
                SupplierAccount.id.in_(set(links.values())), SupplierAccount.state == "active"))).all()}
            subscription = [actor_id for actor_id, account_id in links.items()
                            if account_id in accounts and accounts[account_id].kind == "subscription"]
            api = [actor_id for actor_id, account_id in links.items()
                   if account_id in accounts and accounts[account_id].kind == "api"]
            if subscription:
                keys: dict[int, Optional[str]] = {}
                for actor_id, key in (await self.db.execute(
                        select(AgentModelBinding.actor_id, AgentModelCatalogEntry.key)
                        .join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == AgentModelBinding.model_catalog_id)
                        .where(AgentModelBinding.actor_id.in_(subscription), AgentModelBinding.enabled.is_(True))
                        .order_by(AgentModelBinding.actor_id, AgentModelBinding.is_default.desc(),
                                  AgentModelBinding.id))).all():
                    keys.setdefault(actor_id, key)
                holds = (await self.db.execute(
                    select(SupplierDispatchHold.account_id, SupplierQuotaWindow.applies_to)
                    .join(SupplierQuotaWindowState, SupplierQuotaWindowState.id == SupplierDispatchHold.window_state_id)
                    .join(SupplierQuotaWindow, SupplierQuotaWindow.id == SupplierQuotaWindowState.window_id)
                    .where(SupplierDispatchHold.account_id.in_({links[actor_id] for actor_id in subscription}),
                           SupplierDispatchHold.lifted_at.is_(None), SupplierDispatchHold.until > now))).all()
                for actor_id in subscription:
                    if any(account_id == links[actor_id] and (not applies_to or keys.get(actor_id) in applies_to)
                           for account_id, applies_to in holds):
                        result[actor_id] = SUPPLIER_QUOTA_EXHAUSTED
            if api:
                await self._api_blockers(api, links, accounts, now, result)
        return result

    async def _api_blockers(self, api: list[int], links: dict[int, int], accounts: dict[int, SupplierAccount],
                            now: datetime, result: dict[int, Optional[str]]) -> None:
        positions = await self.agent_positions({actor_id: accounts[links[actor_id]] for actor_id in api}, now=now)
        for actor_id, position in positions.items():
            account = accounts[links[actor_id]]
            refusal = self._cost_refusal(position, _amount(account.default_run_charge or ZERO))
            result[actor_id] = refusal.code if refusal is not None else None

    async def agent_positions(self, agents: dict[int, SupplierAccount], *,
                              now: Optional[datetime] = None) -> dict[int, CostPosition]:
        """Each API agent's month position on its account, in a fixed number of queries however many agents."""
        now = as_utc(now or utc_now())
        agents = {actor_id: account for actor_id, account in agents.items() if account.kind == "api"}
        if not agents:
            return {}
        api = list(agents)
        links = {actor_id: account.id for actor_id, account in agents.items()}
        accounts = {account.id: account for account in agents.values()}
        positions: dict[int, CostPosition] = {}
        account_ids = set(accounts)
        windows = {row.account_id: (row.id, _amount(Decimal(str(row.quota_limit)))) for row in (await self.db.execute(
            select(SupplierQuotaWindow.account_id, SupplierQuotaWindow.id, SupplierQuotaWindow.quota_limit).where(
                SupplierQuotaWindow.account_id.in_(account_ids), SupplierQuotaWindow.key == API_WINDOW))).all()}
        latest: dict[int, Any] = {}
        if windows:
            for row in (await self.db.execute(
                    select(SupplierQuotaWindowState.window_id, SupplierQuotaWindowState.id,
                           SupplierQuotaWindowState.resets_at, SupplierQuotaWindowState.used)
                    .where(SupplierQuotaWindowState.window_id.in_([window_id for window_id, _ in windows.values()]))
                    .order_by(SupplierQuotaWindowState.window_id, SupplierQuotaWindowState.starts_at.desc(),
                              SupplierQuotaWindowState.id.desc()))).all():
                latest.setdefault(row.window_id, row)
        reserved: dict[tuple[int, Optional[int]], Decimal] = {}
        for account_id, actor_id, total in (await self.db.execute(
                select(SupplierRunCharge.account_id, SupplierRunCharge.actor_id,
                       func.coalesce(func.sum(SupplierRunCharge.expected_amount), 0))
                .where(SupplierRunCharge.account_id.in_(account_ids), SupplierRunCharge.estimate_open.is_(True))
                .group_by(SupplierRunCharge.account_id, SupplierRunCharge.actor_id))).all():
            reserved[(account_id, actor_id)] = _amount(Decimal(str(total or 0)))
        booked: dict[tuple[int, Optional[int], Optional[int]], Decimal] = {}
        for actor_id, state_id, total in (await self.db.execute(
                select(SupplierRunCharge.actor_id, SupplierRunCharge.window_state_id,
                       func.coalesce(func.sum(SupplierRunCharge.booked_total), 0))
                .where(SupplierRunCharge.account_id.in_(account_ids), SupplierRunCharge.actor_id.in_(api),
                       SupplierRunCharge.estimate_open.is_(False))
                .group_by(SupplierRunCharge.actor_id, SupplierRunCharge.window_state_id))).all():
            booked[(actor_id, state_id)] = _amount(Decimal(str(total or 0)))
        allocations = {(row.account_id, row.actor_id): _amount(Decimal(str(row.amount))) for row in (
            await self.db.execute(select(SupplierCostAllocation.account_id, SupplierCostAllocation.actor_id,
                                         SupplierCostAllocation.amount).where(
                SupplierCostAllocation.actor_id.in_(api), SupplierCostAllocation.account_id.in_(account_ids)))).all()}
        for actor_id in api:
            account = accounts[links[actor_id]]
            if account.id not in windows:
                continue
            window_id, total = windows[account.id]
            state = latest.get(window_id)
            state_id, spent = None, ZERO
            if state is None or now >= as_utc(state.resets_at):
                _, resets_at = month_bounds(now, account.billing_cycle_day)
            else:
                state_id, resets_at, spent = state.id, as_utc(state.resets_at), _amount(Decimal(str(state.used)))
            position = CostPosition(
                account_id=account.id, account_key=account.key, currency=account.currency, state_id=state_id,
                resets_at=resets_at, total=total, spent=spent,
                reserved=_amount(sum((amount for (account_id, _), amount in reserved.items()
                                      if account_id == account.id), ZERO)),
                min_reservation=default_min_reservation(account, total), actor_id=actor_id,
                allocation=allocations.get((account.id, actor_id)),
                agent_spent=booked.get((actor_id, state_id), ZERO) if state_id is not None else ZERO,
                agent_reserved=reserved.get((account.id, actor_id), ZERO))
            positions[actor_id] = position
        return positions

    async def blocker(self, actor: AgentActor, *, now: Optional[datetime] = None, cache: Optional[dict] = None,
                      binding_id=None
                      ) -> Optional[str]:
        """One agent's refusal code; ``cache`` keeps the answers of one queue read, filled in a batch."""
        if binding_id is not None or not actor.supplier_account_id:
            from app.services.quota_coverage import coverage_required, resolve_coverage
            key = (actor.id, binding_id)
            if cache is not None and key in cache:
                return cache[key]
            decision = await resolve_coverage(self.db, actor.id, binding_id)
            reason = None
            if decision.reason and await coverage_required(self.db, actor):
                reason = decision.reason
            elif decision.account_id:
                refusal = await self.refusal_for(actor, now=now, decision=decision)
                reason = refusal.code if refusal else None
            if cache is not None:
                cache[key] = reason
            return reason
        if cache is not None and actor.id in cache:
            return cache[actor.id]
        found = await self.blockers([actor.id], now=now)
        if cache is not None:
            cache.update(found)
        return found.get(actor.id)

    async def reserve(self, account: SupplierAccount, actor_id: int, expected: Decimal, *,
                      now: datetime, catalog_key=None) -> tuple[Decimal, dict[str, Any]]:
        """Check and size a run's reservation. Call with the actor and then the account locked.

        Returns ``min(expected, agent remaining, total remaining)``, or raises
        the refusal that names the limit and the amounts.
        """
        expected = _amount(expected)
        if account.kind == "subscription":
            holds = await self.active_holds(account, catalog_key=catalog_key or await self._catalog_key(actor_id), any_model=False,
                                            now=now)
            if holds:
                raise self._hold_refusal(account, actor_id, holds)
            return expected, {}
        position = await self.position(account, actor_id, now=now)
        if position is None:
            return expected, {}
        refusal = self._cost_refusal(position, expected)
        if refusal is not None:
            raise refusal
        reservation = max(ZERO, min(expected, position.agent_remaining, position.remaining))
        return _amount(reservation), {"expected_charge": expected, "reservation": reservation,
                                      "agent_remaining": position.agent_remaining, "remaining": position.remaining}

    # ------------------------------------------------------------------ holds and notices
    async def _pm_recipients(self, actor_ids: list[int]) -> list[int]:
        """PM actors of the autonomy topologies containing these agents; every active PM when there are none."""
        from app.models.autonomy import AgentAutonomyTopologyMember

        member = AgentAutonomyTopologyMember.__table__.alias("member")
        peer = AgentAutonomyTopologyMember.__table__.alias("peer")
        ids: list[int] = []
        if actor_ids:
            ids = list((await self.db.scalars(
                select(AgentActor.id).join(peer, peer.c.actor_id == AgentActor.id)
                .join(member, member.c.topology_id == peer.c.topology_id)
                .where(member.c.actor_id.in_(actor_ids), AgentActor.role == "pm", AgentActor.enabled.is_(True))
                .distinct().order_by(AgentActor.id))).all())
        if not ids:
            ids = list((await self.db.scalars(select(AgentActor.id).where(
                AgentActor.role == "pm", AgentActor.enabled.is_(True)).order_by(AgentActor.id))).all())
        return ids

    async def _notice(self, account: SupplierAccount, state_id: int, kind: str, ref: str, *,
                      actor_id: Optional[int], actors: list[int], details: dict[str, Any]) -> Optional[SupplierLimitNotice]:
        """Record and send a notice once per window instance and limit. Call under the account lock."""
        exists = await self.db.scalar(select(SupplierLimitNotice.id).where(
            SupplierLimitNotice.window_state_id == state_id, SupplierLimitNotice.limit_ref == ref))
        if exists is not None:
            return None
        pm_ids = await self._pm_recipients(actors)
        notice = SupplierLimitNotice(
            account_id=account.id, window_state_id=state_id, limit_kind=kind, limit_ref=ref, actor_id=actor_id,
            details=_json({**details, "recipients": {"pm_actor_ids": pm_ids, "admins": "workspace_owner_or_operator"}}))
        self.db.add(notice)
        await self.db.flush()
        from app.services.outbound_webhook_service import emit_outbound_webhook_event
        await emit_outbound_webhook_event(
            self.db, commit=False, event_type=LIMIT_EVENT, entity_type="supplier_account", entity_id=account.id,
            data=_json({"notice_id": notice.id, "account_id": account.id, "account_key": account.key,
                        "limit_kind": kind, "limit_ref": ref, "actor_id": actor_id, "pm_actor_ids": pm_ids,
                        "resets_at": details.get("resets_at")}))
        return notice

    async def after_change(self, account: SupplierAccount, *, now: Optional[datetime] = None) -> None:
        """Bring holds and notices up to date after the account's quota changed. Call under the account lock."""
        now = as_utc(now or utc_now())
        with internal_authority(self.db):
            await self.db.flush()
            if account.state != "active":
                return
            if account.kind == "subscription":
                await self._sync_holds(account, now)
            else:
                await self._cost_notices(account, now)
            await self.db.flush()

    async def _sync_holds(self, account: SupplierAccount, now: datetime) -> None:
        windows = list((await self.db.scalars(select(SupplierQuotaWindow).where(
            SupplierQuotaWindow.account_id == account.id).order_by(SupplierQuotaWindow.key))).all())
        actor_ids = list((await self.db.scalars(select(AgentActor.id).where(
            AgentActor.supplier_account_id == account.id))).all())
        for window in windows:
            state = await self.db.scalar(select(SupplierQuotaWindowState).where(
                SupplierQuotaWindowState.window_id == window.id).order_by(
                SupplierQuotaWindowState.starts_at.desc(), SupplierQuotaWindowState.id.desc()).limit(1)
                .execution_options(populate_existing=True))
            if state is None:
                continue
            hold = await self.db.scalar(select(SupplierDispatchHold).where(
                SupplierDispatchHold.window_state_id == state.id, SupplierDispatchHold.reason == "weekly_exhausted")
                .execution_options(populate_existing=True))
            resets_at = as_utc(state.resets_at)
            exhausted = state.used >= window.quota_limit and now < resets_at
            if exhausted:
                if hold is None:
                    self.db.add(SupplierDispatchHold(account_id=account.id, window_state_id=state.id,
                                                     reason="weekly_exhausted", until=resets_at))
                    self.quota._entry(account, "configuration", state=state, used_after=state.used, details={
                        "action": "dispatch_hold", "window_key": window.key, "used_percent": state.used,
                        "until": resets_at})
                elif hold.lifted_at is not None or as_utc(hold.until) != resets_at:
                    hold.lifted_at, hold.until = None, resets_at
                await self._notice(account, state.id, "weekly", f"weekly:{window.key}", actor_id=None,
                                   actors=actor_ids, details={"window_key": window.key, "used_percent": state.used,
                                                              "resets_at": resets_at})
            elif hold is not None and hold.lifted_at is None and now < as_utc(hold.until):
                hold.lifted_at = now
                self.quota._entry(account, "configuration", state=state, used_after=state.used, details={
                    "action": "dispatch_hold_lifted", "window_key": window.key, "used_percent": state.used})

    async def _cost_notices(self, account: SupplierAccount, now: datetime) -> None:
        position = await self.position(account, now=now)
        if position is None or position.state_id is None:
            return
        actor_ids = list((await self.db.scalars(select(AgentActor.id).where(
            AgentActor.supplier_account_id == account.id).order_by(AgentActor.id))).all())
        if position.total_reached:
            await self._notice(account, position.state_id, "total", "total", actor_id=None, actors=actor_ids,
                               details=position.context(limit="total"))
        allocated = (await self.db.scalars(select(SupplierCostAllocation.actor_id).where(
            SupplierCostAllocation.account_id == account.id).order_by(SupplierCostAllocation.actor_id))).all()
        for actor_id in allocated:
            agent = await self.position(account, actor_id, now=now)
            if agent is not None and agent.allocation_reached:
                await self._notice(account, position.state_id, "allocation", f"allocation:{actor_id}",
                                   actor_id=actor_id, actors=[actor_id], details=agent.context(limit="allocation"))

    # ------------------------------------------------------------------ reads
    async def view(self, account: SupplierAccount, *, access: str = FULL,
                   now: Optional[datetime] = None) -> dict[str, Any]:
        """The account's limits for its read: cost limits (API), holds (subscription) and recent notices."""
        now = as_utc(now or utc_now())
        amounts = access != PERCENT
        with internal_authority(self.db):
            notices = (await self.db.scalars(select(SupplierLimitNotice).where(
                SupplierLimitNotice.account_id == account.id).order_by(SupplierLimitNotice.id.desc())
                .limit(NOTICES_SHOWN))).all()
            result: dict[str, Any] = {
                "cost_limits": await self._cost_view(account, amounts, now) if account.kind == "api" else None,
                "dispatch_holds": [] if account.kind == "api" else await self.active_holds(account, now=now),
                "limit_notices": [{
                    "id": notice.id, "limit_kind": notice.limit_kind, "limit_ref": notice.limit_ref,
                    "actor_id": notice.actor_id, "window_state_id": notice.window_state_id,
                    "created_at": notice.created_at,
                    "details": (notice.details or {}) if amounts and access == FULL else _public_notice(notice, amounts),
                } for notice in notices],
            }
        return result

    async def _cost_view(self, account: SupplierAccount, amounts: bool, now: datetime) -> Optional[dict[str, Any]]:
        position = await self.position(account, now=now)
        if position is None:
            return None
        rows = (await self.db.execute(
            select(SupplierCostAllocation, AgentActor.name).join(AgentActor, AgentActor.id == SupplierCostAllocation.actor_id)
            .where(SupplierCostAllocation.account_id == account.id).order_by(SupplierCostAllocation.actor_id))).all()
        allocations = []
        allocated = ZERO
        for allocation, name in rows:
            agent = await self.position(account, allocation.actor_id, now=now)
            allocated += allocation.amount
            allocations.append(_allocation_view(allocation, name, agent, position.total, amounts))
        total = position.total

        def percent(value: Decimal) -> Decimal:
            return _amount(value * HUNDRED / total) if total else ZERO

        view = {
            "currency": account.currency, "resets_at": position.resets_at,
            "total": total if amounts else None, "spent": position.spent if amounts else None,
            "reserved": position.reserved if amounts else None,
            "remaining": position.remaining if amounts else None,
            "min_reservation": position.min_reservation if amounts else None,
            "allocated": _amount(allocated) if amounts else None,
            "unallocated": _amount(total - allocated) if amounts else None,
            "spent_percent": percent(position.spent), "reserved_percent": percent(position.reserved),
            "allocated_percent": percent(allocated),
            "limit_reached": position.total_reached or position.remaining < position.min_reservation,
            "allocations": allocations,
        }
        return view

    async def list_allocations(self, account_id: int, *, access: str = FULL) -> dict[str, Any]:
        with internal_authority(self.db):
            account = await self.quota._account(account_id)
            if account.kind != "api":
                raise SupplierQuotaError("supplier_account_not_api", "Only API accounts have cost allocations.", 422)
            return await self._cost_view(account, access != PERCENT, as_utc(utc_now()))

    # ------------------------------------------------------------------ admin commands
    async def _allocated_except(self, account_id: int, actor_id: Optional[int]) -> Decimal:
        query = select(func.coalesce(func.sum(SupplierCostAllocation.amount), 0)).where(
            SupplierCostAllocation.account_id == account_id)
        if actor_id is not None:
            query = query.where(SupplierCostAllocation.actor_id != actor_id)
        return _amount(Decimal(str(await self.db.scalar(query) or 0)))

    @atomic_command
    async def set_allocation(self, account_id: int, actor_id: int, data) -> dict[str, Any]:
        """Set an API agent's share of the total; raising it needs a reason; the shares never exceed the total."""
        require_person_admin(self._authority)
        # The actor before the account, as every supplier path takes them.
        actor = (await lock_actors(self.db, [actor_id])).get(actor_id)
        if actor is None:
            raise LookupError("Agent actor not found")
        account = await lock_supplier_account(self.db, account_id)
        self.quota._check_revision(account, data.expected_revision)
        if account.kind != "api":
            raise SupplierQuotaError("supplier_account_not_api",
                                     "Only API accounts have cost allocations; a subscription's quota is its limit.",
                                     422)
        if actor.supplier_account_id != account.id:
            raise SupplierQuotaError("supplier_actor_not_linked", "The actor is not linked to this account.", 404)
        with internal_authority(self.db):
            current = await self.db.scalar(select(SupplierCostAllocation).where(
                SupplierCostAllocation.account_id == account.id, SupplierCostAllocation.actor_id == actor.id)
                .execution_options(populate_existing=True))
            amount = _amount(data.amount)
            previous = current.amount if current is not None else None
            if previous is not None and previous == amount:
                return await self.quota.account_view(account)
            if (previous is None or amount > previous) and not data.reason:
                raise SupplierQuotaError("supplier_reason_required",
                                         "Giving an agent a larger cost allocation needs a reason.", 422)
            window = await self._month_window(account.id)
            total = window[1] if window is not None else ZERO
            allocated = await self._allocated_except(account.id, actor.id)
            if allocated + amount > total:
                raise SupplierQuotaError(
                    COST_ALLOCATION_EXCEEDS_TOTAL, "The allocations would sum above the account's total.",
                    **_json({"total": total, "allocated": allocated, "requested": amount,
                             "currency": account.currency, "actor_id": actor.id}))
            principal_id = self.quota._principal_id()
            if current is None:
                current = SupplierCostAllocation(account_id=account.id, actor_id=actor.id, amount=amount,
                                                 currency=account.currency, revision=1,
                                                 set_by_principal_id=principal_id, reason=data.reason)
                self.db.add(current)
            else:
                current.amount, current.reason, current.set_by_principal_id = amount, data.reason, principal_id
                current.revision += 1
            self.quota._entry(account, "configuration", actor_id=actor.id, reason=data.reason, details={
                "action": "allocation_set", "actor_id": actor.id, "previous": previous, "amount": amount,
                "currency": account.currency, "allocated_after": allocated + amount, "total": total})
            await self.db.flush()
            await self.after_change(account)
            return await self.quota.account_view(account)

    @atomic_command
    async def remove_allocation(self, account_id: int, actor_id: int, data) -> dict[str, Any]:
        require_person_admin(self._authority)
        await lock_actors(self.db, [actor_id])
        account = await lock_supplier_account(self.db, account_id)
        self.quota._check_revision(account, data.expected_revision)
        with internal_authority(self.db):
            current = await self.db.scalar(select(SupplierCostAllocation).where(
                SupplierCostAllocation.account_id == account.id, SupplierCostAllocation.actor_id == actor_id))
            if current is None:
                raise SupplierQuotaError("supplier_allocation_not_found", "The agent has no cost allocation.", 404)
            self.quota._entry(account, "configuration", actor_id=actor_id, reason=data.reason, details={
                "action": "allocation_removed", "actor_id": actor_id, "previous": current.amount,
                "currency": account.currency})
            await self.db.delete(current)
            await self.db.flush()
            return await self.quota.account_view(account)

    async def drop_allocations(self, account: SupplierAccount, actor_ids, *, reason: Optional[str],
                               cause: str) -> None:
        """Remove the allocations of agents leaving the account, so their share of the total is free again.

        Call under the account lock; each removal is a ledger entry naming the cause.
        """
        ids = [actor_id for actor_id in actor_ids if actor_id is not None]
        if not ids:
            return
        with internal_authority(self.db):
            rows = (await self.db.scalars(select(SupplierCostAllocation).where(
                SupplierCostAllocation.account_id == account.id, SupplierCostAllocation.actor_id.in_(ids))
                .order_by(SupplierCostAllocation.actor_id))).all()
            for row in rows:
                self.quota._entry(account, "configuration", actor_id=row.actor_id, reason=reason, details={
                    "action": "allocation_removed", "actor_id": row.actor_id, "previous": row.amount,
                    "currency": account.currency, "cause": cause})
                await self.db.delete(row)
            await self.db.flush()

    async def check_total_change(self, account: SupplierAccount, previous: Decimal, total: Decimal,
                                 reason: Optional[str]) -> None:
        """A new month total: only a person sets it, raising it needs a reason, and it never drops below the shares."""
        require_person_admin(self._authority)
        if total > previous and not reason:
            raise SupplierQuotaError("supplier_reason_required", "Raising a supplier cost total needs a reason.", 422)
        with internal_authority(self.db):
            allocated = await self._allocated_except(account.id, None)
        if allocated > total:
            raise SupplierQuotaError(
                COST_ALLOCATION_EXCEEDS_TOTAL, "The allocations would sum above the account's total.",
                **_json({"total": total, "allocated": allocated, "requested": total, "currency": account.currency}))


def _public_notice(notice: SupplierLimitNotice, amounts: bool) -> dict[str, Any]:
    """PM agents see amounts but not whom else a notice went to; planning readers see neither."""
    details = dict(notice.details or {})
    if not amounts:
        return {key: details[key] for key in ("limit", "window_key", "resets_at") if key in details}
    details.pop("recipients", None)
    return details


def _allocation_view(allocation: SupplierCostAllocation, name: str, agent: Optional[CostPosition], total: Decimal,
                     amounts: bool) -> dict[str, Any]:
    spent = agent.agent_spent if agent is not None else ZERO
    reserved = agent.agent_reserved if agent is not None else ZERO
    amount = allocation.amount

    def share(value: Decimal, of: Decimal) -> Decimal:
        return _amount(value * HUNDRED / of) if of else ZERO

    reached = agent is not None and (agent.allocation_reached or (agent.agent_remaining or ZERO) < agent.min_reservation)
    return {
        "actor_id": allocation.actor_id, "actor_name": name, "revision": allocation.revision,
        "amount": amount if amounts else None, "spent": spent if amounts else None,
        "reserved": reserved if amounts else None,
        "remaining": _amount(amount - spent - reserved) if amounts else None,
        "share_of_total_percent": share(amount, total), "spent_percent": share(spent, amount),
        "limit_reached": reached, "updated_at": allocation.updated_at,
    }


async def allocation_remaining(db, account_id: int, actor_id: int, *, now: Optional[datetime] = None) -> Optional[Decimal]:
    """What an API agent may still spend this month: allocation − spent − reserved; None without an allocation.

    For capacity reads: an agent's available units are the lesser of this and
    what its account has left.
    """
    with internal_authority(db):
        account = await db.get(SupplierAccount, account_id)
        if account is None or account.kind != "api":
            return None
        position = await SupplierLimitService(db).position(account, actor_id, now=now)
    return position.agent_remaining if position is not None else None
