"""Closing terminal work releases its reservations from the iteration's working date."""

import asyncio
import json
from datetime import UTC, date, datetime

import pytest
from sqlalchemy import select

from app.config import get_settings
from app.models.capacity import PlanningState
from app.models.identity import CommandAudit
from app.models.iteration import Iteration
from app.models.recovery import TaskScheduleBaseline
from app.models.task import Task
from app.models.task_replacement import TaskReplacement
from app.models.task_status_log import TaskStatusLog
from app.models.team_member import TeamMemberCapacityAdjustment
from app.services import work_metrics
from app.services.team_service import TeamService
from tests.test_capacity_adjustments import FIRST, SECOND, THIRD, shared_person
from tests.test_iteration_date_move import human, managed, operator
from tests.test_review_provenance import database_engines
from tests.test_team_pm_dispatch import db_session_factory as db_session_factory  # noqa: F401


@pytest.fixture(autouse=True)
def working_date(monkeypatch):
    monkeypatch.setattr(work_metrics, "utc_now", lambda: datetime(2027, 1, 5, 12, tzinfo=UTC))
    yield
    get_settings.cache_clear()


async def readiness(api, iteration_id):
    response = await api.get(f"/api/iterations/{iteration_id}/planning-readiness")
    assert response.status_code == 200, response.text
    return response.json()["closure"]


async def projection(api, profile_id):
    response = await api.get(f"/api/team-member-profiles/{profile_id}/capacity",
        params={"start": FIRST.isoformat(), "end": THIRD.isoformat()})
    assert response.status_code == 200, response.text
    return [(row["allocated_hours"], row["committed_effort_hours"]) for row in response.json()["days"]]


async def preview(api, iteration_id):
    response = await api.post(f"/api/iterations/{iteration_id}/schedule/preview", json={})
    assert response.status_code == 200, response.text
    return response.json()


@database_engines
async def test_manager_closes_once_and_releases_only_remaining_shared_hours(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch
):
    db = db_session
    monkeypatch.setenv("STRICT_MUTATION_VERSIONS", "true")
    await managed(db, db_session_factory, monkeypatch)
    profile, projects, (finished, ongoing) = await shared_person(db, profile_factory, team_member_factory)
    # The projects are already on Tuesday while the UTC calendar is still on Monday.
    instant = datetime(2027, 1, 4, 23, 30, tzinfo=UTC)
    monkeypatch.setattr(work_metrics, "utc_now", lambda: instant)
    for project in projects:
        project.timezone = "Asia/Tokyo"
    leaves = [Task(title=title, iteration_id=finished.iteration_id, project_id=projects[0].id,
                   assignee_id=finished.id, status=status, canceled_at=canceled, effort_hours=16,
                   start_date=FIRST, end_date=THIRD, baseline_start_date=FIRST, baseline_end_date=THIRD,
                   baseline_revision=1, actual_start_date=FIRST, actual_end_date=FIRST)
              for title, status, canceled in [("Accepted", "closed", None), ("Withdrawn", "active", work_metrics.utc_now())]]
    active_task = Task(title="Next activity", iteration_id=ongoing.iteration_id, project_id=projects[1].id,
                       assignee_id=ongoing.id, status="planned", effort_hours=8)
    summary = Task(title="Finished group", is_summary=True, status="planned",
                   iteration_id=finished.iteration_id, project_id=projects[0].id)
    deferred = Task(title="Backlog", is_deferred=True, status="planned",
                    iteration_id=finished.iteration_id, project_id=projects[0].id)
    backlog_leaf = Task(title="Backlog activity", status="active", parent=deferred,
                        iteration_id=finished.iteration_id, project_id=projects[0].id)
    leaves[0].parent = summary
    superseded = Task(title="Earlier approach", status="resolved", canceled_at=work_metrics.utc_now(),
                      iteration_id=finished.iteration_id, project_id=projects[0].id)
    db.add_all([backlog_leaf, superseded, *leaves, active_task, TeamMemberCapacityAdjustment(team_member_id=finished.id,
        start_date=THIRD, end_date=THIRD, availability_percent=50, base_availability_percent=100,
        reason="Half day", group_token="a" * 36)])
    await db.flush()
    db.add(TaskStatusLog(task_id=leaves[0].id, from_status="resolved", to_status="closed",
                         changed_at=instant, reason="Review accepted"))
    db.add(TaskReplacement(original_task_id=superseded.id, replacement_task_id=leaves[0].id,
        project_id=projects[0].id, disposition="supersession", reason="The accepted work covers it."))
    db.add_all([TaskScheduleBaseline(task_id=leaf.id, revision=1, start_date=FIRST, end_date=THIRD,
                                    timezone="UTC", reason="Committed plan") for leaf in leaves])
    await db.commit()
    finished_id, finished_name = finished.id, finished.name
    manager = await human(db, {projects[0].id: "manager"})
    other_manager = await human(db, {projects[0].id: "manager"})
    editor = await human(db, {projects[0].id: "editor"})
    url = f"/api/iterations/{finished.iteration_id}/close"
    async with operator() as api:
        assert await projection(api, profile.id) == [(16, 0), (16, 0), (12, 0)]
        before = await preview(api, ongoing.iteration_id)
        assert "shared_capacity_overallocated" in {item["code"] for item in before["schedule_result"]["capacity_issues"]}
    async with editor() as api:
        assert not (await readiness(api, finished.iteration_id))["can_manage"]
        assert (await api.post(url)).status_code == 403
    async with manager() as api:
        status = await readiness(api, finished.iteration_id)
        assert status["can_manage"] and status["blocking_tasks"] == {}
        headers = {"X-Expected-Revisions": json.dumps({finished.iteration_id: status["revision"]})}
        missing = await api.post(url)
        assert missing.status_code == 422 and missing.json()["detail"]["code"] == "mutation_revision_required"
        stale = await api.post(url, headers={"X-Expected-Revisions": json.dumps({finished.iteration_id: status["revision"] + 1})})
        assert stale.status_code == 409 and stale.json()["detail"]["code"] == "iteration_version_conflict"
        async with other_manager() as concurrent:
            response, replay = await asyncio.gather(api.post(url, headers=headers), concurrent.post(url, headers=headers))
        assert replay.status_code == 200 and replay.json() == response.json()
        assert response.status_code == 200, response.text
        assert status["released_hours_by_row"] == []
        assert response.json() == {**status, "revision": status["revision"] + 1,
                                   "closed_on": SECOND.isoformat(), "released_hours": 68.0,
                                   "released_hours_by_row": [{"team_member_id": finished_id, "row_name": finished_name,
                                                              "hours": 68.0}]}
        assert (await api.post(url, headers=headers)).json() == response.json()
        assert await readiness(api, finished.iteration_id) == response.json()
        detail = (await api.get(f"/api/iterations/{finished.iteration_id}")).json()
        assert (detail["closed_on"], detail["end_date"]) == (SECOND.isoformat(), "2027-01-15")
        totals = (await api.get(f"/api/iterations/{finished.iteration_id}/planning-readiness")).json()
        assert (totals["planned_hours"], totals["assigned_hours"], totals["team_capacity_hours"]) == (16, 16, 8)
    async with editor() as api:
        assert (await api.post(url, headers=headers)).status_code == 403
    async with operator() as api:
        assert await projection(api, profile.id) == [(16, 0), (8, 0), (8, 0)]
        after = await preview(api, ongoing.iteration_id)
        issues = after["schedule_result"]["capacity_issues"]
        assert not issues
        assert after["schedule_result"]["success"]
        assert next(t["start_date"] for t in after["tasks"] if t["id"] == active_task.id) == SECOND.isoformat()
    async with db_session_factory() as read:
        assert (await TeamService(read).get_workload(finished.id)).allocated_hours == 0
        audits = (await read.scalars(select(CommandAudit).where(CommandAudit.action == "iteration_closed"))).all()
        assert len(audits) == 1 and audits[0].principal_id and audits[0].details["released_hours"] == 68
        assert await read.scalar(select(PlanningState.revision)) == 1
        assert (await read.get(type(ongoing), ongoing.id)).availability_percent == 100
        assert audits[0].details == {"iteration_id": finished.iteration_id, "closed_on": str(SECOND),
                                     "planned_end_date": "2027-01-15", "released_hours": 68}
        assert (await read.execute(select(TaskStatusLog.task_id, TaskStatusLog.from_status, TaskStatusLog.to_status,
                                          TaskStatusLog.changed_at, TaskStatusLog.reason))).one() == (
            leaves[0].id, "resolved", "closed", instant, "Review accepted")
        baselines = (await read.scalars(select(TaskScheduleBaseline).order_by(TaskScheduleBaseline.task_id))).all()
        assert [(row.task_id, row.revision, row.start_date, row.end_date, row.reason) for row in baselines] == [
            (leaf.id, 1, FIRST, THIRD, "Committed plan") for leaf in sorted(leaves, key=lambda leaf: leaf.id)]
        for leaf in leaves:
            stored = await read.get(Task, leaf.id)
            assert (stored.version, stored.baseline_start_date, stored.baseline_end_date,
                    stored.actual_start_date, stored.actual_end_date) == (leaf.version, FIRST, THIRD, FIRST, FIRST)


@database_engines
@pytest.mark.parametrize("state", ["planned", "active", "resolved", "postponed"])
async def test_remaining_leaf_blocks_close_and_plan_names_its_state(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, state
):
    db = db_session
    await managed(db, db_session_factory, monkeypatch)
    _, projects, (member, _) = await shared_person(db, profile_factory, team_member_factory)
    db.add(Task(title="Remaining work", status=state, project_id=projects[0].id, iteration_id=member.iteration_id,
                is_optional=True))
    await db.commit()
    manager = await human(db, {projects[0].id: "manager"})
    async with manager() as api:
        status = await readiness(api, member.iteration_id)
        assert status["blocking_tasks"] == {state: 1}
        response = await api.post(f"/api/iterations/{member.iteration_id}/close", headers={
            "X-Expected-Revisions": json.dumps({member.iteration_id: status["revision"]})})
        assert response.status_code == 409 and response.json()["detail"]["code"] == "iteration_unfinished"
        assert await readiness(api, member.iteration_id) == status


@pytest.mark.parametrize("incremental", [False, True])
async def test_terminal_dates_do_not_take_the_next_slot_in_an_open_iteration(
    db_session, profile_factory, team_member_factory, incremental
):
    from app.services.scheduler_service import IncrementalScheduler, SchedulerService

    _, projects, (member, _) = await shared_person(db_session, profile_factory, team_member_factory)
    common = dict(iteration_id=member.iteration_id, project_id=projects[0].id, assignee_id=member.id, effort_hours=8)
    closed = Task(**common, title="Accepted", status="closed", start_date=SECOND, end_date=SECOND)
    canceled = Task(**common, title="Withdrawn", status="planned", canceled_at=work_metrics.utc_now(),
                    start_date=THIRD, end_date=THIRD)
    upcoming = Task(**common, title="Next activity", status="planned")
    db_session.add_all([closed, canceled, upcoming])
    await db_session.commit()
    assert (await TeamService(db_session).get_workload(member.id)).allocated_hours == 8

    scheduler = SchedulerService(db_session)
    if incremental:
        await IncrementalScheduler(scheduler)._reschedule_subset(member.iteration_id, {upcoming.id})
    else:
        await scheduler.schedule_iteration(member.iteration_id)
    assert upcoming.start_date == upcoming.end_date == SECOND
    assert closed.start_date == closed.end_date == SECOND
    assert canceled.start_date == canceled.end_date == THIRD


@pytest.mark.parametrize("incremental", [False, True])
async def test_scheduling_sees_a_close_committed_after_the_iteration_was_loaded(
    db_session, profile_factory, team_member_factory, incremental
):
    from sqlalchemy import update

    from app.commands import PlanningConflict
    from app.models.iteration import Iteration
    from app.services.iteration_service import IterationService
    from app.services.scheduler_service import IncrementalScheduler, SchedulerService

    _, projects, (member, _) = await shared_person(db_session, profile_factory, team_member_factory)
    upcoming = Task(title="Next activity", status="planned", iteration_id=member.iteration_id,
                    project_id=projects[0].id, assignee_id=member.id, effort_hours=8)
    db_session.add(upcoming)
    await db_session.commit()
    loaded = await IterationService(db_session).get_by_id(member.iteration_id)
    # Another transaction closes the iteration; this session still holds the open copy.
    await db_session.execute(update(Iteration).where(Iteration.id == member.iteration_id)
                             .values(closed_on=SECOND).execution_options(synchronize_session=False))
    assert loaded.closed_on is None

    scheduler = SchedulerService(db_session)
    if incremental:
        result = await IncrementalScheduler(scheduler)._reschedule_subset(member.iteration_id, {upcoming.id})
        assert result.rescheduled_count == 0 and upcoming.start_date is None
    else:
        with pytest.raises(PlanningConflict) as conflict:
            await scheduler.schedule_iteration(member.iteration_id)
        assert conflict.value.code == "iteration_closed"


async def test_agent_routing_ignores_closed_work_and_closed_capacity(db_session, profile_factory, team_member_factory):
    from app.models.iteration import Iteration
    from app.services.agent_routing_service import AgentRoutingService

    _, projects, (member, _) = await shared_person(db_session, profile_factory, team_member_factory)
    common = dict(iteration_id=member.iteration_id, project_id=projects[0].id, assignee_id=member.id)
    db_session.add_all([
        Task(**common, title="Accepted", status="closed", effort_days=3),
        Task(**common, title="Withdrawn", status="planned", canceled_at=work_metrics.utc_now(), effort_days=4),
        Task(**common, title="Waiting", status="postponed", effort_days=5),
        Task(**common, title="Under review", status="resolved", effort_days=1),
    ])
    candidate = Task(**common, title="Next activity", status="planned", effort_days=1)
    db_session.add(candidate)
    await db_session.commit()

    async def capacity():
        iteration = await db_session.get(Iteration, member.iteration_id)
        await db_session.refresh(iteration, ["calendar", "project"])
        members = await TeamService(db_session).get_by_iteration(member.iteration_id)
        return (await AgentRoutingService(db_session)._capacity_inputs(
            task=candidate, iteration=iteration, members=members))[member.id]

    open_row = await capacity()
    # Only the work awaiting review is committed; the closed, canceled and postponed leaves hold nothing.
    assert (open_row["committed_effort_days"], open_row["available_capacity_days"]) == (1, 10)
    iteration = await db_session.get(Iteration, member.iteration_id)
    iteration.closed_on = THIRD
    await db_session.commit()
    closed_row = await capacity()
    assert (closed_row["committed_effort_days"], closed_row["available_capacity_days"]) == (1, 2)


async def close_as_operator(iteration_id, *, closure=False):
    async with operator() as api:
        status = await readiness(api, iteration_id)
        response = await api.post(f"/api/iterations/{iteration_id}/close", headers={
            "X-Expected-Revisions": json.dumps({iteration_id: status["revision"]})})
        assert response.status_code == 200, response.text
        return response.json() if closure else response.json()["released_hours"]


# Released hours of one capacity row in a 2027-01-04..2027-01-15 iteration (8-hour weekdays): the
# working hours from the closing date to the planned end, times the row's effective percentage.
@database_engines
@pytest.mark.parametrize(("today", "percent", "adjusted", "expected"), [
    pytest.param(datetime(2027, 1, 5, 12, tzinfo=UTC), 100, None, 72.0, id="full-row-nine-days-left"),
    pytest.param(datetime(2027, 1, 5, 12, tzinfo=UTC), 50, None, 36.0, id="half-row-nine-days-left"),
    pytest.param(datetime(2027, 1, 5, 12, tzinfo=UTC), 0, None, 0.0, id="row-at-zero"),
    pytest.param(datetime(2027, 1, 5, 12, tzinfo=UTC), 100, 0, 0.0, id="row-adjusted-to-zero-on-remaining-days"),
    pytest.param(datetime(2027, 1, 18, 12, tzinfo=UTC), 100, None, 0.0, id="close-after-end-date"),
])
async def test_released_hours_count_remaining_dates_of_rows_above_zero(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, today, percent, adjusted, expected
):
    db = db_session
    await managed(db, db_session_factory, monkeypatch)
    monkeypatch.setattr(work_metrics, "utc_now", lambda: today)
    _, projects, (row, _) = await shared_person(db, profile_factory, team_member_factory)
    row.availability_percent = percent
    db.add(Task(title="Accepted", status="closed", iteration_id=row.iteration_id, project_id=projects[0].id,
                assignee_id=row.id, effort_hours=8))
    if adjusted is not None:
        db.add(TeamMemberCapacityAdjustment(team_member_id=row.id, start_date=SECOND, end_date=date(2027, 1, 15),
            availability_percent=adjusted, base_availability_percent=percent, reason="Moved", group_token="b" * 36))
    await db.commit()
    closure = await close_as_operator(row.iteration_id, closure=True)
    assert closure["released_hours"] == expected
    assert [item["hours"] for item in closure["released_hours_by_row"]] == [expected]


@database_engines
async def test_closure_read_lists_released_hours_per_row_adding_up_to_the_total(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch
):
    db = db_session
    await managed(db, db_session_factory, monkeypatch)
    _, projects, (row, _) = await shared_person(db, profile_factory, team_member_factory)
    iteration = await db.get(Iteration, row.iteration_id)
    row.name = "Argon (Pi)"
    helper = await team_member_factory(profile=await profile_factory(display_name="Boron"), iteration=iteration,
                                       name="Boron", availability_percent=50, operational_utilization=0)
    idle = await team_member_factory(profile=await profile_factory(display_name="Carbon"), iteration=iteration,
                                     name="Carbon", availability_percent=100, operational_utilization=0)
    db.add(Task(title="Accepted", status="closed", iteration_id=row.iteration_id, project_id=projects[0].id,
                assignee_id=row.id, effort_hours=8))
    # Argon is at 25% on 2027-01-06 and 2027-01-07; Carbon is moved off every remaining date.
    db.add_all([
        TeamMemberCapacityAdjustment(team_member_id=row.id, start_date=THIRD, end_date=date(2027, 1, 7),
            availability_percent=25, base_availability_percent=100, reason="Shared", group_token="f" * 36),
        TeamMemberCapacityAdjustment(team_member_id=idle.id, start_date=SECOND, end_date=date(2027, 1, 15),
            availability_percent=0, base_availability_percent=100, reason="Moved", group_token="g" * 36),
    ])
    await db.commit()
    ids = {"Argon (Pi)": row.id, "Boron": helper.id, "Carbon": idle.id}
    iteration_id = row.iteration_id
    viewer = await human(db, {projects[0].id: "viewer"}, workspace_member=False)

    closure = await close_as_operator(iteration_id, closure=True)
    # Nine working days from 2027-01-05: Argon 7 x 8 + 2 x 2 hours, Boron 9 x 4 hours, Carbon none.
    assert closure["released_hours_by_row"] == [
        {"team_member_id": ids["Argon (Pi)"], "row_name": "Argon (Pi)", "hours": 60.0},
        {"team_member_id": ids["Boron"], "row_name": "Boron", "hours": 36.0},
        {"team_member_id": ids["Carbon"], "row_name": "Carbon", "hours": 0.0},
    ]
    assert closure["released_hours"] == 96.0 == sum(item["hours"] for item in closure["released_hours_by_row"])
    async with operator() as api:
        assert await readiness(api, iteration_id) == closure
    async with viewer() as api:
        assert await readiness(api, iteration_id) == {**closure, "can_manage": False}

    # The breakdown is computed on read; the recorded total stays as it was at the close.
    async with db_session_factory() as write:
        (await write.get(type(row), helper.id)).availability_percent = 100
        await write.commit()
    async with operator() as api:
        later = await readiness(api, iteration_id)
    assert later["released_hours"] == 96.0
    assert [item["hours"] for item in later["released_hours_by_row"]] == [60.0, 72.0, 0.0]


async def overallocation(api, iteration_id):
    body = await preview(api, iteration_id)
    return next(item for item in body["schedule_result"]["capacity_issues"]
                if item["code"] == "shared_capacity_overallocated")


@database_engines
async def test_overallocation_offers_closing_an_iteration_whose_work_is_all_terminal(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch
):
    from app.services.language_service import schedule_next_step_message

    db = db_session
    await managed(db, db_session_factory, monkeypatch)
    _, projects, (finished, ongoing) = await shared_person(db, profile_factory, team_member_factory)
    db.add_all([
        Task(title="Accepted", status="closed", iteration_id=finished.iteration_id, project_id=projects[0].id,
             assignee_id=finished.id, effort_hours=8),
        Task(title="Withdrawn", status="planned", canceled_at=work_metrics.utc_now(), iteration_id=finished.iteration_id,
             project_id=projects[0].id),
        Task(title="Next activity", status="planned", iteration_id=ongoing.iteration_id, project_id=projects[1].id,
             assignee_id=ongoing.id, effort_hours=8),
    ])
    await db.commit()
    # A manager of the ongoing project who only reads the finished one sees it named closable, not closable by them.
    reader = await human(db, {projects[0].id: "viewer", projects[1].id: "manager"})
    async with operator() as api:
        issue = await overallocation(api, ongoing.iteration_id)
        revision = (await readiness(api, finished.iteration_id))["revision"]
    rows = {row["iteration_id"]: row for row in issue["iterations"]}
    assert rows[ongoing.iteration_id]["closable"] is False and "revision" not in rows[ongoing.iteration_id]
    assert (rows[finished.iteration_id]["closable"], rows[finished.iteration_id]["revision"],
            rows[finished.iteration_id]["can_close"]) == (True, revision, True)
    assert issue["message"].startswith("All work in Pi January is finished: close it to release the capacity")
    english, russian = (schedule_next_step_message(
        language, refused=True, may_edit=True, may_schedule=True, blockers=[issue]) for language in ("en", "ru"))
    assert "All work is finished in Pi January: close it to release the capacity." in english
    assert "Вся работа завершена в итерациях: Pi January; закройте их" in russian
    async with reader() as api:
        issue = await overallocation(api, ongoing.iteration_id)
    assert next(row for row in issue["iterations"] if row["iteration_id"] == finished.iteration_id)["can_close"] is False

    # Closing it as offered clears the conflict.
    assert await close_as_operator(finished.iteration_id) == 72.0
    async with operator() as api:
        after = await preview(api, ongoing.iteration_id)
    assert not after["schedule_result"]["capacity_issues"]


@database_engines
async def test_finished_iteration_is_not_offered_when_every_conflict_date_has_passed(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch
):
    db = db_session
    await managed(db, db_session_factory, monkeypatch)
    # Both iterations ended on 2027-01-15: a close today would release nothing on the conflict dates.
    monkeypatch.setattr(work_metrics, "utc_now", lambda: datetime(2027, 1, 18, 12, tzinfo=UTC))
    _, projects, (finished, ongoing) = await shared_person(db, profile_factory, team_member_factory)
    db.add_all([
        Task(title="Accepted", status="closed", iteration_id=finished.iteration_id, project_id=projects[0].id,
             assignee_id=finished.id, effort_hours=8),
        Task(title="Next activity", status="planned", iteration_id=ongoing.iteration_id, project_id=projects[1].id,
             assignee_id=ongoing.id, effort_hours=8),
    ])
    await db.commit()
    async with operator() as api:
        issue = await overallocation(api, ongoing.iteration_id)
    assert issue["date_ranges"][-1]["end_date"] < "2027-01-18"
    assert not any(row["closable"] for row in issue["iterations"])
    assert issue["message"] == "Reduce overlapping allocations or change the plan dates before committing."


@database_engines
@pytest.mark.parametrize("remaining",["planned", "active", "resolved", "postponed", None])
async def test_iteration_with_open_or_no_work_is_never_offered_for_closing(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, remaining
):
    db = db_session
    await managed(db, db_session_factory, monkeypatch)
    _, projects, (other, ongoing) = await shared_person(db, profile_factory, team_member_factory)
    if remaining is not None:
        db.add_all([Task(title="Accepted", status="closed", iteration_id=other.iteration_id, project_id=projects[0].id),
                    Task(title="Remaining", status=remaining, iteration_id=other.iteration_id, project_id=projects[0].id)])
    await db.commit()
    async with operator() as api:
        issue = await overallocation(api, ongoing.iteration_id)
    assert not any(row["closable"] for row in issue["iterations"])
    assert all("revision" not in row and "can_close" not in row for row in issue["iterations"])
    assert issue["message"] == "Reduce overlapping allocations or change the plan dates before committing."


async def iteration_read(api, iteration_id):
    response = await api.get(f"/api/iterations/{iteration_id}")
    assert response.status_code == 200, response.text
    return response.json()


@database_engines
async def test_iteration_read_and_planning_readiness_report_the_same_released_hours(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch
):
    db = db_session
    await managed(db, db_session_factory, monkeypatch)
    _, projects, (row, _) = await shared_person(db, profile_factory, team_member_factory)
    db.add(Task(title="Accepted", status="closed", iteration_id=row.iteration_id, project_id=projects[0].id,
                assignee_id=row.id, effort_hours=8))
    await db.commit()
    iteration_id = row.iteration_id
    async with operator() as api:
        open_read = await iteration_read(api, iteration_id)
    assert (open_read["closed_on"], open_read["released_hours"]) == (None, None)

    closure = await close_as_operator(iteration_id, closure=True)
    async with operator() as api:
        closed_read = await iteration_read(api, iteration_id)
        ready = await readiness(api, iteration_id)
    assert closed_read["closed_on"] is not None
    assert closed_read["released_hours"] == closure["released_hours"] == ready["released_hours"] == 72.0


@database_engines
async def test_missing_released_hours_on_a_closed_iteration_reads_as_unknown_in_both_reads(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch
):
    db = db_session
    await managed(db, db_session_factory, monkeypatch)
    _, projects, (row, _) = await shared_person(db, profile_factory, team_member_factory)
    db.add(Task(title="Accepted", status="closed", iteration_id=row.iteration_id, project_id=projects[0].id,
                assignee_id=row.id, effort_hours=8))
    await db.commit()
    iteration_id = row.iteration_id
    await close_as_operator(iteration_id)
    async with db_session_factory() as write:
        (await write.get(Iteration, iteration_id)).released_hours = None
        await write.commit()
    async with operator() as api:
        closed_read = await iteration_read(api, iteration_id)
        ready = await readiness(api, iteration_id)
    assert closed_read["closed_on"] is not None
    assert closed_read["released_hours"] is None
    assert ready["released_hours"] is None
    assert ready["closed_on"] == closed_read["closed_on"]
