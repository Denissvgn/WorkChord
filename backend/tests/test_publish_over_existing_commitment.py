"""Publishing a schedule over saved commitments that already exceed a shared person's capacity.

A publish may proceed when the only overflow predates it and the publish adds nothing to it; overflow
the publish adds is refused with the person, days, iterations and tasks named. The preview reports the
same outcome, and "today" is the iteration's working date in its project's timezone.
"""

import json
from datetime import UTC, datetime

import httpx
import pytest
from sqlalchemy import select

from app.config import get_settings
from app.main import app
from app.models.identity import ProjectMembership, WorkspaceMembership
from app.models.task import Task
from app.services.agent_service import hash_api_key
from app.services.identity_service import IdentityService
from app.services import work_metrics
from tests.test_capacity_adjustments import FIRST, SECOND, THIRD, shared_person
from tests.test_iteration_date_move import managed, operator
from tests.test_review_provenance import database_engines
from tests.test_team_pm_dispatch import db_session_factory as db_session_factory  # noqa: F401

COMMITMENT_CODES = {"committed_capacity_exceeded", "committed_capacity_preexisting"}


@pytest.fixture(autouse=True)
def restore_settings():
    yield
    get_settings.cache_clear()


async def shared_half_rows(db, profile_factory, team_member_factory, timezone="UTC"):
    """One person at 50% in two projects' iterations: 4 productive hours a day in each, 8 together."""
    profile, projects, rows = await shared_person(db, profile_factory, team_member_factory)
    for project in projects:
        project.timezone = timezone
    for row in rows:
        row.availability_percent = 50
    return profile, projects, rows


def committed(row, project, title, day, hours, status="active"):
    """Work already published for ``day``: its saved baseline holds ``hours`` of the person's day."""
    return Task(title=title, iteration_id=row.iteration_id, project_id=project.id, assignee_id=row.id,
                status=status, effort_hours=hours, start_date=day, end_date=day,
                baseline_start_date=day, baseline_end_date=day, baseline_revision=1)


def new_work(row, project, hours):
    return Task(title="Small fix", iteration_id=row.iteration_id, project_id=project.id, assignee_id=row.id,
                status="planned", effort_hours=hours)


async def preview(api, iteration_id):
    response = await api.post(f"/api/iterations/{iteration_id}/schedule/preview", json={})
    assert response.status_code == 200, response.text
    return response.json()


async def publish(api, iteration_id, body):
    return await api.post(f"/api/iterations/{iteration_id}/schedule",
                          json={"expected_revision": body["input_revision"],
                                "expected_planning_revision": body["input_planning_revision"]})


def commitment_issues(issues):
    return [issue for issue in issues if issue["code"] in COMMITMENT_CODES]


@database_engines
async def test_publish_proceeds_over_todays_overflow_it_does_not_add_to(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch
):
    db = db_session
    await managed(db, db_session_factory, monkeypatch)
    monkeypatch.setattr(work_metrics, "utc_now", lambda: datetime(2027, 1, 4, 12, tzinfo=UTC))
    _, projects, (other, current) = await shared_half_rows(db, profile_factory, team_member_factory)
    # Today already holds 10 + 2 committed hours against 8 productive ones.
    fix = new_work(current, projects[1], 2)
    db.add_all([committed(other, projects[0], "Committed analysis", FIRST, 10),
                committed(current, projects[1], "Running review", FIRST, 2), fix])
    await db.commit()

    async with operator() as api:
        body = await preview(api, current.iteration_id)
        result = body["schedule_result"]
        [advisory] = commitment_issues(result["capacity_issues"])
        assert advisory["code"] == "committed_capacity_preexisting"
        assert advisory["dates"] == [FIRST.isoformat()] and advisory["profile_name"] == "Argon"
        assert {task["title"] for task in advisory["tasks"]} == {"Committed analysis", "Running review"}
        assert "can be published" in advisory["message"]
        assert next(task for task in body["tasks"] if task["id"] == fix.id)["start_date"] == SECOND.isoformat()

        response = await publish(api, current.iteration_id, body)
    assert response.status_code == 200, response.text
    assert response.json()["success"]
    assert commitment_issues(response.json()["capacity_issues"]) == [advisory]
    async with db_session_factory() as read:
        saved = await read.get(Task, fix.id)
        assert (saved.baseline_revision, saved.baseline_start_date, saved.baseline_end_date) == (1, SECOND, SECOND)


@database_engines
@pytest.mark.parametrize("timezone, other_hours, refused", [
    # At 23:30 UTC on Monday it is still Monday in UTC: the new work takes Monday, which is free.
    ("UTC", 10, False),
    # In Tokyo it is already Tuesday: the new work lands on the day that is already over capacity.
    ("Asia/Tokyo", 10, True),
    # Tuesday fits before the publish (6 of 8 hours) and would not after it (10 of 8).
    ("Asia/Tokyo", 6, True),
])
async def test_overflow_the_publish_adds_is_refused_with_its_cause_and_previewed_alike(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, timezone, other_hours, refused
):
    db = db_session
    await managed(db, db_session_factory, monkeypatch)
    monkeypatch.setattr(work_metrics, "utc_now", lambda: datetime(2027, 1, 4, 23, 30, tzinfo=UTC))
    _, projects, (other, current) = await shared_half_rows(db, profile_factory, team_member_factory, timezone)
    fix = new_work(current, projects[1], 4)
    db.add_all([committed(other, projects[0], "Committed analysis", SECOND, other_hours), fix])
    await db.commit()

    async with operator() as api:
        body = await preview(api, current.iteration_id)
        previewed = commitment_issues(body["schedule_result"]["capacity_issues"])
        response = await publish(api, current.iteration_id, body)

    if not refused:
        assert response.status_code == 200, response.text
        assert [issue["code"] for issue in previewed] == ["committed_capacity_preexisting"]
        assert previewed[0]["dates"] == [SECOND.isoformat()]
        assert commitment_issues(response.json()["capacity_issues"]) == previewed
        return

    assert response.status_code == 409, response.text
    detail = response.json()["detail"]
    assert detail["code"] == "committed_capacity_exceeded"
    [issue] = commitment_issues(detail["capacity_issues"])
    # The preview names the same refusal the publish gives.
    assert previewed == [issue]
    assert issue["dates"] == [SECOND.isoformat()]
    assert issue["profile_name"] == "Argon"
    assert issue["date_ranges"] == [{"start_date": SECOND.isoformat(), "end_date": SECOND.isoformat()}]
    assert {row["name"] for row in issue["iterations"]} == {"Pi January", "Library January"}
    assert not any(row["closable"] for row in issue["iterations"])
    assert [(task["title"], task["baseline_start_date"]) for task in issue["tasks"]] == [
        ("Committed analysis", SECOND.isoformat()), ("Small fix", SECOND.isoformat())]
    message = issue["message"]
    assert message.startswith("This schedule adds work where Argon's saved commitments exceed productive capacity: 2027-01-05.")
    assert "Committed analysis (Pi January); Small fix (Library January)" in message
    assert "rebaseline reason" in message and "raise this person's availability" in message
    async with db_session_factory() as read:
        saved = await read.get(Task, fix.id)
        assert (saved.baseline_revision, saved.baseline_start_date) == (0, None)
        assert await read.scalar(select(Task.baseline_revision).where(Task.title == "Committed analysis")) == 1


@database_engines
async def test_reading_the_overflow_names_its_cause_without_refusing_status_changes(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch
):
    from app.services.capacity_service import CapacityService
    from app.services.iteration_service import IterationService
    from app.services.task_status_service import auto_schedule_blockers
    from app.services.team_service import TeamService

    db = db_session
    await managed(db, db_session_factory, monkeypatch)
    monkeypatch.setattr(work_metrics, "utc_now", lambda: datetime(2027, 1, 4, 12, tzinfo=UTC))
    _, projects, (other, current) = await shared_half_rows(db, profile_factory, team_member_factory)
    db.add(committed(other, projects[0], "Committed analysis", FIRST, 10))
    await db.commit()
    async with db_session_factory() as read:
        iteration = await IterationService(read).get_by_id(current.iteration_id)
        members = await TeamService(read).get_by_iteration(iteration.id)
        [issue] = commitment_issues(await CapacityService(read).schedule_issues(iteration, members))
        assert issue["code"] == "committed_capacity_exceeded" and issue["dates"] == [FIRST.isoformat()]
        assert issue["message"].startswith("Argon's saved commitments exceed productive capacity on 2027-01-04.")
        assert issue["message"].endswith("A schedule that adds no work on those days can still be published.")
        state = await auto_schedule_blockers(read, iteration.id)
        assert (state.read, state.blockers, state.over_capacity) == (True, [], True)


@database_engines
@pytest.mark.parametrize("timezone, other_hours, code", [
    ("UTC", 10, "committed_capacity_preexisting"),
    ("Asia/Tokyo", 10, "committed_capacity_exceeded"),
])
async def test_agent_schedule_preview_reports_the_commitment_check_the_person_preview_does(
    db_session, db_session_factory, profile_factory, team_member_factory, actor_factory, monkeypatch,
    timezone, other_hours, code
):
    db = db_session
    await managed(db, db_session_factory, monkeypatch)
    monkeypatch.setattr(work_metrics, "utc_now", lambda: datetime(2027, 1, 4, 23, 30, tzinfo=UTC))
    _, projects, (other, current) = await shared_half_rows(db, profile_factory, team_member_factory, timezone)
    pm = await actor_factory(role="pm", scopes=json.dumps(["planning:write", "planning:read"]),
                             api_key_hash=hash_api_key("agent-preview-pm"))
    identity = await IdentityService(db).actor_context(pm)
    db.add(WorkspaceMembership(principal_id=identity.principal_id, role="member"))
    db.add_all([ProjectMembership(project_id=project.id, principal_id=identity.principal_id, role="manager")
                for project in projects])
    db.add_all([committed(other, projects[0], "Committed analysis", SECOND, other_hours),
                new_work(current, projects[1], 4)])
    await db.commit()
    iteration_id = current.iteration_id

    async with operator() as api:
        previewed = commitment_issues((await preview(api, iteration_id))["schedule_result"]["capacity_issues"])
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001") as agent:
        response = await agent.post(
            f"/api/agent/planning/iterations/{iteration_id}/schedule/preview",
            headers={"X-Agent-API-Key": "agent-preview-pm", "Idempotency-Key": "commitment-preview",
                     "X-Correlation-ID": "commitment-preview", "X-Agent-Rationale": "Preview the commitment check"})
    assert response.status_code == 200, response.text
    result = response.json()["result"]
    assert [issue["code"] for issue in previewed] == [code]
    assert commitment_issues(result["capacity_issues"]) == previewed
    assert result["preview"] is True and result["input_digest"]


async def checked_commitment_issues(db_session_factory, iteration_id):
    from app.services.capacity_service import CapacityService
    from app.services.iteration_service import IterationService
    from app.services.team_service import TeamService

    async with db_session_factory() as read:
        iteration = await IterationService(read).get_by_id(iteration_id)
        members = await TeamService(read).get_by_iteration(iteration.id)
        return commitment_issues(await CapacityService(read).schedule_issues(iteration, members))


@database_engines
async def test_an_ended_iteration_never_rechecks_its_past_days(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch
):
    db = db_session
    await managed(db, db_session_factory, monkeypatch)
    # The iteration ended on Friday 2027-01-15; the publish comes the Monday after.
    monkeypatch.setattr(work_metrics, "utc_now", lambda: datetime(2027, 1, 18, 12, tzinfo=UTC))
    _, projects, (other, current) = await shared_half_rows(db, profile_factory, team_member_factory)
    db.add_all([committed(other, projects[0], "Committed analysis", FIRST, 10),
                committed(current, projects[1], "Running review", FIRST, 2)])
    await db.commit()

    assert await checked_commitment_issues(db_session_factory, current.iteration_id) == []
    async with operator() as api:
        body = await preview(api, current.iteration_id)
        assert commitment_issues(body["schedule_result"]["capacity_issues"]) == []
        response = await publish(api, current.iteration_id, body)
    assert response.status_code == 200, response.text
    assert commitment_issues(response.json()["capacity_issues"]) == []


@database_engines
@pytest.mark.parametrize("now, expected", [
    # Running: Tuesday's check starts on Tuesday, so Monday's overflow is no longer checked.
    (datetime(2027, 1, 5, 12, tzinfo=UTC), [THIRD]),
    # Not started yet: every day from the iteration's start is checked.
    (datetime(2026, 12, 30, 12, tzinfo=UTC), [FIRST, THIRD]),
])
async def test_running_and_future_iterations_check_from_today_or_their_start(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, now, expected
):
    db = db_session
    await managed(db, db_session_factory, monkeypatch)
    monkeypatch.setattr(work_metrics, "utc_now", lambda: now)
    _, projects, (other, current) = await shared_half_rows(db, profile_factory, team_member_factory)
    db.add_all([committed(other, projects[0], "Monday analysis", FIRST, 10),
                committed(other, projects[0], "Wednesday analysis", THIRD, 10)])
    await db.commit()

    [issue] = await checked_commitment_issues(db_session_factory, current.iteration_id)
    assert issue["code"] == "committed_capacity_exceeded"
    assert issue["dates"] == [day.isoformat() for day in expected]
