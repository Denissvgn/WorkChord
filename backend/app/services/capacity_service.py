"""Profile-owned availability and permission-safe date capacity projections."""

from datetime import date, timedelta
from collections import defaultdict, namedtuple
from dataclasses import dataclass
from types import SimpleNamespace

from sqlalchemy import delete, or_, select, update
from sqlalchemy.orm import selectinload

from app.authority import AuthorityError, internal_authority
from app.commands import PlanningConflict, atomic_command, lock_iterations, lock_planning
from app.models.calendar import Calendar
from app.models.capacity import PlanningState, ProfileAbsence, ProfileAvailability
from app.models.iteration import Iteration
from app.models.team_member import TeamMember, TeamMemberProfile, Vacation
from app.services.calendar_rules import AnnualCalendars, YearRules, rule_signature as calendar_signature
from app.services.calendar_service import CalendarService


AbsenceRange = namedtuple("AbsenceRange", "start_date end_date")


def _row_coverage(member, setting, calendar):
    """A profile owner's selection is authoritative; otherwise the rules of the row's iteration apply."""
    if setting and setting.calendar_id:
        return AnnualCalendars(calendar, setting.additional_calendars)
    return AnnualCalendars.for_iteration(member.iteration)


def day_hours(calendar, day):
    """Return the hours of one matching record for existing single-date callers."""
    if calendar.year != day.year:
        raise ValueError("Working date is outside the selected annual calendar")
    return YearRules(calendar).hours(day)


def _with_baseline(task, dates):
    """A projection task row carrying the baseline dates a publish would save, when it saves any."""
    if dates is None:
        return task
    return SimpleNamespace(**{**task._asdict(), "baseline_start_date": dates[0], "baseline_end_date": dates[1]})


def agreed_calendar(coverages, year):
    """Resolve actual overlapping allocation rules, retaining ambiguity and missing coverage."""
    rows = [coverage.by_year.get(year) for coverage in coverages]
    missing = any(row is None for row in rows)
    known = [row for row in rows if row is not None]
    ambiguous = len({coverage.rules[year].signature for coverage in coverages if year in coverage.rules}) > 1
    selected = known[0] if known and not missing and not ambiguous else None
    return selected, missing, ambiguous


@dataclass
class CommitmentRate:
    per_hour: float = 0.0
    per_workday: float = 0.0
    unknown_effort: int = 0
    unknown_coverage: int = 0
    count: int = 0

    def adjust(self, rate, direction):
        self.per_hour += direction * rate.per_hour
        self.per_workday += direction * rate.per_workday
        self.unknown_effort += direction * rate.unknown_effort
        self.unknown_coverage += direction * rate.unknown_coverage
        self.count += direction


class PeriodCommitments:
    """Fold baseline rates at interval boundaries without expanding each task into daily rows.

    Known effort is spread over the baseline in proportion to the owner's
    productive hours on each date. Without dated adjustments the owner's
    productivity factor is constant and cancels, so the spread follows calendar
    hours. A row with dated adjustments weights each date by its percentage on
    that date, the same per-date factor the scheduler uses to place the work.
    """

    def __init__(self, tasks, members, coverages, start, end, dated=None):
        self.coverages = coverages
        self.events = defaultdict(list)
        self.active = {}
        self.uncovered = False
        self.dated = dated
        # Owners whose per-hour rates are weighted by the percentage on each date.
        self.weighted = set()
        weighted_totals = {}
        owners = self.owners = {member.id: member for member in members}
        for task in tasks:
            first, last = task.baseline_start_date, task.baseline_end_date
            if not first or not last:
                continue
            lo, hi = max(first, start), min(last, end)
            if lo > hi:
                continue
            owner = owners[task.assignee_id]
            totals = coverages[owner.id].period_totals(first, last)
            rate = CommitmentRate()
            if totals is None:
                self.uncovered = True
                rate.unknown_coverage = 1
            elif not totals[1]:
                continue
            elif task.effort_hours is None:
                rate.unknown_effort = 1
            elif dated is not None and dated.has_adjustments(owner.id):
                key = (owner.id, first, last)
                if key not in weighted_totals:
                    weighted_totals[key] = sum(
                        rule.hours(day) * dated.percent(owner, day) / 100
                        for day, rule in coverages[owner.id].dated_rules(first, last))
                if weighted_totals[key] > 0 and owner.operational_utilization < 100 and owner.professionalism_coefficient > 0:
                    self.weighted.add(owner.id)
                    rate.per_hour = task.effort_hours / weighted_totals[key]
                else:
                    rate.per_workday = task.effort_hours / totals[1]
            elif owner.availability_percent > 0 and owner.operational_utilization < 100 and owner.professionalism_coefficient > 0:
                # The owner's constant productivity factor cancels from the proportional share.
                rate.per_hour = task.effort_hours / totals[0]
            else:
                rate.per_workday = task.effort_hours / totals[1]
            self.events[lo].append((owner.id, rate, 1))
            if hi < end:
                self.events[hi + timedelta(days=1)].append((owner.id, rate, -1))

    def for_day(self, day):
        for owner, rate, direction in self.events.get(day, ()):
            active = self.active.setdefault(owner, CommitmentRate())
            active.adjust(rate, direction)
            if active.count == 0:
                del self.active[owner]
        total, unknown = 0.0, False
        for owner, rate in self.active.items():
            hours = self.coverages[owner].hours(day) or 0
            if hours:
                weight = self.dated.percent(self.owners[owner], day) / 100 if owner in self.weighted else 1.0
                total += rate.per_hour * hours * weight + rate.per_workday
                unknown |= rate.unknown_effort > 0
            unknown |= rate.unknown_coverage > 0
        return total, unknown


class CapacityService:
    def __init__(self, db):
        self.db = db
        # The supplier quota view of the iteration last checked by ``schedule_issues``.
        self.quota_plan = None
        # Per profile and date, the saved commitment and productive hours ``schedule_issues`` last checked.
        self.commitments = {}

    def require_owner(self, profile_id, *, write=True):
        """This person or an operator manages a person's availability.

        On a trusted-local workspace the local person stands in for every person;
        an agent credential there still reads availability, but does not manage it.
        """
        authority = self.db.info.get("authority")
        from app.config import get_settings
        if authority is None and get_settings().workchord_auth_mode != "trusted_local":
            raise AuthorityError("authentication_required", "Sign in to continue.", 401)
        local = authority is not None and (authority.is_local_person or not write and authority.local)
        if authority is not None and not (authority.operator or local or
                authority.kind == "human" and authority.profile_id == profile_id):
            raise AuthorityError("profile_owner_required", "Only this person or an operator can manage their availability.")

    async def require_visible(self, profile_id):
        authority = self.db.info.get("authority")
        if authority is not None and not (authority.operator or authority.local or authority.profile_id == profile_id):
            visible = await self.db.scalar(select(TeamMember.id).where(TeamMember.profile_id == profile_id).limit(1))
            if visible is None:
                from app.models.task import Task
                visible = await self.db.scalar(select(Task.id).where(Task.owner_profile_id == profile_id).limit(1))
            if visible is None:
                raise AuthorityError("profile_unavailable", "Profile not found or inaccessible.", status=404)
        with internal_authority(self.db):
            if await self.db.get(TeamMemberProfile, profile_id) is None:
                raise PlanningConflict("profile_unavailable", "Profile not found or inaccessible.")

    async def refuse_merged(self, profile_id):
        """A merged profile's availability lives on the profile that replaced it; refuse edits here."""
        from app.services.profile_merge_service import refuse_merged_profile
        with internal_authority(self.db):
            refuse_merged_profile(await self.db.get(TeamMemberProfile, profile_id))

    async def calendar_for(self, member):
        """Use durable rules; retain a flagged local fallback until conflicts are reconciled."""
        return (await self.coverage_for(member)).primary

    async def coverage_for(self, member):
        """The annual calendar rules of one row."""
        with internal_authority(self.db):
            setting = await self.db.get(ProfileAvailability, member.profile_id) if member.profile_id else None
            calendar = await self.db.get(Calendar, setting.calendar_id) if setting and setting.calendar_id else None
        return _row_coverage(member, setting, calendar)

    async def coverage_and_absences(self, members):
        """``coverage_for`` and ``absence_ranges`` of many rows, in reads whose number does not grow with the rows."""
        profile_ids = sorted({member.profile_id for member in members if member.profile_id})
        settings, calendars = {}, {}
        with internal_authority(self.db):
            if profile_ids:
                settings = {row.profile_id: row for row in await self.db.scalars(
                    select(ProfileAvailability).where(ProfileAvailability.profile_id.in_(profile_ids)))}
            calendar_ids = sorted({row.calendar_id for row in settings.values() if row.calendar_id})
            if calendar_ids:
                calendars = {row.id: row for row in await self.db.scalars(
                    select(Calendar).where(Calendar.id.in_(calendar_ids)))}
        absences = await self._absences_by_row(members)
        result = {}
        for member in members:
            setting = settings.get(member.profile_id)
            calendar = calendars.get(setting.calendar_id) if setting else None
            result[member.id] = _row_coverage(member, setting, calendar), absences[member.id]
        return result

    async def calendar_status(self, member):
        with internal_authority(self.db):
            setting = await self.db.get(ProfileAvailability, member.profile_id) if member.profile_id else None
            if setting and setting.calendar_id:
                return "profile", False
            if not member.profile_id:
                return "legacy_allocation", True
            from sqlalchemy.orm import selectinload
            period = member.iteration
            others = (await self.db.scalars(select(Iteration).join(TeamMember, TeamMember.iteration_id == Iteration.id)
                .options(selectinload(Iteration.calendar)).where(TeamMember.profile_id == member.profile_id,
                    Iteration.start_date <= period.end_date, Iteration.end_date >= period.start_date))).unique().all()
            own = AnnualCalendars.for_iteration(period)
            for other in others:
                coverage = AnnualCalendars.for_iteration(other)
                start = max(other.start_date, period.start_date)
                end = min(other.capacity_end_date, period.capacity_end_date)
                if end < start:
                    continue
                if any(agreed_calendar((own, coverage), year)[2] for year in range(start.year, end.year + 1)):
                    return "legacy_allocation", True
            return "legacy_allocation", False

    async def absence_ranges(self, member):
        """Never return these private ranges to a transport; expose only capacity totals."""
        return (await self._absences_by_row([member]))[member.id]

    async def _absences_by_row(self, members):
        """Each row's absences, private as ``absence_ranges`` states.

        A row with a profile has the profile's recorded absences, and the time off on any row of that
        profile that no recorded absence already covers. A row without a profile has its own time off.
        """
        profile_ids = sorted({member.profile_id for member in members if member.profile_id})
        own_row_ids = [member.id for member in members if not member.profile_id]
        by_profile, by_row = defaultdict(list), defaultdict(list)
        with internal_authority(self.db):
            if profile_ids:
                for profile_id, start, end in await self.db.execute(
                        select(ProfileAbsence.profile_id, ProfileAbsence.start_date, ProfileAbsence.end_date)
                        .where(ProfileAbsence.profile_id.in_(profile_ids), ProfileAbsence.deleted.is_(False))):
                    by_profile[profile_id].append(AbsenceRange(start, end))
            for profile_id, row_id, start, end in await self.db.execute(
                    select(TeamMember.profile_id, Vacation.team_member_id, Vacation.start_date, Vacation.end_date)
                    .join(TeamMember, TeamMember.id == Vacation.team_member_id)
                    .where(or_(TeamMember.profile_id.in_(profile_ids), Vacation.team_member_id.in_(own_row_ids)),
                           Vacation.profile_absence_id.is_(None))):
                owner = by_profile[profile_id] if profile_id in profile_ids else by_row[row_id]
                owner.append(AbsenceRange(start, end))
        return {member.id: list(by_profile[member.profile_id] if member.profile_id else by_row[member.id])
                for member in members}

    async def invalidate_profile(self, profile_id, *, annual_selection=None, annual_only=False):
        """Update private derived revisions without exposing or rewriting their planning content."""
        from app.models.task import Task
        from app.services.snapshot_service import SnapshotService
        from app.services.task_service import TaskService
        with internal_authority(self.db):
            ids = list((await self.db.scalars(select(TeamMember.iteration_id).where(
                TeamMember.profile_id == profile_id, TeamMember.iteration_id.is_not(None)).distinct())).all())
            await lock_iterations(self.db, ids)
            for iteration_id in sorted(ids):
                await SnapshotService(self.db).create_snapshot(iteration_id, "before_availability_change")
            if annual_selection is not None:
                # A first explicit choice can replace different inherited rules in
                # different allocations. Check the actual prior rules of each row.
                from sqlalchemy.orm import selectinload
                from app.services.calendar_rules import task_uses_years
                from app.services.execution_planning_window import live_assignments

                members = (await self.db.scalars(select(TeamMember).where(
                    TeamMember.profile_id == profile_id, TeamMember.iteration_id.in_(ids)).options(
                    selectinload(TeamMember.iteration).selectinload(Iteration.calendar)))).all()
                replaced = {}
                for member in members:
                    years = (await self.coverage_for(member)).replaced_years(annual_selection)
                    if years:
                        replaced[member.id] = years
                if replaced:
                    tasks = (await self.db.scalars(select(Task).where(Task.assignee_id.in_(replaced),
                        Task.status != "closed").order_by(Task.id))).all()
                    affected = [task.id for task in tasks if task_uses_years(task, replaced[task.assignee_id])]
                    if await live_assignments(self.db, affected, lock=True):
                        raise PlanningConflict("annual_calendar_change_in_use",
                            "Issued work uses these existing annual rules. Coordinate with the responsible project manager.")
                if annual_only:
                    return
            tasks = (await self.db.scalars(select(Task).where(Task.iteration_id.in_(ids), Task.status != "closed")
                                          .order_by(Task.id))).all()
            if annual_selection is not None and await live_assignments(self.db, [task.id for task in tasks], lock=True):
                raise PlanningConflict("annual_calendar_change_in_use",
                    "This primary calendar change would reserve issued work. Coordinate with the responsible project manager.")
            for task in tasks:
                await TaskService(self.db).reserve_task_version(task, task.version)

    async def detail(self, profile_id):
        self.require_owner(profile_id, write=False)
        await self.require_visible(profile_id)
        with internal_authority(self.db):
            settings = await self.db.get(ProfileAvailability, profile_id)
            candidate_calendars = list((await self.db.scalars(select(Calendar).join(Iteration)
                .join(TeamMember, TeamMember.iteration_id == Iteration.id)
                .where(TeamMember.profile_id == profile_id))).unique().all())
            conflicts = sorted(calendar.id for calendar in candidate_calendars) if len({calendar_signature(c) for c in candidate_calendars}) > 1 else []
            absences = (await self.db.scalars(select(ProfileAbsence).where(ProfileAbsence.profile_id == profile_id,
                ProfileAbsence.deleted.is_(False)).order_by(ProfileAbsence.start_date, ProfileAbsence.id))).all()
            return {"profile_id": profile_id, "version": settings.version if settings else 0,
                "calendar_id": settings.calendar_id if settings else None,
                "additional_calendar_ids": [c.id for c in settings.additional_calendars] if settings else [],
                "calendar_conflicts": settings.calendar_conflicts if settings else [],
                "allocation_calendar_conflicts": conflicts,
                "calendar_selection_required": settings is None or settings.calendar_id is None,
                "absences": [{"id": item.id, "version": item.version, "start_date": item.start_date,
                              "end_date": item.end_date, "provenance": item.provenance} for item in absences]}

    @atomic_command
    async def set_calendar(self, profile_id, calendar_id, expected_version, additional_calendar_ids=None):
        self.require_owner(profile_id)
        await self.require_visible(profile_id)
        await self.refuse_merged(profile_id)
        await lock_planning(self.db)
        calendar = await self.db.scalar(select(Calendar).where(Calendar.id == calendar_id))
        if calendar is None:
            raise PlanningConflict("calendar_unavailable", "Calendar not found or inaccessible.")
        explicit = None
        if additional_calendar_ids is not None:
            try:
                explicit = await CalendarService(self.db).selected_years(calendar, additional_calendar_ids)
            except ValueError as exc:
                raise PlanningConflict("calendar_selection_invalid", str(exc)) from exc
        with internal_authority(self.db):
            setting = await self.db.get(ProfileAvailability, profile_id, populate_existing=True)
            if expected_version != (setting.version if setting else 0):
                raise PlanningConflict("availability_version_conflict", "Availability changed. Reload before saving.")
            additional = explicit if explicit is not None else (list(setting.additional_calendars) if setting else [])
            if len(AnnualCalendars(calendar, additional).by_year) != 1 + len(additional):
                raise PlanningConflict("calendar_selection_invalid", "Choose one calendar per year in the same local time zone.")
            same_primary = setting is not None and setting.calendar_id == calendar.id
            selected = AnnualCalendars(calendar, additional) if explicit is not None or not same_primary else None
            await self.invalidate_profile(profile_id, annual_selection=selected,
                                          annual_only=explicit is not None and same_primary)
            if setting is None:
                setting = ProfileAvailability(profile_id=profile_id, version=1, additional_calendars=additional)
                self.db.add(setting)
            else:
                setting.version += 1
                setting.additional_calendars = additional
            setting.calendar_id, setting.provenance, setting.calendar_conflicts = calendar_id, "explicit", []
            await self.db.flush()
        return await self.detail(profile_id)

    @atomic_command
    async def save_absence(self, profile_id, start, end, *, absence_id=None, expected_version=None, deleted=False):
        self.require_owner(profile_id)
        await self.require_visible(profile_id)
        await self.refuse_merged(profile_id)
        if end < start:
            raise PlanningConflict("invalid_absence_dates", "The end date must be on or after the start date.")
        await lock_planning(self.db)
        with internal_authority(self.db):
            absence = await self.db.get(ProfileAbsence, absence_id, populate_existing=True) if absence_id else None
            if absence_id and (absence is None or absence.profile_id != profile_id):
                raise PlanningConflict("absence_unavailable", "Absence not found or inaccessible.")
            if absence and expected_version != absence.version:
                raise PlanningConflict("absence_version_conflict", "Absence changed. Reload before saving.")
            await self.invalidate_profile(profile_id)
            if absence is None:
                absence = ProfileAbsence(profile_id=profile_id, version=1, provenance=[])
                self.db.add(absence)
            else:
                absence.version += 1
            authority = self.db.info.get("authority")
            absence.provenance = [*absence.provenance, {"version": absence.version,
                "start_date": start.isoformat(), "end_date": end.isoformat(), "deleted": deleted,
                "principal_id": authority.principal_id if authority else None}]
            absence.start_date, absence.end_date, absence.deleted = start, end, deleted
            await self.db.flush()
            if deleted:
                await self.db.execute(delete(Vacation).where(Vacation.profile_absence_id == absence.id))
            else:
                await self.db.execute(update(Vacation).where(Vacation.profile_absence_id == absence.id)
                                      .values(start_date=start, end_date=end))
        return absence

    async def projection(self, profile_id, start, end):
        if end < start or (end - start).days > 365:
            raise PlanningConflict("capacity_range_invalid", "Choose an inclusive date range of at most 366 days.")
        result = await self._projection(profile_id, start, end)
        result.update(await self.capacity_basis(profile_id))
        result["committed_overflow"] = await self._committed_overflow(profile_id, result["days"])
        return result

    async def _committed_overflow(self, profile_id, days):
        """Name the days whose saved commitments exceed productive capacity, the iterations that share
        the profile on them and the tasks whose commitment holds those days; None when no day overflows.

        Iterations and tasks of projects the caller cannot read are counted, never named.
        """
        overflow = [row["date"] for row in days if row["productive_hours"] is not None
                    and row["committed_effort_hours"] > row["productive_hours"] + .000001]
        if not overflow:
            return None
        context = await self._overallocation_context(profile_id, [day.isoformat() for day in overflow],
                                                     SimpleNamespace(id=None, working_timezone=None), offer_close=False)
        tasks, hidden = await self._commitment_holders(profile_id, overflow)
        return {"dates": [day.isoformat() for day in overflow], **context, "tasks": tasks,
                "hidden_task_count": hidden}

    async def capacity_basis(self, profile_id):
        """Whether the profile's rows plan by days or by supplier quota, and the quota they draw on.

        Quota rows lay out their days at their pace only; the day totals of this
        projection are not their capacity (``capacity_basis: supplier_quota``).
        """
        from app.models.agent import AgentActor
        from app.services.agent_dispatchability import requesting_dispatch_team
        from app.services.quota_planning import resolve_quota_profiles
        from app.services.supplier_capacity_service import SupplierCapacityService
        from app.services.supplier_quota_service import PERCENT, quota_observation, read_access

        basis = (await resolve_quota_profiles(self.db, [profile_id], team=await requesting_dispatch_team(self.db))
                 ).get(profile_id)
        if basis is None:
            return {"capacity_basis": "day", "supplier_quota": None}
        restricted = None
        try:
            access = read_access(self.db.info.get("authority"))
        except AuthorityError:
            access, restricted = PERCENT, quota_observation("restricted")
        with internal_authority(self.db):
            actor = await self.db.get(AgentActor, basis.actor_id)
        capacity = await SupplierCapacityService(self.db).agent_capacity(actor, access=access)
        return {"capacity_basis": "supplier_quota", "supplier_quota": {
            "actor_id": basis.actor_id, "account_id": basis.account_id, "account_key": capacity["account_key"],
            "catalog_key": basis.catalog_key, "status": capacity.get("status"), "reason": capacity.get("reason"),
            "available_hours": capacity.get("available_hours"),
            "observation": restricted or capacity["observation"],
        }}

    async def _projection(self, profile_id, start, end, baseline_overrides=None):
        """Project one profile's days; ``baseline_overrides`` maps task ids to the baseline dates to count instead."""
        await self.require_visible(profile_id)
        from sqlalchemy.orm import selectinload
        from app.models.task import Task
        from app.services.work_metrics import CURRENT_EFFORT_EXCLUDED_STATUSES, included_work_ids
        authority = self.db.info.get("authority")
        with internal_authority(self.db):
            revision = await self.db.scalar(select(PlanningState.revision).where(PlanningState.id == 1)) or 0
            setting = await self.db.get(ProfileAvailability, profile_id)
            members = list((await self.db.scalars(select(TeamMember).join(Iteration).where(
                TeamMember.profile_id == profile_id, Iteration.start_date <= end, Iteration.end_date >= start)
                .options(selectinload(TeamMember.iteration).selectinload(Iteration.calendar)))).all())
            canonical = await self.db.get(Calendar, setting.calendar_id) if setting and setting.calendar_id else None
            profile_coverage = AnnualCalendars(canonical, setting.additional_calendars) if canonical else None
            member_coverages = {m.id: profile_coverage or AnnualCalendars.for_iteration(m.iteration) for m in members}
            uncertain = not members and profile_coverage is None
            missing_years = set()
            observed_zones = set()
            observed_years = set()
            ranges = await self.absence_ranges(members[0]) if members else list((await self.db.execute(
                select(ProfileAbsence.start_date, ProfileAbsence.end_date).where(
                    ProfileAbsence.profile_id == profile_id, ProfileAbsence.deleted.is_(False)))).all())
            included = await included_work_ids(self.db, {member.iteration_id for member in members})
            open_member_ids = [member.id for member in members if member.iteration.closed_on is None]
            tasks = list((await self.db.execute(select(
                Task.id, Task.assignee_id, Task.baseline_start_date, Task.baseline_end_date, Task.effort_hours,
            ).where(Task.assignee_id.in_(open_member_ids), Task.id.in_(included),
                    Task.status.notin_(CURRENT_EFFORT_EXCLUDED_STATUSES)))).all())
            if baseline_overrides:
                tasks = [_with_baseline(task, baseline_overrides.get(task.id)) for task in tasks]
            from app.services.capacity_adjustments import load_dated_availability
            dated = await load_dated_availability(self.db, [m.id for m in members])
            commitments = PeriodCommitments(tasks, members, member_coverages, start, end, dated)
            resolved_calendars = {}
            result = []
            day = start
            while day <= end:
                scheduled = [m for m in members if m.iteration.start_date <= day <= m.iteration.capacity_end_date]
                absent = any(a <= day <= b for a, b in ranges)
                dated_coverage = profile_coverage
                if profile_coverage is not None:
                    calendar = profile_coverage.by_year.get(day.year)
                    missing, ambiguous = calendar is None, False
                else:
                    candidates = scheduled or [m for m in members if m.iteration.start_date.year <= day.year <= m.iteration.end_date.year]
                    cache_key = (day.year, tuple(m.id for m in candidates))
                    if cache_key not in resolved_calendars:
                        resolved_calendars[cache_key] = agreed_calendar([member_coverages[m.id] for m in candidates], day.year)
                    calendar, missing, ambiguous = resolved_calendars[cache_key]
                    dated_coverage = member_coverages[candidates[0].id] if candidates else None
                    if not candidates:
                        missing = bool(members)
                if missing:
                    missing_years.add(day.year)
                uncertain |= ambiguous
                if calendar:
                    observed_zones.add(calendar.timezone)
                    observed_years.add(calendar.year)
                available = dated_coverage.hours(day) if calendar and not absent else 0.0
                def hours(member):
                    return 0.0 if absent else member_coverages[member.id].hours(day) or 0.0
                incomplete = any(member_coverages[m.id].by_year.get(day.year) is None for m in scheduled)
                allocated = sum(hours(m) * dated.percent(m, day) / 100 for m in scheduled)
                private_busy = sum(hours(m) * dated.percent(m, day) / 100 for m in scheduled
                    if authority and not (authority.operator or authority.local or authority.allows(m.iteration.project_id, "read")))
                productive = sum(hours(m) * dated.percent(m, day) / 100 *
                    (1 - m.operational_utilization / 100) * m.professionalism_coefficient for m in scheduled)
                committed, unknown_commitment = commitments.for_day(day)
                result.append({"date": day, "available_hours": round(available, 4) if calendar else None,
                    "allocated_hours": None if incomplete else round(allocated, 4), "private_busy_hours": None if incomplete else round(private_busy, 4),
                    "productive_hours": round(productive if available else 0, 4) if calendar else None,
                    "committed_effort_hours": round(committed, 4),
                    "has_unknown_commitment": unknown_commitment,
                    "overallocated_hours": round(max(0, allocated - available), 4) if calendar else None})
                day += timedelta(days=1)
            return {"profile_id": profile_id, "planning_revision": revision,
                "calendar_uncertain": uncertain, "timezone": canonical.timezone if canonical else (next(iter(observed_zones)) if len(observed_zones)==1 else None),
                "calendar_year": canonical.year if canonical else (next(iter(observed_years)) if len(observed_years)==1 else None),
                "missing_calendar_years": sorted(missing_years), "outside_calendar_year": bool(missing_years),
                "has_uncovered_commitments": commitments.uncovered,
                "has_unknown_effort": any(task.effort_hours is None for task in tasks), "days": result,
                "commitment_assumption": "Known effort is distributed proportionally over calendar working hours in each saved baseline; forecasts are excluded.",
                "allocations": [{"member_id": m.id, "iteration_id": m.iteration_id,
                    "availability_percent": m.availability_percent, "operational_utilization": m.operational_utilization,
                    "professionalism_coefficient": m.professionalism_coefficient} for m in members
                    if authority is None or authority.operator or authority.local or authority.allows(m.iteration.project_id, "read")],
                "formula": "allocated = person calendar hours after absence × availability on that date; productive = allocated × (1 − utilization) × coefficient",
                "rounding": "Round output hours to 4 decimals; calculate using unrounded values."}

    async def schedule_issues(self, iteration, members, *, before=None, baseline_overrides=None):
        """Return aggregate constraints without exposing private work or changing existing plans.

        ``before`` is the ``commitments`` an earlier check of the same command recorded before a
        publish. Saved commitments that already exceeded productive capacity on a date, and that
        the publish does not increase there, then do not refuse it: they are reported as the
        advisory ``committed_capacity_preexisting``. Overflow the publish adds still refuses.
        ``baseline_overrides`` maps task ids to the baseline dates a publish would save, so that
        a preview checks the commitments the publish will check.

        Days before today are never re-checked for committed overflow: a running iteration is
        checked from today, an iteration that has not started from its start, and an ended
        iteration on no day, so a late publish or correction is not refused for past days.
        """
        from app.services.work_metrics import working_today

        issues = []
        self.commitments = {}
        # For an ongoing iteration, a past overlap cannot constrain work scheduled from today.
        today = working_today(iteration.working_timezone)
        start = today if iteration.start_date <= today <= iteration.end_date else iteration.start_date
        # Days before today are never re-checked for committed overflow, an ended iteration's included:
        # a running iteration from today, a future one from its start, an ended one on no day.
        committed_from = max(today, iteration.start_date)
        missing = AnnualCalendars.for_iteration(iteration).missing_years(iteration.start_date, iteration.end_date)
        if missing:
            issues.append({"profile_id": None, "code": "calendar_outside_year", "missing_calendar_years": missing,
                           "message": "Select an annual calendar for every year of this iteration."})
        if any(member.profile_id is None for member in members):
            issues.append({"profile_id": None, "code": "capacity_profile_required",
                "message": "Link every allocation to a durable profile before committing shared capacity."})
        # Agent rows that plan by supplier quota share the supplier's windows instead of the profile's days.
        from app.services.quota_planning import QuotaPlanner
        self.quota_plan = plan = await QuotaPlanner(self.db).plan(iteration, list(members))
        for profile_id in sorted({member.profile_id for member in members if member.profile_id is not None}):
            if missing and (iteration.end_date - iteration.start_date).days > 365:
                # The forecast is already held. Avoid expanding an arbitrarily long
                # uncovered interval; still identify the affected owner and years.
                owner = next(row for row in members if row.profile_id == profile_id)
                coverage = await self.coverage_for(owner)
                missing_years = coverage.missing_years(iteration.start_date, iteration.end_date)
                if missing_years:
                    issues.append({"profile_id":profile_id,"code":"calendar_reconciliation_required",
                        "missing_calendar_years":missing_years,"message":"Select a person calendar covering this plan before committing."})
                continue
            projection = await self._projection(profile_id, start, iteration.end_date, baseline_overrides)
            if projection["calendar_uncertain"] or projection["outside_calendar_year"]:
                issues.append({"profile_id": profile_id, "code": "calendar_reconciliation_required",
                    "missing_calendar_years": projection["missing_calendar_years"],
                    "message": "Select a person calendar covering this plan before committing."})
            if projection["has_uncovered_commitments"]:
                issues.append({"profile_id": profile_id, "code": "commitment_calendar_coverage_missing",
                    "message": "This person's saved commitment has an unknown distribution. Ask the capacity owner "
                               "to reconcile its annual rules before publishing a baseline. The draft forecast remains available."})
            if profile_id in plan.profile_ids:
                continue
            checked = self.commitments[profile_id] = {row["date"]: (row["committed_effort_hours"], row["productive_hours"])
                for row in projection["days"] if row["productive_hours"] is not None and row["date"] >= committed_from}
            overflow = [day for day, (committed, productive) in checked.items() if committed > productive + .000001]
            prior = (before or {}).get(profile_id, {})

            def predates(day):
                committed, productive = prior.get(day, (0.0, None))
                return productive is not None and committed > productive + .000001 and checked[day][0] <= committed + .000001

            kept = [day for day in overflow if before is not None and predates(day)]
            added = [day for day in overflow if day not in kept]
            for code, days in (("committed_capacity_exceeded", added), ("committed_capacity_preexisting", kept)):
                if days:
                    issues.append(await self._commitment_issue(code, profile_id, days, iteration,
                                                               baseline_overrides, publishing=before is not None))
            dates = [str(row["date"]) for row in projection["days"] if row["overallocated_hours"] and row["overallocated_hours"] > .000001]
            if dates:
                context = await self._overallocation_context(profile_id, dates, iteration)
                finished = [row["name"] for row in context["iterations"] if row["closable"]]
                message = "Reduce overlapping allocations or change the plan dates before committing."
                if finished:
                    message = (f"All work in {', '.join(finished)} is finished: close "
                               f"{'it' if len(finished) == 1 else 'them'} to release the capacity they hold. "
                               "Otherwise reduce overlapping allocations or change the plan dates before committing.")
                issues.append({"profile_id": profile_id, "code": "shared_capacity_overallocated", "dates": dates,
                    **context, "message": message})
        issues.extend(plan.issues)
        return issues

    async def _commitment_issue(self, code, profile_id, days, iteration, baseline_overrides, *, publishing):
        """Name the person, the days, the iterations sharing them and the tasks whose saved commitments
        exceed productive capacity there, with what would resolve it.

        Closing a finished iteration is not offered: its rows hold capacity, not commitments, so
        closing it would lower productive capacity without releasing any commitment.
        """
        context = await self._overallocation_context(profile_id, [day.isoformat() for day in days], iteration,
                                                     offer_close=False)
        tasks, hidden = await self._commitment_holders(profile_id, days, baseline_overrides)
        profile = context["profile_name"] or f"Profile {profile_id}"
        ranges = ", ".join(row["start_date"] if row["start_date"] == row["end_date"]
                           else f"{row['start_date']} to {row['end_date']}" for row in context["date_ranges"])
        if code == "committed_capacity_preexisting":
            message = (f"{profile}'s saved commitments already exceed productive capacity on {ranges}. This schedule "
                       "adds nothing on those days, so it can be published; the overflow remains until those commitments change.")
        else:
            names = [f"{task['title']} ({task['iteration_name']})" for task in tasks[:5]]
            if len(tasks) > 5:
                names.append(f"{len(tasks) - 5} more")
            if hidden:
                names.append(f"{hidden} in projects you cannot open")
            message = (f"This schedule adds work where {profile}'s saved commitments exceed productive capacity: {ranges}. "
                       if publishing else f"{profile}'s saved commitments exceed productive capacity on {ranges}. ")
            if names:
                message += f"Committed there: {'; '.join(names)}. "
            message += ("Move the new work to other days, publish with a rebaseline reason so committed tasks take their "
                        "new dates, accept resolved work that still holds those days, or raise this person's availability on them.")
            if not publishing:
                message += " A schedule that adds no work on those days can still be published."
        issue = {"profile_id": profile_id, "code": code, "dates": [day.isoformat() for day in days], **context,
                 "tasks": tasks, "message": message}
        if hidden:
            issue["hidden_task_count"] = hidden
        return issue

    async def _commitment_holders(self, profile_id, days, baseline_overrides=None):
        """The open tasks whose saved commitment holds hours on any of ``days``.

        Tasks of projects the caller cannot read are counted, never named.
        """
        from app.models.task import Task
        from app.services.work_metrics import CURRENT_EFFORT_EXCLUDED_STATUSES, included_work_ids

        authority = self.db.info.get("authority")
        with internal_authority(self.db):
            members = {member.id: member for member in (await self.db.scalars(select(TeamMember).join(Iteration).where(
                TeamMember.profile_id == profile_id, Iteration.closed_on.is_(None),
                Iteration.start_date <= days[-1], Iteration.end_date >= days[0])
                .options(selectinload(TeamMember.iteration)))).all()}
            if not members:
                return [], 0
            included = await included_work_ids(self.db, {member.iteration_id for member in members.values()})
            rows = (await self.db.execute(select(
                Task.id, Task.title, Task.assignee_id, Task.status, Task.effort_hours,
                Task.baseline_start_date, Task.baseline_end_date,
            ).where(Task.assignee_id.in_(list(members)), Task.id.in_(included),
                    Task.status.notin_(CURRENT_EFFORT_EXCLUDED_STATUSES)).order_by(Task.id))).all()
        named, hidden = [], 0
        for row in rows:
            row = _with_baseline(row, (baseline_overrides or {}).get(row.id))
            first, last = row.baseline_start_date, row.baseline_end_date
            if not row.effort_hours or not first or not last or not any(first <= day <= last for day in days):
                continue
            other = members[row.assignee_id].iteration
            if authority and not (authority.operator or authority.local or authority.allows(other.project_id, "read")):
                hidden += 1
                continue
            named.append({"task_id": row.id, "title": row.title, "status": row.status, "effort_hours": row.effort_hours,
                          "iteration_id": other.id, "iteration_name": other.name,
                          "baseline_start_date": first.isoformat(), "baseline_end_date": last.isoformat()})
        named.sort(key=lambda item: (item["baseline_start_date"], item["task_id"]))
        return named, hidden

    async def _overallocation_context(self, profile_id, dates, iteration, *, offer_close=True):
        """Name the profile, the conflicting day ranges and the iterations that share the profile on them.

        Iterations of projects the caller cannot read are counted, never named. Another open iteration
        whose applicable work exists and is all terminal is marked closable: closing it releases its rows
        from the closing date, so it is offered only while a conflict date is today or later. A closable
        entry carries the revision a close needs and whether the caller may close it. An iteration with any open applicable work, or with none at all, is never closable.
        """
        from app.config import get_settings

        days = [date.fromisoformat(value) for value in dates]
        ranges = []
        for day in days:
            if ranges and (day - ranges[-1][1]).days == 1:
                ranges[-1][1] = day
            else:
                ranges.append([day, day])
        authority = self.db.info.get("authority")
        with internal_authority(self.db):
            profile = await self.db.get(TeamMemberProfile, profile_id)
            rows = list((await self.db.scalars(select(TeamMember).join(Iteration).where(
                TeamMember.profile_id == profile_id, Iteration.start_date <= days[-1], Iteration.end_date >= days[0])
                .options(selectinload(TeamMember.iteration)))).all())
        shared, hidden = {}, 0
        for row in rows:
            other = row.iteration
            if not any(other.start_date <= day <= other.capacity_end_date for day in days):
                continue
            if other.id != iteration.id and authority and not (
                    authority.operator or authority.local or authority.allows(other.project_id, "read")):
                hidden += 1
                continue
            if row.availability_percent <= 0 and other.id != iteration.id:
                continue
            shared[other.id] = {"iteration_id": other.id, "name": other.name, "start_date": other.start_date.isoformat(),
                "end_date": other.capacity_end_date.isoformat(), "availability_percent": row.availability_percent,
                "is_current": other.id == iteration.id, "closable": False}
        # Closing releases capacity from the closing date only: offer it only when a conflict date is still ahead.
        from app.services.work_metrics import working_today
        upcoming = offer_close and days[-1] >= working_today(iteration.working_timezone)
        candidates = {row.iteration for row in rows if upcoming and row.iteration_id in shared
                      and row.iteration_id != iteration.id and row.iteration.closed_on is None}
        for other in sorted(await self._finished_iterations(candidates), key=lambda item: item.id):
            shared[other.id].update(closable=True, revision=other.revision, can_close=(
                authority.allows(other.project_id, "manage") if authority
                else get_settings().workchord_auth_mode == "trusted_local"))
        context = {"profile_name": profile.display_name if profile else None,
            "date_ranges": [{"start_date": a.isoformat(), "end_date": b.isoformat()} for a, b in ranges],
            "iterations": sorted(shared.values(), key=lambda item: (item["start_date"], item["iteration_id"]))}
        if hidden:
            context["hidden_iteration_count"] = hidden
        return context

    async def _finished_iterations(self, iterations):
        """Return the iterations whose applicable work exists and is all closed or canceled."""
        from sqlalchemy import func
        from app.models.task import Task
        from app.services.work_metrics import included_work_ids

        finished = []
        with internal_authority(self.db):
            for other in iterations:
                try:
                    included = await included_work_ids(self.db, {other.id})
                except PlanningConflict:
                    continue
                total, remaining = (await self.db.execute(select(func.count(), func.count().filter(Task.status != "closed"))
                                                          .where(Task.id.in_(included)))).one()
                if total and not remaining:
                    finished.append(other)
        return finished
