"""Each capacity row's tasks and the whole working days they hold, projected and saved."""

from contextlib import asynccontextmanager
from datetime import date, datetime, timezone

import httpx
import pytest
from fastapi import Request
from sqlalchemy import select

from app.commands import command_transaction
from app.database import get_db
from app.main import app
from app.models.task import Task
from app.models.team_member import TeamMember, TeamMemberCapacityAdjustment, Vacation
from app.services.scheduler_service import SchedulerService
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
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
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
