"""Planning agent work by supplier quota instead of days of availability.

An explicit task choice addresses a single actor and binding. A profile default
is usable for legacy work only when it identifies one eligible actor. Rows with
local or unresolved work keep their shared calendar limit, even when some
tasks on the same row also draw on a supplier account.

For each supplier model used by the iteration's quota rows:

* ``projected_units`` is the quota the account can still give over the rest of
  the iteration: the current window instance's remainder plus the limit of each
  later instance that starts before the iteration ends, the last one pro-rated
  by the share of its length inside the iteration; the smallest over the
  windows that apply to the model. API agents are also capped by their cost
  allocations.
* The iteration's target for the model (``iteration_model_targets``) is the
  model's share of that quota; without one the share is 100%.
* The model's target utilization (its supplier model setting, else the
  account default of 80%) is how much of the share the scheduler fills:
  ``available_hours = projected_units × share × utilization ÷ weight``,
  pooled across the iteration's quota rows of the model.

Planned work is the effort of the open work assigned to those rows. Planning
more than is available is ``supplier_quota_overcommitted``. Open iterations
sharing an account spread their planned consumption evenly over their remaining
working dates; a window instance whose total exceeds what it has is
``supplier_quota_shared_overcommit`` for every iteration involved. When the work
dated inside the current window instance needs more than the window has left,
``supplier_quota_drift`` names the tasks at risk; a schedule run judges it on the
dates it proposes (``QuotaPlan.issues_on``). A model whose quota cannot be
read is ``supplier_quota_unknown``. Drift and unknown quota are advisory: they
never refuse a schedule.

Each finding carries a ``message_key`` and its ``params`` for clients that word
it themselves, and a ``message`` in the reader's (workspace) language. Its
``percent_base`` names what 100% of its quota amounts stands for: one weekly
window of a subscription account (API amounts are money).

Days remain the layout of quota rows: the scheduler places their work at the
row's pace (calendar hours × (1 − operational utilization) × coefficient), with
the availability percentage ignored. The day-based shared-profile checks do not
apply to quota rows.

Reads write nothing. Account time is UTC: a working date belongs to the window
instance that contains its 12:00 UTC. An instance starts at its reset, so a reset
at exactly 12:00 UTC puts that date in the new instance.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from functools import partial
from typing import Any, Callable, Iterable, Mapping, Optional

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.authority import AuthorityError, internal_authority, require_project
from app.commands import PlanningConflict, atomic_command, lock_iterations
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry
from app.models.iteration import Iteration
from app.models.supplier_quota import (
    IterationModelTarget,
    SupplierAccount,
    SupplierCostAllocation,
    SupplierQuotaWindow,
)
from app.models.task import Task
from app.models.team_member import TeamMember, TeamMemberProfile
from app.services.calendar_rules import AnnualCalendars
from app.services.language_service import (
    QUOTA_PERCENT_BASE_WEEKLY_WINDOW,
    resolve_runtime_ui_language,
    supplier_quota_issue_params,
    supplier_quota_issue_text,
)
from app.services.supplier_capacity_service import planning_weights
from app.services.supplier_quota_service import (
    API_WINDOW,
    FULL,
    PERCENT,
    WEEK,
    ZERO,
    _amount,
    _json,
    month_bounds,
    quota_observation,
    read_access,
)
from app.utils.time import as_utc, utc_now

OVERCOMMITTED = "supplier_quota_overcommitted"
SHARED_OVERCOMMIT = "supplier_quota_shared_overcommit"
DRIFT = "supplier_quota_drift"
UNKNOWN = "supplier_quota_unknown"
QUOTA_ISSUE_CODES = (OVERCOMMITTED, SHARED_OVERCOMMIT, DRIFT, UNKNOWN)
# Reported for the PM to act on; never a reason to refuse a schedule. Saved commitments that already
# exceeded productive capacity before a publish that adds nothing to them are reported the same way.
ADVISORY_ISSUE_CODES = frozenset({DRIFT, UNKNOWN, "committed_capacity_preexisting"})
# Work that is done, or holds no schedule, plans no quota.
CLOSED_STATUSES = ("resolved", "closed", "postponed")
HUNDRED = Decimal(100)
EPSILON = Decimal("0.000001")
NOON = time(12, tzinfo=UTC)
MAX_INSTANCES = 64


def percent_base(quota_unit: Optional[str]) -> Optional[str]:
    """What 100% stands for in an issue's quota amounts: one weekly window of a subscription; API quota is money."""
    return QUOTA_PERCENT_BASE_WEEKLY_WINDOW if quota_unit == "percent" else None


def blocking(issues: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """The capacity issues that refuse a schedule commitment (advisory quota findings left out)."""
    return [issue for issue in issues if issue.get("code") not in ADVISORY_ISSUE_CODES]


def _number(value: Optional[Decimal]) -> Optional[float]:
    return None if value is None else round(float(value), 4)


def _hours(value: Decimal) -> Decimal:
    return _amount(value)


@dataclass(frozen=True)
class QuotaBasis:
    """The account and model of an exact actor, or an unambiguous default."""

    profile_id: int
    actor_id: int
    account_id: int
    catalog_entry_id: int
    catalog_key: str
    weight: Decimal | None
    configured_model_alias: str | None = None
    effort: str | None = None


@dataclass
class QuotaPlan:
    """The quota view of one iteration: which rows plan by quota, per-model utilization and the issues."""

    # Internal rate input for a stable forecast digest across differently masked reads.
    review_weights: dict[tuple[int, int], Decimal] = field(default_factory=dict, repr=False)
    bases: dict[int, QuotaBasis] = field(default_factory=dict)
    member_ids: set[int] = field(default_factory=set)
    utilization: list[dict[str, Any]] = field(default_factory=list)
    issues: list[dict[str, Any]] = field(default_factory=list)
    # The drift from the work and quota this plan read, on other start dates than the saved ones.
    drift_on: Optional[Callable[[Mapping[int, Optional[date]]], list[dict[str, Any]]]] = field(default=None, repr=False)

    def issues_on(self, issues: list[dict[str, Any]],
                  starts: Mapping[int, Optional[date]]) -> list[dict[str, Any]]:
        """``issues`` with the drift of the dates a schedule run proposes: each task's start, None when it has none.

        No other quota finding depends on dates. Reads and writes nothing.
        """
        if self.drift_on is None:
            return issues
        return [*(issue for issue in issues if issue["code"] != DRIFT), *self.drift_on(starts)]

    @property
    def profile_ids(self) -> set[int]:
        return set(self.bases)


async def resolve_quota_profiles(db, profile_ids: Iterable[int], *, team=None) -> dict[int, QuotaBasis]:
    """The quota basis of each ``agent`` profile that has one; other profiles are left out."""
    from app.services.agent_dispatchability import ANY_TEAM, profile_dispatchability

    wanted = sorted({int(value) for value in profile_ids if value is not None})
    if not wanted:
        return {}
    with internal_authority(db):
        agents = list((await db.scalars(select(TeamMemberProfile.id).where(
            TeamMemberProfile.id.in_(wanted), TeamMemberProfile.profile_kind == "agent"))).all())
    if not agents:
        return {}
    judged = await profile_dispatchability(db, agents, team=team or ANY_TEAM)
    actor_ids = sorted({actor_id for item in judged.values() for actor_id in item.actor_ids})
    if not actor_ids:
        return {}
    with internal_authority(db):
        actors = {actor.id: actor for actor in (await db.scalars(
            select(AgentActor).where(AgentActor.id.in_(actor_ids)))).all()}
        account_ids = {actor.supplier_account_id for actor in actors.values() if actor.supplier_account_id}
        active = set((await db.scalars(select(SupplierAccount.id).where(
            SupplierAccount.id.in_(account_ids), SupplierAccount.state == "active"))).all()) if account_ids else set()
        defaults: dict[int, AgentModelCatalogEntry] = {}
        rows = (await db.execute(
            select(AgentModelBinding.actor_id, AgentModelCatalogEntry)
            .join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == AgentModelBinding.model_catalog_id)
            .where(AgentModelBinding.actor_id.in_(actor_ids), AgentModelBinding.enabled.is_(True))
            .order_by(AgentModelBinding.actor_id, AgentModelBinding.is_default.desc(), AgentModelBinding.id))).all()
        for actor_id, entry in rows:
            defaults.setdefault(actor_id, entry)
        weights = await planning_weights(db, active)
    bases = {}
    for profile_id in agents:
        if len(judged[profile_id].actor_ids) != 1:
            continue
        for actor_id in judged[profile_id].actor_ids:
            actor, entry = actors.get(actor_id), defaults.get(actor_id)
            if actor is None or entry is None or actor.supplier_account_id not in active:
                continue
            if not entry.enabled or entry.local_first or actor.supplier_account_opt_out:
                continue
            key = actor.supplier_account_id, entry.id
            if key not in weights:
                continue
            weight = weights[key]
            bases[profile_id] = QuotaBasis(profile_id, actor.id, actor.supplier_account_id, entry.id, entry.key,
                                           weight, entry.configured_model_alias, entry.effort)
            break
    return bases


@dataclass(frozen=True)
class QuotaRows:
    """The rows that plan by supplier quota, and each row's open tasks with the model each resolves to."""

    member_ids: set[int]
    # Per row: its open tasks and their bases; a row without open tasks has its profile's default alone.
    choices: dict[int, list[tuple[Any, Optional[QuotaBasis]]]]
    bases: dict[int, QuotaBasis]
    work: list[Any]
    task_bases: dict[int, QuotaBasis]


@dataclass
class _Instance:
    starts_at: datetime
    resets_at: datetime
    capacity: Decimal
    current: bool


@dataclass
class _Window:
    key: str
    instances: list[_Instance]
    # Units over the iteration's rest: the current remainder and the later instances' limits, pro-rated.
    projected: Decimal


class QuotaPlanner:
    def __init__(self, db, *, now: Optional[datetime] = None, team=None):
        from app.services.supplier_capacity_service import SupplierCapacityService

        self.db = db
        self.now = as_utc(now or utc_now())
        self.team = team
        self.capacity = SupplierCapacityService(db)
        # The reader's language: findings are worded in it (the workspace language).
        self.language = "en"
        # Set for a reader without access to supplier quota: it learns no reading times.
        self.restricted: Optional[dict[str, Any]] = None

    # ------------------------------------------------------------------ windows
    def _instances(self, account: SupplierAccount, window: SupplierQuotaWindow, start: datetime,
                   end: datetime) -> Optional[_Window]:
        """The window's instances from now to ``end`` and the units they give inside [start, end)."""
        state = self.capacity._states.get(window.id)
        view = self.capacity.quota._state_view(account, window, state, self.now, True)
        if view is None:
            return None
        starts_at, resets_at = as_utc(view["starts_at"]), as_utc(view["resets_at"])
        remaining = max(view["remaining"], ZERO)
        instances = [_Instance(starts_at, resets_at, remaining, True)]
        projected = ZERO
        # The current instance gives what is left of it, pro-rated when the span ends (or starts) inside it.
        left = max(self.now, starts_at)
        if resets_at > left:
            overlap = (min(end, resets_at) - max(start, left)).total_seconds()
            if overlap > 0:
                projected += remaining * Decimal(str(overlap)) / Decimal(str((resets_at - left).total_seconds()))
        limit = window.quota_limit
        while resets_at < end and len(instances) < MAX_INSTANCES:
            if account.kind == "api":
                starts_at, resets_at = month_bounds(resets_at, account.billing_cycle_day)
            else:
                starts_at, resets_at = resets_at, resets_at + WEEK
            instances.append(_Instance(starts_at, resets_at, limit, False))
            overlap = (min(end, resets_at) - max(start, starts_at)).total_seconds()
            if overlap > 0:
                projected += limit * Decimal(str(overlap)) / Decimal(str((resets_at - starts_at).total_seconds()))
        return _Window(window.key, instances, _amount(projected))

    def _windows(self, account: SupplierAccount, catalog_key: str, start: datetime,
                 end: datetime) -> tuple[list[_Window], Optional[str]]:
        from app.services.supplier_capacity_service import _applies

        windows = [window for window in self.capacity._windows.get(account.id, [])
                   if (window.key == API_WINDOW if account.kind == "api" else _applies(window, catalog_key))]
        if not windows:
            return [], "window_not_applicable"
        result = []
        for window in windows:
            projected = self._instances(account, window, start, end)
            if projected is None:
                return [], "quota_not_measured"
            result.append(projected)
        return result, None

    async def _allocation_units(self, account: SupplierAccount, actor_ids: set[int], start: datetime,
                                end: datetime) -> Decimal:
        """What the API agents' allocations give over the span: what is left now, then each month's amount."""
        with internal_authority(self.db):
            amounts = {row.actor_id: row.amount for row in (await self.db.scalars(select(SupplierCostAllocation).where(
                SupplierCostAllocation.account_id == account.id,
                SupplierCostAllocation.actor_id.in_(actor_ids)))).all()}
        month_start, month_end = month_bounds(self.now, account.billing_cycle_day)
        total = ZERO
        for actor_id in actor_ids:
            if actor_id not in amounts:
                continue
            remaining = max(self.capacity._allocations.get((account.id, actor_id)) or ZERO, ZERO)
            left = self.now
            overlap = (min(end, month_end) - max(start, left)).total_seconds()
            if overlap > 0:
                total += remaining * Decimal(str(overlap)) / Decimal(str((month_end - left).total_seconds()))
            starts_at, resets_at = month_start, month_end
            while resets_at < end:
                starts_at, resets_at = month_bounds(resets_at, account.billing_cycle_day)
                overlap = (min(end, resets_at) - max(start, starts_at)).total_seconds()
                if overlap > 0:
                    total += amounts[actor_id] * Decimal(str(overlap)) / Decimal(
                        str((resets_at - starts_at).total_seconds()))
        return _amount(total)

    # ------------------------------------------------------------------ work
    async def _open_work(self, member_ids: Iterable[int], iteration_ids: Iterable[int]) -> list[Any]:
        from app.services.work_metrics import included_work_ids

        ids = sorted(set(member_ids))
        if not ids:
            return []
        with internal_authority(self.db):
            included = await included_work_ids(self.db, set(iteration_ids))
            from types import SimpleNamespace
            from app.services.retained_work import planning_hours

            rows = list((await self.db.execute(
                select(Task.id, Task.title, Task.assignee_id, Task.iteration_id, Task.effort_hours, Task.start_date,
                       Task.status, Task.claimed_by, Task.claim_id, Task.canceled_at, Task.version,
                       Task.planned_actor_id, Task.planned_binding_id, Task.planned_binding_revision,
                       Task.project_id, Task.planned_team_revision)
                .where(Task.assignee_id.in_(ids), Task.id.in_(included), Task.status.notin_(CLOSED_STATUSES))
                .order_by(Task.id))).all())
            # Replace only the forecast input, never a task or baseline estimate.
            remaining = await planning_hours(self.db, rows)
            # Until reviewed, charge the original effort and report the uncertainty.
            return [SimpleNamespace(**{**row._mapping, "effort_hours": remaining[row.id] or row.effort_hours},
                                    unreviewed=remaining[row.id] is None)
                    if row.id in remaining else row for row in rows]

    async def _work_bases(self, work, members, defaults) -> dict[int, QuotaBasis]:
        """Resolve selected pairs in batches. A stale selection never falls back to its sibling."""
        from app.services.agent_dispatchability import profile_dispatchability
        from app.services.operating_teams import resolve_project_team
        from app.services.quota_coverage import coverage_by_actor

        profiles = {member.id: member.profile_id for member in members}
        result = {row.id: defaults[profiles[row.assignee_id]] for row in work
                  if row.planned_actor_id is None and row.planned_binding_id is None
                  and profiles[row.assignee_id] in defaults}
        selected = [row for row in work if row.planned_actor_id and row.planned_binding_id]
        if not selected:
            return result
        candidates = await profile_dispatchability(
            self.db, {profiles[row.assignee_id] for row in selected if profiles[row.assignee_id]}, team=self.team)
        actors = await coverage_by_actor(self.db, {row.planned_actor_id for row in selected})
        accounts = {item.account.id for item in actors.values() if item.account}
        with internal_authority(self.db):
            weights = await planning_weights(self.db, accounts)
            teams = {key: await resolve_project_team(self.db, key)
                     for key in {row.project_id for row in selected if row.project_id}}
        for row in selected:
            profile = profiles[row.assignee_id]
            actor = actors.get(row.planned_actor_id)
            if not actor or profile not in candidates or actor.actor.id not in candidates[profile].actor_ids:
                continue
            team = teams.get(row.project_id)
            if team and team.required and (actor.actor.id not in team.agent_ids
                                           or team.revision != row.planned_team_revision):
                continue
            source = actor.resolve(row.planned_binding_id)
            if source.account_id is None:
                continue
            binding, entry = actor.by_id[row.planned_binding_id]
            if binding.revision != row.planned_binding_revision:
                continue
            weight = weights.get((source.account_id, entry.id))
            result[row.id] = QuotaBasis(profile, actor.actor.id, source.account_id, entry.id, entry.key, weight,
                                        entry.configured_model_alias, entry.effort)
        return result

    @staticmethod
    def _span(iteration: Iteration, today: date) -> tuple[date, datetime, datetime]:
        first = today if iteration.start_date <= today <= iteration.end_date else iteration.start_date
        start = datetime.combine(first, time(0), tzinfo=UTC)
        end = datetime.combine(iteration.capacity_end_date + timedelta(days=1), time(0), tzinfo=UTC)
        return first, start, end

    @staticmethod
    def _working_dates(iteration: Iteration, first: date) -> list[date]:
        coverage = AnnualCalendars.for_iteration(iteration)
        days, day = [], first
        while day <= iteration.capacity_end_date:
            if (coverage.hours(day) or 0) > 0:
                days.append(day)
            day += timedelta(days=1)
        return days

    async def _pace_hours(self, members: list[TeamMember], first: date, last: date) -> Decimal:
        """What the rows can lay out at their pace from ``first`` to ``last``, as the scheduler lays them out.

        The row's availability percentage is ignored; a dated adjustment still sets the percentage of its
        dates, and absences give no hours.
        """
        from app.services.capacity_adjustments import load_dated_availability
        from app.services.capacity_service import CapacityService

        total = 0.0
        service = CapacityService(self.db)
        dated = await load_dated_availability(self.db, [member.id for member in members])
        for member in members:
            coverage = await service.coverage_for(member)
            factor = (1 - member.operational_utilization / 100) * member.professionalism_coefficient
            adjusted = dict(dated.adjusted_days(member))
            absent = await service.absence_ranges(member)
            day = first
            while day <= last:
                if not any(start <= day <= end for start, end in absent):
                    total += (coverage.hours(day) or 0) * adjusted.get(day, 100) / 100 * factor
                day += timedelta(days=1)
        return _hours(Decimal(str(max(total, 0.0))))

    # ------------------------------------------------------------------ plan
    async def quota_rows(self, iteration: Iteration, members: list[TeamMember]) -> Optional[QuotaRows]:
        """Which of ``members`` plan by supplier quota, with what was read to say so.

        A row does when each open task on it resolves to a model with a rate, and a row without open
        tasks when its profile's default does. No row of a closed iteration does (None).
        """
        from app.services.agent_dispatchability import requesting_dispatch_team

        if self.team is None:
            self.team = await requesting_dispatch_team(self.db)
        if iteration.closed_on is not None:
            return None
        bases = await resolve_quota_profiles(self.db, (member.profile_id for member in members), team=self.team)
        work = await self._open_work([member.id for member in members], [iteration.id])
        task_bases = await self._work_bases(work, members, bases)
        by_member = defaultdict(list)
        for row in work:
            by_member[row.assignee_id].append(row)
        choices = {member.id: [(row, task_bases.get(row.id)) for row in by_member[member.id]]
                   or [(None, bases.get(member.profile_id))] for member in members}
        member_ids = {member_id for member_id, found in choices.items()
                      if all(basis and basis.weight for _, basis in found)}
        return QuotaRows(member_ids, choices, bases, work, task_bases)

    async def plan(self, iteration: Iteration, members: list[TeamMember]) -> QuotaPlan:
        from app.services.work_metrics import working_today

        plan = QuotaPlan()
        quota = await self.quota_rows(iteration, members)
        if quota is None:
            return plan
        self.language = await resolve_runtime_ui_language(self.db)
        bases, work, task_bases = quota.bases, quota.work, quota.task_bases
        models = defaultdict(dict)
        model_work = defaultdict(list)
        model_actors = defaultdict(set)
        model_bases = {}
        for member in members:
            # Count a member once per model. Never duplicate its tasks across models.
            choices = quota.choices[member.id]
            for row, basis in choices:
                if not basis:
                    continue
                pair = basis.account_id, basis.catalog_entry_id
                models[pair][member.id] = member
                model_actors[pair].add(basis.actor_id)
                model_bases[pair] = basis
                if row is not None:
                    model_work[pair].append(row)
            if member.id in quota.member_ids:
                plan.bases[member.profile_id] = choices[0][1]
                plan.member_ids.add(member.id)
        if not models:
            return plan
        authority = self.db.info.get("authority")
        try:
            access = read_access(authority)
        except AuthorityError:
            access, self.restricted = PERCENT, quota_observation("restricted")
        today = working_today(iteration.working_timezone)
        first, start, end = self._span(iteration, today)

        with internal_authority(self.db):
            await self.capacity._load({account_id for account_id, _ in models})
            targets = {(row.account_id, row.catalog_entry_id): row for row in (await self.db.scalars(
                select(IterationModelTarget).where(IterationModelTarget.iteration_id == iteration.id))).all()}

        account_windows: dict[int, dict[str, _Window]] = defaultdict(dict)
        for pair in sorted(models, key=lambda key: (key[0], model_bases[key].catalog_key)):
            account_id, entry_id = pair
            rows = list(models[pair].values())
            account = self.capacity._accounts[account_id]
            basis = model_bases[pair]
            setting = self.capacity._settings.get((account_id, entry_id))
            utilization = (setting.default_target_utilization_percent
                           if setting is not None and setting.default_target_utilization_percent is not None
                           else account.default_target_utilization_percent)
            target = targets.get((account_id, entry_id))
            if target is not None and target.target_utilization_percent is None:
                target = None  # A cleared target: the default share applies.
            share = target.target_utilization_percent if target is not None else HUNDRED
            tasks = model_work[pair]
            planned_hours = _hours(sum((Decimal(str(row.effort_hours)) for row in tasks
                                        if row.effort_hours is not None), ZERO))
            weight = basis.weight
            item: dict[str, Any] = {
                "account_id": account.id, "account_key": account.key, "account_name": account.name,
                "account_kind": account.kind, "quota_unit": account.quota_unit,
                "currency": account.currency, "catalog_entry_id": entry_id, "catalog_key": basis.catalog_key,
                "configured_model_alias": basis.configured_model_alias, "effort": basis.effort,
                "team_member_ids": sorted(member.id for member in rows),
                "status": "available", "reason": None,
                "target_percent": _amount(share), "target_source": "iteration" if target is not None else "default",
                "target_revision": target.revision if target is not None else None,
                "utilization_percent": _amount(utilization),
                "weight_per_hour": weight, "binding_window": None,
                "projected_units": None, "allotment_units": None, "capacity_hours": None,
                "available_units": None, "available_hours": None,
                "planned_hours": planned_hours, "planned_units": _amount(planned_hours * weight) if weight else None,
                "planned_percent": None,
                "unknown_effort_task_count": sum(row.effort_hours is None or getattr(row, "unreviewed", False)
                                                 for row in tasks),
                "pace_hours": await self._pace_hours(rows, first, iteration.capacity_end_date),
                "limited_by": None,
                "observation": self.restricted or self.capacity.observe_account(account, basis.catalog_key, self.now),
            }
            windows, reason = self._windows(account, basis.catalog_key, start, end)
            if not weight:
                reason = "weight_learning"
            if reason is not None:
                item.update(status="unknown", reason=reason)
                plan.issues.append(self._issue(UNKNOWN, item, access, reason=reason))
                plan.utilization.append(self._mask(item, access))
                continue
            plan.review_weights[pair] = weight
            binding = min(windows, key=lambda window: window.projected)
            for window in windows:
                account_windows[account_id][window.key] = window
            projected = binding.projected
            if account.kind == "api":
                actors = model_actors[pair]
                projected = min(projected, await self._allocation_units(account, actors, start, end))
            allotment = _amount(projected * share / HUNDRED)
            available = _amount(allotment * utilization / HUNDRED)
            item.update(
                binding_window=binding.key, projected_units=_amount(projected), allotment_units=allotment,
                capacity_hours=_hours(allotment / weight), available_units=available,
                available_hours=_hours(available / weight),
                planned_percent=_amount(item["planned_units"] * HUNDRED / allotment) if allotment > 0 else None,
                limited_by="quota" if available / weight <= item["pace_hours"] else "pace",
            )
            if planned_hours > item["available_hours"] + EPSILON:
                plan.issues.append(self._issue(OVERCOMMITTED, item, access))
            plan.utilization.append(self._mask(item, access))

        if account_windows:
            plan.issues.extend(await self._shared(iteration, bases, task_bases, account_windows, work, access, today))
            plan.drift_on = partial(self._drift, task_bases, account_windows, work, access)
            plan.issues.extend(plan.drift_on({row.id: row.start_date for row in work}))
        return plan

    # ------------------------------------------------------------------ cross-iteration sharing
    async def _shared(self, iteration: Iteration, bases: dict[int, QuotaBasis], task_bases: dict[int, QuotaBasis],
                      account_windows: dict[int, dict[str, _Window]], own_work: list[Any], access: str,
                      today: date) -> list[dict[str, Any]]:
        """Each window instance's planned consumption over every open iteration sharing the account."""
        from app.services.supplier_capacity_service import _applies

        account_ids = sorted(account_windows)
        with internal_authority(self.db):
            profile_ids = set((await self.db.scalars(select(AgentActor.profile_id).where(
                AgentActor.supplier_account_id.in_(account_ids), AgentActor.profile_id.is_not(None)))).all())
            last = max(instance.resets_at for windows in account_windows.values()
                       for window in windows.values() for instance in window.instances)
            others = list((await self.db.scalars(
                select(TeamMember).join(Iteration, Iteration.id == TeamMember.iteration_id)
                .where(TeamMember.profile_id.in_(profile_ids), Iteration.id != iteration.id,
                       Iteration.closed_on.is_(None), Iteration.end_date >= today,
                       Iteration.start_date <= last.date())
                .options(selectinload(TeamMember.iteration).selectinload(Iteration.calendar),
                         selectinload(TeamMember.iteration).selectinload(Iteration.additional_calendars))
            )).all()) if profile_ids else []
        other_bases = await resolve_quota_profiles(
            self.db, {member.profile_id for member in others} - set(bases), team=self.team)
        all_bases = {**bases, **other_bases}
        other_work = await self._open_work([member.id for member in others], {m.iteration_id for m in others})
        member_iteration = {member.id: member.iteration_id for member in others}
        all_tasks = {**task_bases, **await self._work_bases(other_work, others, all_bases)}
        iterations = {iteration.id: iteration, **{m.iteration_id: m.iteration for m in others}}

        # Planned units per (iteration, account, catalog key), from the open work assigned to quota rows.
        planned: dict[tuple[int, int, str], Decimal] = defaultdict(lambda: ZERO)
        for row in [*own_work, *other_work]:
            basis = all_tasks.get(row.id)
            if basis is None or not basis.weight or row.effort_hours is None:
                continue
            if row.assignee_id in member_iteration and row.iteration_id != member_iteration[row.assignee_id]:
                continue
            planned[(row.iteration_id, basis.account_id, basis.catalog_key)] += (
                Decimal(str(row.effort_hours)) * basis.weight)

        dates = {}
        for iteration_id, item in iterations.items():
            first = today if item.start_date <= today else item.start_date
            dates[iteration_id] = self._working_dates(item, first) or [max(first, today)]

        authority = self.db.info.get("authority")
        issues = []
        for account_id in account_ids:
            account = self.capacity._accounts[account_id]
            for window in account_windows[account_id].values():
                window_row = next(item for item in self.capacity._windows[account_id] if item.key == window.key)
                # Each instance's consumption, per iteration.
                load: dict[int, dict[int, Decimal]] = defaultdict(lambda: defaultdict(lambda: ZERO))
                for (iteration_id, planned_account, catalog_key), units in planned.items():
                    if planned_account != account_id or units <= 0:
                        continue
                    if account.kind != "api" and not _applies(window_row, catalog_key):
                        continue
                    spread = dates[iteration_id]
                    share = units / len(spread)
                    for day in spread:
                        moment = datetime.combine(day, NOON)
                        index = next((position for position, instance in enumerate(window.instances)
                                      if moment < instance.resets_at), None)
                        if index is None:
                            continue
                        load[index][iteration_id] += share
                for index, by_iteration in sorted(load.items()):
                    instance = window.instances[index]
                    total = sum(by_iteration.values(), ZERO)
                    if total <= instance.capacity + EPSILON or iteration.id not in by_iteration:
                        continue
                    issues.append(self._shared_issue(
                        iteration, account, window_row, instance, by_iteration, iterations, total, access, authority))
        return issues

    # ------------------------------------------------------------------ issues
    @staticmethod
    def _money(item: dict[str, Any], access: str) -> bool:
        """Planning readers see percentages and hours, never money."""
        return not (access == PERCENT and item.get("account_kind") == "api")

    def _mask(self, item: dict[str, Any], access: str) -> dict[str, Any]:
        if access != PERCENT:
            return item
        item = {**item, "weight_per_hour": None}
        if item["account_kind"] == "api":
            item.update(projected_units=None, allotment_units=None, available_units=None, planned_units=None)
        return item

    def _worded(self, issue: dict[str, Any]) -> dict[str, Any]:
        """Add the message key, its values and the text in the reader's language to a finding."""
        key, params = supplier_quota_issue_params(issue)
        issue.update(message_key=key, params=params)
        issue["message"] = supplier_quota_issue_text(issue, self.language)
        return issue

    def _issue(self, code: str, item: dict[str, Any], access: str, **extra: Any) -> dict[str, Any]:
        money = self._money(item, access)
        issue = {
            "profile_id": None, "code": code, "account_id": item["account_id"], "account_key": item["account_key"],
            "account_name": item["account_name"], "catalog_key": item["catalog_key"],
            "quota_unit": item["quota_unit"], "percent_base": percent_base(item["quota_unit"]),
            "currency": item["currency"], "team_member_ids": item["team_member_ids"],
            "planned_hours": _number(item["planned_hours"]), "available_hours": _number(item["available_hours"]),
            "planned_units": _number(item["planned_units"]) if money else None,
            "available_units": _number(item["available_units"]) if money else None,
            "target_percent": _number(item["target_percent"]),
            "utilization_percent": _number(item["utilization_percent"]),
            "observation": _json(item["observation"]),
            **extra,
        }
        return self._worded(issue)

    def _observed(self, account: SupplierAccount, window: SupplierQuotaWindow) -> dict[str, Any]:
        return _json(self.restricted or self.capacity.observe_window(account, window, self.now))

    def _shared_issue(self, iteration, account, window, instance, by_iteration, iterations, total, access,
                      authority) -> dict[str, Any]:
        money = access != PERCENT or account.kind != "api"
        named, hidden = [], 0
        for iteration_id, units in sorted(by_iteration.items(), key=lambda item: (
                iterations[item[0]].start_date, item[0])):
            other = iterations[iteration_id]
            if other.id != iteration.id and authority is not None and not (
                    authority.operator or authority.local or authority.allows(other.project_id, "read")):
                hidden += 1
                continue
            named.append({"iteration_id": other.id, "name": other.name, "start_date": other.start_date.isoformat(),
                          "end_date": other.end_date.isoformat(), "is_current": other.id == iteration.id,
                          "planned_units": _number(units) if money else None})
        # The iteration alone over the account (its models together): an over-commitment of its own.
        code = SHARED_OVERCOMMIT if len(by_iteration) > 1 else OVERCOMMITTED
        issue = {
            "profile_id": None, "code": code, "account_id": account.id, "account_key": account.key,
            "account_name": account.name, "catalog_key": None, "quota_unit": account.quota_unit,
            "percent_base": percent_base(account.quota_unit), "currency": account.currency,
            "window_key": window.key, "observation": self._observed(account, window),
            "instance_starts_at": instance.starts_at.isoformat(),
            "instance_resets_at": instance.resets_at.isoformat(), "current_instance": instance.current,
            "planned_units": _number(total) if money else None,
            "available_units": _number(instance.capacity) if money else None,
            "planned_percent": _number(total * HUNDRED / instance.capacity) if instance.capacity > 0 else None,
            "iterations": named,
        }
        if hidden:
            issue["hidden_iteration_count"] = hidden
        return self._worded(issue)

    # ------------------------------------------------------------------ drift
    def _drift(self, task_bases: dict[int, QuotaBasis],
               account_windows: dict[int, dict[str, _Window]], work: list[Any], access: str,
               starts: Mapping[int, Optional[date]]) -> list[dict[str, Any]]:
        """Work starting inside each window's current instance, in order of ``starts``, against what it has left."""
        from app.services.supplier_capacity_service import _applies

        issues = []
        for account_id, windows in sorted(account_windows.items()):
            account = self.capacity._accounts[account_id]
            money = access != PERCENT or account.kind != "api"
            for window in windows.values():
                window_row = next(item for item in self.capacity._windows[account_id] if item.key == window.key)
                current = window.instances[0]
                dated = []
                for row in work:
                    basis = task_bases.get(row.id)
                    if basis is None or not basis.weight or basis.account_id != account_id or row.effort_hours is None:
                        continue
                    start = starts.get(row.id)
                    if start is None or datetime.combine(start, NOON) >= current.resets_at:
                        continue
                    if account.kind != "api" and not _applies(window_row, basis.catalog_key):
                        continue
                    dated.append((start, row.id, row, basis))
                dated.sort(key=lambda item: (item[0], item[1]))
                cumulative, at_risk = ZERO, []
                for start, _, row, basis in dated:
                    units = Decimal(str(row.effort_hours)) * basis.weight
                    cumulative += units
                    if cumulative > current.capacity + EPSILON:
                        at_risk.append({"task_id": row.id, "title": row.title, "catalog_key": basis.catalog_key,
                                        "configured_model_alias": basis.configured_model_alias, "effort": basis.effort,
                                        "start_date": start.isoformat(),
                                        "planned_units": _number(units) if money else None})
                if not at_risk:
                    continue
                observation = self.capacity.quota._state_view(
                    account, window_row, self.capacity._states[window_row.id], self.now, True)
                issue = {
                    "profile_id": None, "code": DRIFT, "account_id": account.id, "account_key": account.key,
                    "account_name": account.name, "catalog_key": None, "quota_unit": account.quota_unit,
                    "percent_base": percent_base(account.quota_unit), "currency": account.currency,
                    "window_key": window.key, "instance_resets_at": current.resets_at.isoformat(),
                    "planned_units": _number(cumulative) if money else None,
                    "available_units": _number(current.capacity) if money else None,
                    "tasks_at_risk": at_risk,
                    "observed_at": observation["observed_at"].isoformat() if observation["observed_at"] else None,
                    "observation_revision": observation["revision"],
                    # An instance that only follows from a passed reset was never observed.
                    "observation_stale": observation["stale"] or observation["source"] == "window_reset",
                    "observation": self._observed(account, window_row),
                }
                issues.append(self._worded(issue))
        return issues


class IterationModelTargetService:
    """Read and set an iteration's target per supplier model (its share of the account's projected quota)."""

    def __init__(self, db):
        self.db = db

    async def _iteration(self, iteration_id: int, action: str) -> Iteration:
        from app.services.iteration_service import IterationService

        iteration = await IterationService(self.db).get_by_id(iteration_id, refresh=True)
        if iteration is None:
            raise LookupError("Iteration not found")
        require_project(self.db, iteration.project_id, action)
        return iteration

    async def _plan(self, iteration: Iteration) -> QuotaPlan:
        from app.services.team_service import TeamService

        members = list(await TeamService(self.db).get_by_iteration(iteration.id))
        return await QuotaPlanner(self.db).plan(iteration, members)

    async def list(self, iteration_id: int, *, catalog_key: Optional[str] = None) -> dict[str, Any]:
        iteration = await self._iteration(iteration_id, "read")
        return await self._listing(iteration, catalog_key)

    async def _listing(self, iteration: Iteration, catalog_key: Optional[str]) -> dict[str, Any]:
        plan = await self._plan(iteration)
        with internal_authority(self.db):
            rows = (await self.db.execute(
                select(IterationModelTarget, SupplierAccount.key, AgentModelCatalogEntry.key)
                .join(SupplierAccount, SupplierAccount.id == IterationModelTarget.account_id)
                .join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == IterationModelTarget.catalog_entry_id)
                .where(IterationModelTarget.iteration_id == iteration.id))).all()
        stored = {(row.account_id, row.catalog_entry_id): (row, account_key, entry_key)
                  for row, account_key, entry_key in rows}
        items = []
        for usage in plan.utilization:
            pair = (usage["account_id"], usage["catalog_entry_id"])
            row = stored.pop(pair, (None, None, None))[0]
            items.append(self._item(iteration.id, usage["account_id"], usage["account_key"],
                                    usage["catalog_entry_id"], usage["catalog_key"], row, usage))
        for (account_id, entry_id), (row, account_key, entry_key) in stored.items():
            items.append(self._item(iteration.id, account_id, account_key, entry_id, entry_key, row, None))
        if catalog_key is not None:
            key = catalog_key.strip().lower()
            items = [item for item in items if item["catalog_key"] == key]
            if not items:
                raise LookupError("No supplier model target for this catalog model in the iteration")
        items.sort(key=lambda item: (item["account_key"], item["catalog_key"]))
        return {"iteration_id": iteration.id, "iteration_revision": iteration.revision, "targets": items}

    @staticmethod
    def _item(iteration_id, account_id, account_key, entry_id, entry_key, row, usage) -> dict[str, Any]:
        return {"iteration_id": iteration_id, "account_id": account_id, "account_key": account_key,
                "catalog_entry_id": entry_id, "catalog_key": entry_key,
                "target_utilization_percent": row.target_utilization_percent if row is not None else None,
                "revision": row.revision if row is not None else None,
                "updated_at": row.updated_at if row is not None else None,
                "in_use": usage is not None, "utilization": usage}

    async def _account_for(self, iteration: Iteration, entry: AgentModelCatalogEntry,
                           account_id: Optional[int]) -> SupplierAccount:
        """The account the target applies to: one that serves the model, named or the only one."""
        plan = await self._plan(iteration)
        used = {item["account_id"] for item in plan.utilization if item["catalog_entry_id"] == entry.id}
        with internal_authority(self.db):
            # Active accounts with an enabled agent bound to the model (as model capacity resolves them).
            serving = set((await self.db.scalars(
                select(SupplierAccount.id)
                .join(AgentActor, AgentActor.supplier_account_id == SupplierAccount.id)
                .join(AgentModelBinding, AgentModelBinding.actor_id == AgentActor.id)
                .where(AgentModelBinding.model_catalog_id == entry.id, AgentModelBinding.enabled.is_(True),
                       AgentActor.enabled.is_(True), SupplierAccount.state == "active"))).all()) | used
        if account_id is not None:
            if account_id not in serving:
                raise PlanningConflict("supplier_account_not_serving_model",
                                       "This supplier account does not serve the model. Name an account "
                                       "whose agents are bound to it.")
            chosen = account_id
        elif len(used) == 1:
            chosen = next(iter(used))
        elif len(used) > 1 or len(serving) > 1:
            raise PlanningConflict("supplier_account_required",
                                   "More than one supplier account serves this model. Name the account.")
        elif serving:
            chosen = next(iter(serving))
        else:
            raise PlanningConflict("supplier_account_required",
                                   "No supplier account serves this model. Link an agent bound to it to an account.")
        with internal_authority(self.db):
            return await self.db.get(SupplierAccount, chosen)

    @atomic_command
    async def set(self, iteration_id: int, catalog_key: str, data) -> dict[str, Any]:
        """Set or clear the iteration's target for one model; the change applies on the next schedule run."""
        iteration = await self._iteration(iteration_id, "manage")
        if iteration.closed_on is not None:
            raise PlanningConflict("iteration_closed", "This iteration is closed. Plan work in an open iteration.")
        with internal_authority(self.db):
            entry = await self.db.scalar(select(AgentModelCatalogEntry).where(
                AgentModelCatalogEntry.key == catalog_key.strip().lower()))
        if entry is None:
            raise LookupError("Catalog entry not found")
        if entry.local_first:
            raise PlanningConflict("supplier_local_model", "A local model has no supplier quota.")
        account = await self._account_for(iteration, entry, data.account_id)
        await lock_iterations(self.db, [iteration.id])
        with internal_authority(self.db):
            row = await self.db.scalar(select(IterationModelTarget).where(
                IterationModelTarget.iteration_id == iteration.id, IterationModelTarget.account_id == account.id,
                IterationModelTarget.catalog_entry_id == entry.id))
            current = row.revision if row is not None else None
            if data.expected_revision is not None and data.expected_revision != current:
                raise PlanningConflict("model_target_revision_conflict",
                                       "The model's target changed. Reload it before applying this change.")
            authority = self.db.info.get("authority")
            principal = getattr(authority, "principal_id", None)
            value = data.target_utilization_percent
            # A cleared target keeps its row (target null), so revisions only ever count up and a stale
            # expected_revision can never match a recreated target.
            if row is None:
                if value is not None:
                    self.db.add(IterationModelTarget(iteration_id=iteration.id, account_id=account.id,
                                                     catalog_entry_id=entry.id, target_utilization_percent=value,
                                                     revision=1, set_by_principal_id=principal))
            elif row.target_utilization_percent != value:
                row.target_utilization_percent, row.set_by_principal_id = value, principal
                row.revision += 1
            await self.db.flush()
        iteration = await self._iteration(iteration_id, "read")
        listing = await self._listing(iteration, None)
        match = [item for item in listing["targets"]
                 if item["account_id"] == account.id and item["catalog_entry_id"] == entry.id]
        return {**listing, "targets": match or [self._item(iteration.id, account.id, account.key, entry.id,
                                                           entry.key, None, None)]}
