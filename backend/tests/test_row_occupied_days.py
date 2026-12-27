"""Each capacity row's tasks and the whole working days they hold, projected and saved."""

from contextlib import asynccontextmanager, contextmanager
from datetime import date, datetime, timezone
from types import SimpleNamespace

import httpx
import pytest
import pytest_asyncio
from fastapi import Request
from sqlalchemy import event, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.commands import command_transaction
from app.database import get_db
from app.main import app
from app.models.calendar import Calendar
from app.models.capacity import ProfileAbsence, ProfileAvailability
from app.models.iteration import Iteration
from app.models.task import Task, TaskDependency
from app.models.team_member import TeamMember, TeamMemberCapacityAdjustment, TeamMemberProfile, Vacation
from app.routers import gantt
from app.services.calendar_rules import AnnualCalendars, dates_within
from app.services.capacity_service import CapacityService
from app.services.iteration_service import IterationService
from app.services.scheduler_service import SchedulerService
from app.services.team_service import TeamService
from tests.support.authority import as_authority, http_authority_override  # noqa: F401
from tests.test_scheduler_dependencies import make_plan


@pytest.fixture(autouse=True)
def fixed_working_date(monkeypatch):
    from app.services import work_metrics

    monkeypatch.setattr(work_metrics, "utc_now", lambda: datetime(2026, 1, 5, 12, tzinfo=timezone.utc))


@asynccontextmanager
async def plan_api(db):
    """The HTTP routes on the test's database: a preview rolls back, everything else commits."""
    async def isolated_db(request: Request):
        async with type(db)(db.bind, expire_on_commit=False) as session:
            mode = "preview" if request.url.path.endswith("/preview") else "write"
            async with command_transaction(session, mode=mode):
                yield session

    previous = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = isolated_db
    try:
        # A read that fails is an answer to assert on, not an exception to the test.
        transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            yield client
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)


async def read(api, method, path, **kwargs):
    response = await api.request(method, path, **kwargs)
    assert response.status_code == 200, response.text
    return response.json()


async def projected(api, iteration_id):
    return await read(api, "POST", f"/api/iterations/{iteration_id}/schedule/preview", json={"changes": []})


async def apply(api, iteration_id, preview):
    return await read(api, "POST", f"/api/iterations/{iteration_id}/schedule", json={
        "expected_revision": preview["input_revision"],
        "expected_planning_revision": preview["input_planning_revision"]})


async def saved(api, iteration_id):
    return await read(api, "GET", f"/api/iterations/{iteration_id}/gantt")


def by_row(rows):
    return {row["member_id"]: (row["task_count"], row["occupied_days"], row["tasks_without_days"]) for row in rows}


def add_work(db, member, title, hours, **fields):
    values = dict(title=title, iteration=member.iteration, assignee=member, effort_hours=hours,
                  nominal_day_hours=8, priority=5, status="planned")
    values.update(fields)
    task = Task(**values)
    db.add(task)
    return task


async def test_short_tasks_occupy_one_day_each_however_few_hours_they_hold(db_session):
    iteration, (member,), tasks = await make_plan(db_session, 1, [0] * 22, [])
    for index, task in enumerate(tasks):
        task.effort_hours = 3 if index < 20 else 4
    await db_session.commit()

    async with plan_api(db_session) as api:
        preview = await projected(api, iteration.id)
        before = await saved(api, iteration.id)
        workload = await read(api, "GET", f"/api/team-members/{member.id}/workload")
        await apply(api, iteration.id, preview)
        after = await saved(api, iteration.id)

    assert sum(task.effort_hours for task in tasks) == 68 == workload["allocated_hours"]
    assert by_row(preview["schedule_result"]["row_days"]) == {member.id: (22, 22, 0)}
    starts = {task["start_date"] for task in preview["tasks"]}
    assert len(starts) == 22 and all(task["start_date"] == task["end_date"] for task in preview["tasks"])
    # Nothing is saved yet: the saved plan's figures hold no day.
    assert by_row(before.get("row_days", [])) == {member.id: (22, 0, 22)}
    assert by_row(after["row_days"]) == {member.id: (22, 22, 0)}


async def test_a_task_over_several_days_holds_its_working_days_not_its_calendar_span(db_session):
    iteration, (member,), (task,) = await make_plan(db_session, 1, [0], [])
    task.effort_hours, task.min_start_date = 24, date(2026, 1, 8)
    iteration.calendar.holidays = ["2026-01-09"]
    await db_session.commit()

    async with plan_api(db_session) as api:
        preview = await projected(api, iteration.id)
        await apply(api, iteration.id, preview)
        after = await saved(api, iteration.id)

    (row,) = preview["tasks"]
    # Thursday to the next Tuesday: six calendar days with a holiday and a weekend inside.
    assert (row["start_date"], row["end_date"]) == ("2026-01-08", "2026-01-13")
    assert by_row(preview["schedule_result"]["row_days"]) == {member.id: (1, 3, 0)}
    assert by_row(after["row_days"]) == {member.id: (1, 3, 0)}


async def test_started_work_does_not_hold_the_days_its_assignee_is_absent(db_session):
    iteration, (member,), (task,) = await make_plan(db_session, 1, [0], [])
    task.status = "active"
    task.start_date, task.end_date = date(2026, 1, 5), date(2026, 1, 9)
    db_session.add(Vacation(team_member_id=member.id, start_date=date(2026, 1, 7), end_date=date(2026, 1, 8)))
    await db_session.commit()

    async with plan_api(db_session) as api:
        preview = await projected(api, iteration.id)
        rows = (await saved(api, iteration.id))["row_days"]

    assert by_row(preview["schedule_result"]["row_days"]) == {member.id: (1, 3, 0)}
    assert by_row(rows) == {member.id: (1, 3, 0)}


async def test_a_date_adjusted_to_no_capacity_inside_a_task_is_not_held(db_session):
    iteration, (member,), (task,) = await make_plan(db_session, 1, [0], [])
    task.effort_hours = 16
    db_session.add(TeamMemberCapacityAdjustment(
        team_member_id=member.id, start_date=date(2026, 1, 6), end_date=date(2026, 1, 6),
        availability_percent=0, base_availability_percent=100, reason="Elsewhere for the day",
        group_token="elsewhere"))
    await db_session.commit()

    async with plan_api(db_session) as api:
        preview = await projected(api, iteration.id)
        await apply(api, iteration.id, preview)
        after = await saved(api, iteration.id)

    (row,) = preview["tasks"]
    assert (row["start_date"], row["end_date"]) == ("2026-01-05", "2026-01-07")
    assert by_row(preview["schedule_result"]["row_days"]) == {member.id: (1, 2, 0)}
    assert by_row(after["row_days"]) == {member.id: (1, 2, 0)}


async def test_waiting_days_are_not_occupied_days(db_session):
    iteration, members, (prerequisite, waiting) = await make_plan(db_session, 2, [0, 1], [(0, 1)])
    prerequisite.effort_hours = 40
    await db_session.commit()

    async with plan_api(db_session) as api:
        preview = await projected(api, iteration.id)

    assert preview["schedule_result"]["idle_days"][0]["idle_working_days"] == 5
    assert by_row(preview["schedule_result"]["row_days"]) == {members[0].id: (1, 5, 0), members[1].id: (1, 1, 0)}


async def test_each_kind_of_work_is_counted_once_or_not_at_all(db_session):
    """Parents, ended work, stopped work and work without dates, in the projected and in the saved figures."""
    iteration, (member, other), _ = await make_plan(db_session, 2, [], [])
    past = dict(start_date=date(2026, 1, 12), end_date=date(2026, 1, 13))
    parent = add_work(db_session, member, "Parent", 99, is_summary=True)
    await db_session.flush()
    add_work(db_session, member, "First part", 8, parent_id=parent.id)
    add_work(db_session, member, "Second part", 8, parent_id=parent.id)
    held = dict(start_date=date(2026, 1, 19), end_date=date(2026, 1, 20))
    add_work(db_session, member, "In progress", 8, status="active", **held)
    # Saved over the same dates: it holds them too, and they count once.
    add_work(db_session, member, "Also in progress", 8, status="active", **held)
    add_work(db_session, member, "Implemented", 8, status="resolved",
             start_date=date(2026, 1, 21), end_date=date(2026, 1, 22))
    add_work(db_session, member, "Accepted", 8, status="closed", **past)
    add_work(db_session, member, "Postponed", 8, status="postponed", **past)
    add_work(db_session, member, "Deferred", 8, is_deferred=True, **past)
    deferred = add_work(db_session, member, "Deferred parent", 8, is_summary=True, is_deferred=True)
    await db_session.flush()
    add_work(db_session, member, "Part of deferred work", 8, parent_id=deferred.id, **past)
    add_work(db_session, member, "Canceled", 8, canceled_at=datetime(2026, 1, 2, tzinfo=timezone.utc), **past)
    add_work(db_session, member, "Blocked", 8, blocked_reason="Waiting for access", **past)
    add_work(db_session, member, "No estimate", None)
    await db_session.commit()

    async with plan_api(db_session) as api:
        preview = await projected(api, iteration.id)
        workload = await read(api, "GET", f"/api/team-members/{member.id}/workload")
        await apply(api, iteration.id, preview)
        after = await saved(api, iteration.id)

    # Counted: two parts, both in progress, implemented, blocked and the unestimated task.
    assert workload["allocated_hours"] == 48
    # Days: one for each part, then 19 to 22 January; the two days two tasks hold count once.
    expected = {member.id: (7, 6, 2), other.id: (0, 0, 0)}
    assert by_row(preview["schedule_result"]["row_days"]) == expected
    assert by_row(after["row_days"]) == expected


async def test_dates_kept_as_saved_are_held_in_the_projection_and_after_apply(db_session):
    iteration, (member,), (task,) = await make_plan(db_session, 1, [0], [])
    task.effort_hours = None
    task.start_date, task.end_date = date(2026, 1, 14), date(2026, 1, 16)
    await db_session.commit()

    async with plan_api(db_session) as api:
        preview = await projected(api, iteration.id)
        await apply(api, iteration.id, preview)
        after = await saved(api, iteration.id)

    assert [item["task_id"] for item in preview["schedule_result"]["kept_dates"]] == [task.id]
    assert by_row(preview["schedule_result"]["row_days"]) == {member.id: (1, 3, 0)}
    assert by_row(after["row_days"]) == {member.id: (1, 3, 0)}


async def test_two_rows_of_one_person_each_count_their_own_days(db_session):
    iteration, (first, second), tasks = await make_plan(db_session, 2, [0, 0, 1], [])
    second.profile_id = first.profile_id
    await db_session.commit()

    await SchedulerService(db_session).schedule_iteration(iteration.id)
    members = list((await db_session.scalars(
        select(TeamMember).where(TeamMember.iteration_id == iteration.id).order_by(TeamMember.id))).all())
    async with plan_api(db_session) as api:
        rows = by_row((await saved(api, iteration.id))["row_days"])

    assert len(members) == 2 and tasks[2].start_date == tasks[0].start_date
    # The same Monday is held on both rows and is not merged between them.
    assert rows == {first.id: (2, 2, 0), second.id: (1, 1, 0)}


async def test_saved_dates_without_a_calendar_give_no_day_count(db_session):
    iteration, (member,), (task,) = await make_plan(db_session, 1, [0], [])
    task.status = "resolved"
    task.start_date, task.end_date = date(2027, 1, 4), date(2027, 1, 5)
    await db_session.commit()

    async with plan_api(db_session) as api:
        rows = (await saved(api, iteration.id))["row_days"]

    assert rows == [{"member_id": member.id, "task_count": 1, "occupied_days": None, "tasks_without_days": None}]


def own_week(name, **fields):
    return Calendar(name=name, year=2026, nominal_day_hours=8, holidays=[], short_days=[], weekend_days=[5, 6],
                    **fields)


@contextmanager
def counted_statements(db):
    """The statements the database is sent while the block runs."""
    statements = []

    def note(connection, cursor, statement, *rest):
        statements.append(statement)

    event.listen(db.bind.sync_engine, "before_cursor_execute", note)
    try:
        yield statements
    finally:
        event.remove(db.bind.sync_engine, "before_cursor_execute", note)


async def test_the_chart_asks_the_database_as_often_for_many_rows_as_for_few(db_session):
    async def plan_of(rows):
        iteration, members, _ = await make_plan(db_session, rows, [0, 1, 2, 3, 4], [])
        calendar = own_week("Own week")
        db_session.add(calendar)
        await db_session.flush()
        for index, member in enumerate(members):
            if index % 2:
                db_session.add(ProfileAvailability(profile_id=member.profile_id, calendar_id=calendar.id))
            db_session.add(ProfileAbsence(profile_id=member.profile_id, start_date=date(2026, 3, 2),
                                          end_date=date(2026, 3, 3)))
            db_session.add(Vacation(team_member_id=member.id, start_date=date(2026, 4, 6), end_date=date(2026, 4, 7)))
        await db_session.commit()
        return iteration.id

    plans = {rows: await plan_of(rows) for rows in (5, 25)}
    counts = {}
    async with plan_api(db_session) as api:
        await saved(api, plans[5])
        for rows, iteration_id in plans.items():
            with counted_statements(db_session) as statements:
                chart = await saved(api, iteration_id)
            assert len(chart["row_days"]) == rows
            counts[rows] = len(statements)

    assert counts[5] == counts[25]


async def test_the_read_for_all_rows_gives_what_each_row_is_given_alone(db_session):
    iteration, (chosen, inherited, absent, elsewhere, unlinked), _ = await make_plan(db_session, 5, [], [])
    other, (also_elsewhere,), _ = await make_plan(db_session, 1, [], [])
    also_elsewhere.profile_id = elsewhere.profile_id
    unlinked.profile_id = None
    calendar = own_week("Own week")
    db_session.add(calendar)
    await db_session.flush()
    db_session.add(ProfileAvailability(profile_id=chosen.profile_id, calendar_id=calendar.id))
    # A profile with availability settings that select no calendar uses the iteration's.
    db_session.add(ProfileAvailability(profile_id=inherited.profile_id, calendar_id=None))

    def days(first, last):
        return date(2026, 3, first), date(2026, 3, last)

    def recorded(member, first, last, **fields):
        row = ProfileAbsence(profile_id=member.profile_id, start_date=days(first, last)[0],
                             end_date=days(first, last)[1], **fields)
        db_session.add(row)
        return row

    def time_off(member, first, last, **fields):
        db_session.add(Vacation(team_member_id=member.id, start_date=days(first, last)[0],
                                end_date=days(first, last)[1], **fields))

    covered = recorded(absent, 2, 3)
    recorded(absent, 4, 5, deleted=True)
    await db_session.flush()
    # The same absence seen from the row: the recorded one already covers it.
    time_off(absent, 2, 3, profile_absence_id=covered.id)
    time_off(also_elsewhere, 9, 10)
    time_off(unlinked, 16, 17)
    await db_session.commit()
    ids = [member.id for member in (chosen, inherited, absent, elsewhere, unlinked)]

    async def rows_of(session):
        # The rows' iteration stays referenced, as it is by the chart read that asks for them.
        session.info["iteration"] = await IterationService(session).get_by_id(iteration.id)
        members = {member.id: member for member in await TeamService(session).get_by_iteration(iteration.id)}
        return [members[member_id] for member_id in ids]

    async with type(db_session)(db_session.bind, expire_on_commit=False) as session:
        together = await CapacityService(session).coverage_and_absences(await rows_of(session))
    async with type(db_session)(db_session.bind, expire_on_commit=False) as session:
        service = CapacityService(session)
        alone = {member.id: (await service.coverage_for(member), await service.absence_ranges(member))
                 for member in await rows_of(session)}

    assert {key: (coverage.signature(), sorted(absences)) for key, (coverage, absences) in together.items()} \
        == {key: (coverage.signature(), sorted(absences)) for key, (coverage, absences) in alone.items()}
    assert {key: coverage.primary.id == calendar.id for key, (coverage, _) in together.items()} \
        == dict(zip(ids, [True, False, False, False, False]))
    assert {key: sorted(tuple(item) for item in absences) for key, (_, absences) in together.items()} \
        == dict(zip(ids, [[], [], [days(2, 3)], [days(9, 10)], [days(16, 17)]]))


# Entered ranges may reach any date the calendar type has. Calendars stop at 2100 and one capacity adjustment at
# 366 days, both refused beyond that on entry; absences, time off, iteration periods and imported task dates do not.
LAST = date.max


async def time_off(api, member, first, last):
    iteration = member.iteration_id
    revision = (await read(api, "GET", f"/api/iterations/{iteration}/gantt"))["iteration"]["revision"]
    response = await api.post(f"/api/team-members/{member.id}/vacations", json={
        "start_date": str(first), "end_date": str(last), "expected_revisions": {str(iteration): revision}})
    assert response.status_code == 201, response.text


async def recorded_absence(api, member, first, last):
    response = await api.post(f"/api/team-member-profiles/{member.profile_id}/absences",
                              json={"start_date": str(first), "end_date": str(last)})
    assert response.status_code == 201, response.text


@pytest.mark.parametrize("enter", [recorded_absence, time_off])
async def test_an_absence_without_a_practical_end_does_not_fail_the_chart(db_session, enter):
    iteration, (member,), (task,) = await make_plan(db_session, 1, [0], [])
    task.effort_hours = 16
    await db_session.commit()

    async with plan_api(db_session) as api:
        # Monday and Tuesday are the only days the row still has.
        await enter(api, member, date(2026, 1, 7), LAST)
        before = await saved(api, iteration.id)
        task.start_date, task.end_date = date(2026, 1, 5), date(2026, 1, 6)
        await db_session.commit()
        after = await saved(api, iteration.id)

    assert by_row(before["row_days"]) == {member.id: (1, 0, 1)}
    assert by_row(after["row_days"]) == {member.id: (1, 2, 0)}


async def test_an_absence_that_began_long_ago_on_an_iteration_that_did_too_is_read(db_session):
    iteration, (member,), (task,) = await make_plan(db_session, 1, [0], [])
    iteration.start_date = date.min
    task.status, task.start_date, task.end_date = "active", date(2026, 1, 5), date(2026, 1, 9)
    await db_session.commit()

    async with plan_api(db_session) as api:
        await recorded_absence(api, member, date.min, date(2026, 1, 6))
        chart = await saved(api, iteration.id)

    assert by_row(chart["row_days"]) == {member.id: (1, 3, 0)}


async def test_an_absence_entirely_in_the_far_future_takes_no_day(db_session):
    iteration, (member,), (task,) = await make_plan(db_session, 1, [0], [])
    task.status, task.start_date, task.end_date = "active", date(2026, 1, 5), date(2026, 1, 9)
    await db_session.commit()

    async with plan_api(db_session) as api:
        await recorded_absence(api, member, date(9000, 1, 1), LAST)
        chart = await saved(api, iteration.id)

    assert by_row(chart["row_days"]) == {member.id: (1, 5, 0)}


@pytest.mark.parametrize(("starts", "ranges", "expected"), [
    # From the start of the iteration to the end of the last year with a calendar, however far the range reaches.
    (date(2026, 1, 5), [(date(2026, 1, 5), date.max)], (date(2026, 1, 5), date(2027, 12, 31))),
    (date(2026, 1, 5), [(date.min, date.max)], (date(2026, 1, 5), date(2027, 12, 31))),
    # An iteration that began long ago is walked from the first year with a calendar.
    (date.min, [(date.min, date.max)], (date(2026, 1, 1), date(2027, 12, 31))),
    (date(2026, 1, 5), [(date(9000, 1, 1), date.max)], None),
    (date(2026, 1, 5), [(date.min, date(2000, 1, 1))], None),
    # One day stays one day, and a range that ends before it starts holds none.
    (date(2026, 1, 5), [(date(2026, 1, 9), date(2026, 1, 9))], (date(2026, 1, 9), date(2026, 1, 9))),
    (date(2026, 1, 5), [(date(2026, 1, 9), date(2026, 1, 8))], None),
])
def test_a_saved_plan_walks_absent_dates_only_within_the_years_the_calendars_span(starts, ranges, expected):
    calendars = [own_week("This year"), Calendar(name="Next year", year=2027, nominal_day_hours=8, holidays=[],
                                                 short_days=[], weekend_days=[5, 6])]
    coverage = AnnualCalendars(calendars[0], calendars[1:])

    absent = SchedulerService._saved_plan_absence_dates(ranges, SimpleNamespace(start_date=starts), coverage)

    assert absent == every_date(expected)


def every_date(span):
    if span is None:
        return set()
    return {date.fromordinal(day) for day in range(span[0].toordinal(), span[1].toordinal() + 1)}


@pytest.mark.parametrize(("starts", "entered", "expected"), [
    # Years before and after those any calendar of the plan covers are walked like the others.
    (date(2025, 12, 8), (date(2025, 12, 22), date(2025, 12, 23)), (date(2025, 12, 22), date(2025, 12, 23))),
    (date(2026, 1, 5), (date(2027, 12, 30), date(2029, 1, 2)), (date(2027, 12, 30), date(2029, 1, 2))),
    (date(2026, 1, 5), (date(2025, 12, 22), date(2026, 1, 7)), (date(2026, 1, 5), date(2026, 1, 7))),
    (date(2026, 1, 5), (date(2025, 12, 22), date(2025, 12, 23)), None),
    (date(2026, 1, 5), (date(2026, 1, 9), date(2026, 1, 8)), None),
    (date(2026, 1, 5), (date(9999, 12, 29), date(9999, 12, 30)), (date(9999, 12, 29), date(9999, 12, 30))),
])
def test_a_calculation_takes_every_absent_date_from_the_iteration_start_on(starts, entered, expected):
    absent = SchedulerService._calculation_absence_dates([entered], SimpleNamespace(start_date=starts))

    assert absent == every_date(expected)


def test_a_calculation_overflows_on_a_range_that_ends_on_the_last_date():
    with pytest.raises(OverflowError):
        SchedulerService._calculation_absence_dates([(LAST, LAST)], SimpleNamespace(start_date=date(2026, 1, 5)))


async def test_an_absence_on_a_row_whose_calendar_gives_no_working_hours_is_read(db_session):
    """Such a calendar covers no year, so there is no date to ask about."""
    iteration, (member,), _ = await make_plan(db_session, 1, [0], [])

    async with plan_api(db_session) as api:
        await recorded_absence(api, member, date(2026, 1, 7), LAST)
        iteration.calendar.nominal_day_hours = 0
        await db_session.commit()
        chart = await saved(api, iteration.id)

    assert by_row(chart["row_days"]) == {member.id: (1, 0, 1)}


async def test_the_chart_walks_time_off_only_across_the_days_it_shows(db_session, monkeypatch):
    iteration, (member,), _ = await make_plan(db_session, 1, [], [])
    walked = []

    def noted(*arguments):
        walked.append(arguments)
        return dates_within(*arguments)

    monkeypatch.setattr(gantt, "dates_within", noted)

    async with plan_api(db_session) as api:
        await time_off(api, member, date.min, LAST)
        walked.clear()
        chart = await saved(api, iteration.id)

    assert walked == [(date.min, LAST, iteration.start_date, iteration.end_date)]
    days = chart["member_vacations"][str(member.id)]
    assert (days[0], days[-1], len(days)) == ("2026-01-05", "2026-12-31", 361)


async def test_a_capacity_adjustment_on_the_last_dates_a_far_iteration_takes_is_read(db_session):
    iteration, (member,), (task,) = await make_plan(db_session, 1, [0], [])
    iteration.end_date = LAST
    task.start_date, task.end_date = date(2026, 1, 5), date(2026, 1, 9)
    for index, (first, last) in enumerate([(date(2026, 1, 7), date(2026, 1, 7)),
                                           (date(9999, 12, 1), date(9999, 12, 30))]):
        db_session.add(TeamMemberCapacityAdjustment(
            team_member_id=member.id, start_date=first, end_date=last, availability_percent=0,
            base_availability_percent=100, reason="Elsewhere", group_token=f"elsewhere-{index}"))
    await db_session.commit()

    async with plan_api(db_session) as api:
        chart = await saved(api, iteration.id)

    assert by_row(chart["row_days"]) == {member.id: (1, 4, 0)}


@pytest.mark.parametrize(("first", "last"), [
    (date(2026, 1, 5), date.max),
    (date.min, date(2026, 1, 9)),
    (date(9999, 1, 1), date.max),
])
async def test_task_dates_far_apart_leave_the_day_count_unknown(db_session, first, last):
    iteration, (member,), (task,) = await make_plan(db_session, 1, [0], [])
    task.status, task.start_date, task.end_date = "active", first, last
    await db_session.commit()

    async with plan_api(db_session) as api:
        chart = await saved(api, iteration.id)

    assert chart["row_days"] == [
        {"member_id": member.id, "task_count": 1, "occupied_days": None, "tasks_without_days": None}]


@pytest_asyncio.fixture(params=[pytest.param("sqlite", marks=pytest.mark.sqlite),
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.allow_network])])
async def session_on_each_database(request, sqlite_engine):
    engine = sqlite_engine
    if request.param == "postgresql":
        engine = create_async_engine(request.getfixturevalue("postgres_schema_database").url)
    async with async_sessionmaker(engine, expire_on_commit=False)() as session:
        yield session
    if engine is not sqlite_engine:
        await engine.dispose()


async def test_an_absence_from_before_a_rows_own_calendar_year_still_orders_its_work(session_on_each_database):
    """The row's own calendar covers this year only; its absence of last December still counts in placement."""
    db = session_on_each_database

    def week(name, year):
        return Calendar(name=name, year=year, nominal_day_hours=8, holidays=[f"{year}-01-01"], short_days=[],
                        weekend_days=[5, 6])

    iteration = Iteration(name="Across New Year", start_date=date(2025, 12, 8), end_date=date(2026, 2, 27),
                          calendar=week("Last year", 2025), additional_calendars=[week("This year", 2026)])
    member, other = (TeamMember(name=name, position="Developer", iteration=iteration, operational_utilization=0,
                                profile=TeamMemberProfile(display_name=name)) for name in ("Absent", "Waiting"))
    own = week("Own week", 2026)
    db.add_all([member, other, own])
    await db.flush()
    db.add(ProfileAvailability(profile_id=member.profile_id, calendar_id=own.id))
    small = add_work(db, member, "Small", 8)
    big = add_work(db, member, "Big", 80)
    waiting = add_work(db, other, "After small", 8)
    await db.flush()
    db.add(TaskDependency(task_id=waiting.id, depends_on_id=small.id))
    await db.commit()

    async with plan_api(db) as api:
        await recorded_absence(api, member, date(2025, 12, 22), date(2025, 12, 23))
        preview = await projected(api, iteration.id)
        await apply(api, iteration.id, preview)
        after = await saved(api, iteration.id)

    def dates(tasks):
        return {row["title"]: (row["start_date"], row["end_date"]) for row in tasks}

    expected = {"Big": ("2026-01-05", "2026-01-16"), "Small": ("2026-01-19", "2026-01-19"),
                "After small": ("2026-01-20", "2026-01-20")}
    assert dates(preview["tasks"]) == expected
    assert dates(after["tasks"]) == expected


def adjustment(member, first, last, percent):
    """A dated capacity adjustment, written as it is stored."""
    return TeamMemberCapacityAdjustment(
        team_member_id=member.id, start_date=first, end_date=last, availability_percent=percent,
        base_availability_percent=member.availability_percent, reason="Dated", group_token=f"{member.id}-{first}")


async def figures_of_a_calculation(api, iteration_id):
    """The rows' figures of a preview, of its apply and of the chart read after it."""
    preview = await projected(api, iteration_id)
    applied = await apply(api, iteration_id, preview)
    chart = await saved(api, iteration_id)
    return [by_row(preview["schedule_result"]["row_days"]), by_row(applied["row_days"]), by_row(chart["row_days"])]


@pytest.mark.usefixtures("http_authority_override")
async def test_a_row_at_zero_percent_holds_only_the_dates_lent_to_it(session_on_each_database):
    db = session_on_each_database
    iteration, (home,), _ = await make_plan(db, 1, [], [])
    other = Iteration(name="Other project", start_date=date(2026, 1, 5), end_date=date(2026, 2, 27),
                      calendar=iteration.calendar)
    lent = TeamMember(name="Lent", position="Developer", iteration=other, profile_id=home.profile_id,
                      operational_utilization=0, availability_percent=0)
    db.add(lent)
    await db.flush()
    add_work(db, lent, "Help", 24)
    await db.commit()

    async with plan_api(db) as api:
        person = as_authority(api, "human", local=True)
        for first, last in ((5, 6), (12, 13)):
            command = {"target_member_id": lent.id, "start_date": f"2026-01-{first:02}",
                       "end_date": f"2026-01-{last:02}", "reason": "Lend two days",
                       "sources": [{"member_id": home.id, "transferred_percent": 100}]}
            proposal = await read(person, "POST", "/api/team-capacity-transfers/preview", json=command)
            response = await person.post("/api/team-capacity-transfers",
                                         json={**command, "expected_revisions": proposal["observed_revisions"]})
            assert response.status_code == 200, response.text
        figures = await figures_of_a_calculation(person, other.id)

    # 24 hours at 8 a day on the lent 5, 6 and 12 January; the dates run from 5 to 12 January.
    assert figures == [{lent.id: (1, 3, 0)}] * 3


async def test_a_row_added_at_zero_percent_holds_only_the_dates_adjusted_above_it(session_on_each_database):
    db = session_on_each_database

    async def send(api, path, body):
        response = await api.post(path, json=body)
        assert response.status_code in (200, 201), (path, response.text)
        return response.json()

    async with plan_api(db) as api:
        calendar = await send(api, "/api/calendars", {
            "name": "2026", "year": 2026, "nominal_day_hours": 8, "weekend_days": [5, 6], "holidays": [],
            "short_days": []})
        iteration = await send(api, "/api/iterations", {
            "name": "January", "start_date": "2026-01-05", "end_date": "2026-02-27", "calendar_id": calendar["id"]})
        member = await send(api, f"/api/iterations/{iteration['id']}/team", {
            "name": "Part time", "position": "Developer", "availability_percent": 0,
            "expected_revisions": {str(iteration["id"]): iteration["revision"]}})
        context = await read(api, "GET", f"/api/tasks/planning-inputs/member/{member['id']}/context")
        await send(api, f"/api/team-members/{member['id']}/capacity-adjustments", {
            "reason": "Two days a week here", "expected_revisions": context["expected_revisions"],
            "adjustments": [{"start_date": f"2026-01-{day:02}", "end_date": f"2026-01-{day + 1:02}",
                             "availability_percent": 100} for day in (5, 12, 19)]})
        await send(api, f"/api/iterations/{iteration['id']}/tasks", {
            "title": "Build the report", "assignee_id": member["id"], "effort_hours": 24, "priority": 5})
        figures = await figures_of_a_calculation(api, iteration["id"])

    # The default share of operational work leaves 6.4 hours a lent day, so 24 hours take 5, 6, 12 and 13 January.
    assert figures == [{member["id"]: (1, 4, 0)}] * 3


async def test_started_work_holds_every_working_day_and_planned_work_the_days_its_row_can_work(
        session_on_each_database):
    db = session_on_each_database
    iteration, (member,), _ = await make_plan(db, 1, [], [])
    iteration.calendar.holidays = ["2026-01-07"]
    member.availability_percent = 0
    await db.flush()
    db.add_all([adjustment(member, date(2026, 1, day), date(2026, 1, day), 100) for day in (5, 13, 15)])
    db.add(adjustment(member, date(2026, 1, 8), date(2026, 1, 8), 0))
    db.add(ProfileAbsence(profile_id=member.profile_id, start_date=date(2026, 1, 9), end_date=date(2026, 1, 9)))
    for title, status, first, last in (("In progress", "active", 5, 12), ("Implemented", "resolved", 8, 13)):
        dates = date(2026, 1, first), date(2026, 1, last)
        add_work(db, member, title, 8, status=status, start_date=dates[0], end_date=dates[1],
                 baseline_start_date=dates[0], baseline_end_date=dates[1], baseline_revision=1)
    # Without an estimate the planned task keeps its dates.
    add_work(db, member, "Planned", None, start_date=date(2026, 1, 12), end_date=date(2026, 1, 16))
    await db.commit()

    async with plan_api(db) as api:
        figures = await figures_of_a_calculation(api, iteration.id)

    # Started work: 5, 6, 8, 12 and 13 January, past a holiday, an absence and a weekend, also where the row has
    # no capacity. Planned work: 13 and 15 January, the lent dates inside its own. 13 January counts once.
    assert figures == [{member.id: (3, 6, 0)}] * 3


async def test_the_saved_plan_is_counted_with_the_capacity_the_row_has_now(session_on_each_database):
    db = session_on_each_database
    iteration, (member,), _ = await make_plan(db, 1, [], [])
    add_work(db, member, "Kept", None, start_date=date(2026, 1, 5), end_date=date(2026, 1, 9))
    await db.commit()

    async with plan_api(db) as api:
        assert await figures_of_a_calculation(api, iteration.id) == [{member.id: (1, 5, 0)}] * 3

        async def figures_now():
            await db.commit()
            preview = await projected(api, iteration.id)
            chart = await saved(api, iteration.id)
            return by_row(preview["schedule_result"]["row_days"]), by_row(chart["row_days"])

        def both(days, without=0):
            return {member.id: (1, days, without)}, {member.id: (1, days, without)}

        away = adjustment(member, date(2026, 1, 6), date(2026, 1, 7), 0)
        db.add(away)
        assert await figures_now() == both(3)
        away.start_date = date(2026, 1, 7)
        assert await figures_now() == both(4)
        away.withdrawn_at = datetime(2026, 1, 5, 12, tzinfo=timezone.utc)
        assert await figures_now() == both(5)
        member.availability_percent = 0
        assert await figures_now() == both(0, 1)
        member.availability_percent = 100
        db.add(ProfileAbsence(profile_id=member.profile_id, start_date=date(2026, 1, 5), end_date=date(2026, 1, 5)))
        assert await figures_now() == both(4)


async def test_the_days_the_scheduler_reserves_are_the_days_counted_from_the_tasks_dates(
        session_on_each_database, monkeypatch):
    db = session_on_each_database
    iteration, (first, second, lent), _ = await make_plan(db, 3, [], [], end=date(2026, 1, 30))
    iteration.calendar.short_days, iteration.calendar.holidays = ["2026-01-08"], ["2026-01-12"]
    first.operational_utilization, lent.availability_percent = 20, 0
    await db.flush()
    db.add_all([adjustment(lent, date(2026, 1, first_day), date(2026, 1, last_day), percent)
                for first_day, last_day, percent in ((6, 6, 100), (8, 8, 100), (14, 14, 50), (20, 22, 100))])
    prerequisite = add_work(db, second, "Prerequisite", 40, priority=1)
    waiting = add_work(db, first, "Waits for it", 8, priority=2)
    add_work(db, first, "Pulled forward", 3, priority=9)
    add_work(db, second, "Past the end", 200)
    add_work(db, lent, "Over lent days", 14, priority=3)
    add_work(db, lent, "One hour", 1, priority=4)
    await db.flush()
    db.add(TaskDependency(task_id=waiting.id, depends_on_id=prerequisite.id))
    await db.commit()
    run = {}
    counting = SchedulerService._row_days

    def observed(self, schedules, tasks, *rest):
        run.update(schedules=schedules, tasks=list(tasks))
        return counting(self, schedules, tasks, *rest)

    monkeypatch.setattr(SchedulerService, "_row_days", observed)

    result = await SchedulerService(db).schedule_iteration(iteration.id)

    reserved, counted = {}, {}
    for member_id, schedule in run["schedules"].items():
        reserved[member_id] = set(schedule.allocated_dates)
        counted[member_id] = {day for task in run["tasks"] if task.assignee_id == member_id
                              for day in schedule.saved_days(task.start_date, task.end_date, started=False)}
    assert reserved == counted
    # The plan has what the comparison is about: work pulled forward, past the end, a short day, lent days.
    assert "reordered" in {decision.decision_type for decision in result.decisions}
    assert max(task.end_date for task in run["tasks"]) > iteration.end_date
    assert date(2026, 1, 8) in reserved[second.id] | reserved[lent.id]
    assert len(reserved[lent.id]) >= 3


async def test_a_preview_with_a_rebaseline_reason_gives_the_days_its_apply_and_the_chart_give(
        session_on_each_database):
    db = session_on_each_database
    iteration, (member,), _ = await make_plan(db, 1, [], [])
    monday = date(2026, 1, 5)
    committed = add_work(db, member, "Committed", 8, start_date=monday, end_date=monday,
                         baseline_start_date=monday, baseline_end_date=monday, baseline_revision=1)
    add_work(db, member, "More urgent", 16, priority=1)
    await db.commit()
    reason = {"rebaseline_reason": "Customer moved the launch"}

    async with plan_api(db) as api:
        preview = await read(api, "POST", f"/api/iterations/{iteration.id}/schedule/preview",
                             json={"changes": [], **reason})
        applied = await read(api, "POST", f"/api/iterations/{iteration.id}/schedule", json={
            "expected_revision": preview["input_revision"],
            "expected_planning_revision": preview["input_planning_revision"], **reason})
        chart = await saved(api, iteration.id)

    # The urgent work takes Monday and Tuesday, the committed task moves to Wednesday: three days for two tasks.
    expected = {member.id: (2, 3, 0)}
    assert by_row(preview["schedule_result"]["row_days"]) == expected
    assert by_row(applied["row_days"]) == expected
    assert by_row(chart["row_days"]) == expected
    await db.refresh(committed)
    assert (committed.baseline_revision, committed.baseline_start_date) == (2, date(2026, 1, 7))
