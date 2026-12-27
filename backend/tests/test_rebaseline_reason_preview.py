"""A schedule preview that carries a rebaseline reason names the commitment findings the apply would give.

The person of most plans works half days in two projects' iterations: 4 productive hours a day in each,
8 together. "Today" is Monday 2027-01-04. Work already committed for Monday moves to Tuesday, because new
work with a higher priority takes Monday; whether that is refused depends on the reason and on the day it
moves to.
"""

import asyncio
import json
import logging
from collections import namedtuple
from datetime import UTC, date, datetime, timedelta

import httpx
import pytest
from sqlalchemy import func, select

from app import mcp_server
from app.authority import Authority
from app.commands import command_transaction
from app.config import get_settings
from app.database import Base
from app.main import app
from app.models.agent import AgentTaskAssignment
from app.models.capacity import PlanningState
from app.models.identity import ProjectMembership, WorkspaceMembership
from app.models.iteration import Iteration
from app.models.recovery import TaskScheduleBaseline
from app.models.task import Task, TaskDependency
from app.models.team_member import TeamMemberCapacityAdjustment
from app.services import work_metrics
from app.services.agent_service import hash_api_key
from app.services.capacity_service import CapacityService
from app.services.identity_service import IdentityService
from app.services.scheduler_service import SchedulerService
from tests.test_capacity_adjustments import FIRST, SECOND, THIRD, shared_person
from tests.test_iteration_date_move import ADMIN, managed
from tests.test_publish_over_existing_commitment import commitment_issues, committed, new_work
from tests.test_review_provenance import database_engines
from tests.test_team_pm_dispatch import db_session_factory as db_session_factory  # noqa: F401

REASON = "Customer moved the launch"
FRIDAY = FIRST + timedelta(days=4)
EXCEEDED, PREEXISTING = "committed_capacity_exceeded", "committed_capacity_preexisting"
CALLER = "rebaseline-caller-key"
OPERATOR = {"X-Admin-API-Key": ADMIN}
AGENT = {"X-Agent-API-Key": CALLER}

Plan = namedtuple("Plan", "projects other current")


@pytest.fixture(autouse=True)
def fixed_working_date(monkeypatch):
    monkeypatch.setattr(work_metrics, "utc_now", lambda: datetime(2027, 1, 4, 12, tzinfo=UTC))
    yield
    get_settings.cache_clear()


def planned(row, project, title, hours, *, priority=1):
    task = new_work(row, project, hours)
    task.title, task.priority = title, priority
    return task


def moving(row, project, title="Own", day=FIRST):
    """Planned work committed for ``day`` that gives way to work with a higher priority."""
    task = committed(row, project, title, day, 4, "planned")
    task.priority = 5
    return task


async def half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory, percent=50):
    await managed(db, db_session_factory, monkeypatch)
    _, projects, (other, current) = await shared_person(db, profile_factory, team_member_factory)
    other.availability_percent = current.availability_percent = percent
    return Plan(projects, other, current)


def moving_plan(plan, tuesday=0):
    """Own work moves from Monday to Tuesday; the other iteration fills Monday and ``tuesday`` hours of Tuesday."""
    rows = [moving(plan.current, plan.projects[1]), planned(plan.current, plan.projects[1], "New", 4),
            committed(plan.other, plan.projects[0], "Elsewhere", FIRST, 4)]
    if tuesday:
        rows.append(committed(plan.other, plan.projects[0], "Elsewhere on Tuesday", SECOND, tuesday))
    return rows


async def join(db, actor_factory, memberships):
    """An agent that plans, with the given role in each project; ``AGENT`` holds its key."""
    actor = await actor_factory(role="pm", api_key_hash=hash_api_key(CALLER), scopes=json.dumps(
        ["planning:write", "planning:read", "tasks:write", "tasks:read"]))
    identity = await IdentityService(db).actor_context(actor)
    db.add(WorkspaceMembership(principal_id=identity.principal_id, role="member"))
    db.add_all([ProjectMembership(project_id=project.id, principal_id=identity.principal_id, role=role)
                for project, role in memberships])


def client(headers=OPERATOR):
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app, raise_app_exceptions=False),
                             base_url="http://localhost:8001", headers=headers)


async def revisions(db_session_factory, iteration_id):
    async with db_session_factory() as db:
        return {"expected_revision": await db.scalar(select(Iteration.revision).where(Iteration.id == iteration_id)),
                "expected_planning_revision": await db.scalar(
                    select(PlanningState.revision).where(PlanningState.id == 1)) or 0}


async def ask(db_session_factory, iteration_id, *, headers=OPERATOR, **body):
    """The preview and then the apply of one plan at its current revisions."""
    body = {**await revisions(db_session_factory, iteration_id), **body}
    async with client(headers) as api:
        preview = await api.post(f"/api/iterations/{iteration_id}/schedule/preview", json=body)
        return preview, await api.post(f"/api/iterations/{iteration_id}/schedule", json=body)


def named(issues):
    """Which tasks hold which days, for each commitment finding."""
    return [(issue["code"], issue["dates"], [task["title"] for task in issue["tasks"]])
            for issue in commitment_issues(issues)]


def agreed(preview, apply):
    """The commitment findings both name, after comparing them as whole objects."""
    assert preview.status_code == 200, preview.text
    found = commitment_issues(preview.json()["schedule_result"]["capacity_issues"])
    if apply.status_code == 200:
        assert commitment_issues(apply.json()["capacity_issues"]) == found
        assert not [issue for issue in found if issue["code"] == EXCEEDED]
    else:
        detail = apply.json()["detail"]
        assert (apply.status_code, detail["code"]) == (409, EXCEEDED), apply.text
        # A refusal names what refuses it and no advisory finding.
        assert detail["capacity_issues"] == [issue for issue in found if issue["code"] == EXCEEDED]
    return named(found)


async def baselines(db_session_factory):
    """Each task's commitment, and the number of saved baselines."""
    async with db_session_factory() as db:
        rows = await db.execute(select(Task.title, Task.baseline_revision, Task.baseline_start_date))
        return ({title: (revision, day) for title, revision, day in rows},
                await db.scalar(select(func.count()).select_from(TaskScheduleBaseline)))


async def introduce(iteration_id, headers=OPERATOR):
    """One read by the caller: the first request of an identity records it, later ones do not."""
    async with client(headers) as api:
        assert (await api.get(f"/api/iterations/{iteration_id}/gantt")).status_code == 200


async def database_rows(db_session_factory):
    """Every row of every table, without the caller's own last-seen time."""
    content = {}
    async with db_session_factory() as db:
        for table in Base.metadata.sorted_tables:
            columns = [column for column in table.c if column.name != "last_seen_at"]
            content[table.name] = sorted(repr(tuple(row)) for row in await db.execute(select(*columns)))
    return content


# ---------------------------------------------------------------- which findings remain
@database_engines
@pytest.mark.parametrize("body", [{}, {"rebaseline_reason": None}, {"rebaseline_reason": REASON}],
                         ids=["omitted", "null", "reason"])
@pytest.mark.parametrize("lent", [False, True], ids=["half-day-row", "zero-row-with-lent-dates"])
async def test_a_reason_releases_the_days_own_commitments_leave(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, body, lent
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    if lent:
        plan.current.availability_percent = 0
        db.add(TeamMemberCapacityAdjustment(
            team_member_id=plan.current.id, start_date=FIRST, end_date=THIRD, availability_percent=50,
            base_availability_percent=0, reason="Lent for three days", group_token="e" * 36))
    db.add_all(moving_plan(plan))
    await db.commit()
    before = await baselines(db_session_factory)

    findings = agreed(*await ask(db_session_factory, plan.current.iteration_id, **body))

    after = await baselines(db_session_factory)
    if not body.get("rebaseline_reason"):
        assert findings == [(EXCEEDED, [str(FIRST)], ["Own", "New", "Elsewhere"])]
        assert after == before
        return
    assert findings == []
    # Only this iteration's two tasks were committed again.
    assert after == ({"Own": (2, SECOND), "New": (1, FIRST), "Elsewhere": (1, FIRST)}, 2)


@database_engines
async def test_a_reason_can_move_the_overflow_to_a_day_another_iteration_fills(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    db.add_all(moving_plan(plan, tuesday=6))
    await db.commit()
    before = await baselines(db_session_factory)

    preview, apply = await ask(db_session_factory, plan.current.iteration_id, rebaseline_reason=REASON)

    assert agreed(preview, apply) == [(EXCEEDED, [str(SECOND)], ["Own", "Elsewhere on Tuesday"])]
    assert await baselines(db_session_factory) == before


@database_engines
async def test_a_reason_leaves_the_overflow_another_projects_commitment_causes(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    second = await profile_factory(profile_kind="human", display_name="Boron", assignment_modes=[])
    elsewhere, here = [await team_member_factory(
        profile=second, iteration=await db.get(Iteration, row.iteration_id), availability_percent=50,
        operational_utilization=0) for row in (plan.other, plan.current)]
    db.add_all([*moving_plan(plan), committed(elsewhere, plan.projects[0], "Boron elsewhere", FIRST, 6),
                planned(here, plan.projects[1], "Boron new", 4)])
    await db.commit()
    before = await baselines(db_session_factory)

    findings = agreed(*await ask(db_session_factory, plan.current.iteration_id, rebaseline_reason=REASON))

    assert findings == [(EXCEEDED, [str(FIRST)], ["Boron elsewhere", "Boron new"])]
    assert await baselines(db_session_factory) == before


@database_engines
@pytest.mark.parametrize("where, status, moved_to, state, remains", [
    ("here", "active", FRIDAY, None, False),
    ("here", "resolved", FRIDAY, None, False),
    # Its dates are its commitment: committing it again changes nothing.
    ("here", "resolved", FIRST, None, True),
    ("elsewhere", "resolved", FRIDAY, None, True),
    ("here", "active", FRIDAY, "blocked", True),
    ("here", "planned", FRIDAY, "not placed", True),
    # Finished and postponed work holds no commitment, with or without a reason.
    ("here", "closed", FRIDAY, None, False),
    ("here", "postponed", FRIDAY, None, False),
])
async def test_a_reason_replaces_only_commitments_this_run_dates(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch,
    where, status, moved_to, state, remains
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    row, project = (plan.current, plan.projects[1]) if where == "here" else (plan.other, plan.projects[0])
    held = committed(row, project, "Held", FIRST, 6, status)
    held.start_date = held.end_date = moved_to
    held.blocked_reason = "Waiting for a part" if state == "blocked" else None
    db.add(held)
    if status == "resolved" and moved_to == FIRST:
        # Its dates keep the row's Monday, so the other iteration's work is what overfills it.
        db.add(committed(plan.other, plan.projects[0], "Elsewhere", FIRST, 4))
    db.add(planned(plan.current, plan.projects[1], "New", 4))
    if state == "not placed":
        first = planned(plan.current, plan.projects[1], "Without an estimate", None)
        db.add(first)
        await db.flush()
        db.add(TaskDependency(task_id=held.id, depends_on_id=first.id))
    await db.commit()

    preview, apply = await ask(db_session_factory, plan.current.iteration_id, rebaseline_reason=REASON)

    findings = agreed(preview, apply)
    saved, _ = await baselines(db_session_factory)
    if not remains:
        assert findings == []
        replaced = status in {"active", "resolved"}
        assert saved["Held"] == ((2, FRIDAY) if replaced else (1, FIRST))
    elif moved_to == FIRST:
        assert findings == [(PREEXISTING, [str(FIRST)], ["Held", "Elsewhere"])]
        assert saved["Held"] == (2, FIRST)
    else:
        assert findings == [(EXCEEDED, [str(FIRST)], ["Held", "New"])]
        assert saved["Held"] == (1, FIRST)
    if state == "not placed":
        [kept] = preview.json()["schedule_result"]["kept_dates"]
        assert (kept["task_title"], kept["reason"]) == ("Held", "predecessor_unscheduled")


@database_engines
async def test_a_reason_keeps_the_advice_on_an_overflow_the_plan_does_not_add_to(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    db.add_all([committed(plan.other, plan.projects[0], "Elsewhere", FIRST, 10),
                committed(plan.current, plan.projects[1], "Running", FIRST, 2),
                planned(plan.current, plan.projects[1], "New", 4)])
    await db.commit()

    preview, apply = await ask(db_session_factory, plan.current.iteration_id, rebaseline_reason=REASON)

    assert agreed(preview, apply) == [(PREEXISTING, [str(FIRST)], ["Elsewhere", "Running"])]
    assert apply.status_code == 200


@database_engines
@pytest.mark.parametrize("code", ["shared_capacity_overallocated", "schedule_outside_allocation", "future_capacity_issue"])
async def test_a_reason_removes_no_other_blocking_finding(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, code
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory,
                           percent=100 if code == "shared_capacity_overallocated" else 50)
    # Sixty hours at four a day reach past the iteration's ten working days.
    db.add_all([moving(plan.current, plan.projects[1]),
                planned(plan.current, plan.projects[1], "New", 60 if code == "schedule_outside_allocation" else 4)])
    await db.commit()
    if code == "future_capacity_issue":
        schedule_issues = CapacityService.schedule_issues

        async def with_unknown_code(self, *args, **kwargs):
            return [*await schedule_issues(self, *args, **kwargs), {"code": code, "message": "Needs attention."}]

        monkeypatch.setattr(CapacityService, "schedule_issues", with_unknown_code)
    before = await baselines(db_session_factory)

    preview, apply = await ask(db_session_factory, plan.current.iteration_id, rebaseline_reason=REASON)

    assert apply.status_code == 409, apply.text
    detail = apply.json()["detail"]
    assert detail["code"] == code
    listed = [issue for issue in preview.json()["schedule_result"]["capacity_issues"] if issue["code"] == code]
    assert listed and listed == detail["capacity_issues"]
    assert await baselines(db_session_factory) == before


@database_engines
@pytest.mark.parametrize("reason", [None, REASON])
async def test_a_preview_with_changes_agrees_with_saving_them_and_then_applying(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, reason
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    own = moving(plan.current, plan.projects[1])
    db.add_all([own, planned(plan.current, plan.projects[1], "New", 4),
                committed(plan.other, plan.projects[0], "Elsewhere", FIRST, 4)])
    await db.commit()
    iteration_id = plan.current.iteration_id
    changes = [{"task_id": own.id, "expected_version": own.version,
                "update": {"expected_version": own.version, "min_start_date": str(THIRD)}}]

    async with client() as api:
        preview = await api.post(f"/api/iterations/{iteration_id}/schedule/preview", json={
            "changes": changes, "rebaseline_reason": reason, **await revisions(db_session_factory, iteration_id)})
        saved = await api.post(f"/api/iterations/{iteration_id}/tasks/batch-update", json={
            "tasks": changes, "expected_revision": preview.json()["input_revision"]})
        assert saved.status_code == 200, saved.text
        apply = await api.post(f"/api/iterations/{iteration_id}/schedule", json={
            "rebaseline_reason": reason, **await revisions(db_session_factory, iteration_id)})

    assert agreed(preview, apply) == ([] if reason else [(EXCEEDED, [str(FIRST)], ["Own", "New", "Elsewhere"])])
    projected = {task["title"]: task["start_date"] for task in preview.json()["tasks"]}
    assert projected == {"Own": str(THIRD), "New": str(FIRST)}
    async with db_session_factory() as read:
        dates = dict((await read.execute(select(Task.title, Task.start_date).where(
            Task.iteration_id == iteration_id))).all())
    assert {title: str(day) for title, day in dates.items()} == projected


# ---------------------------------------------------------------- the reason itself
@database_engines
@pytest.mark.parametrize("reason", ["1234567", "  1234567  ", " " * 12, ""])
@pytest.mark.parametrize("work", ["moving", "first commitment", "none"])
async def test_a_reason_that_is_too_short_is_refused_alike_whatever_the_plan(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, reason, work
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    if work != "none":
        db.add_all(moving_plan(plan) if work == "moving" else [planned(plan.current, plan.projects[1], "New", 4)])
    await db.commit()
    await introduce(plan.current.iteration_id)
    before = await database_rows(db_session_factory)

    preview, apply = await ask(db_session_factory, plan.current.iteration_id, rebaseline_reason=reason)

    assert (preview.status_code, apply.status_code) == (400, 400), (preview.text, apply.text)
    assert preview.json() == apply.json()
    assert "at least 8 characters" in apply.json()["detail"]
    assert await database_rows(db_session_factory) == before


@database_engines
@pytest.mark.parametrize("reason", ["12345678", "  12345678  "])
async def test_eight_characters_are_enough_and_the_text_is_stored_as_given(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, reason
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    db.add_all(moving_plan(plan))
    await db.commit()

    preview, apply = await ask(db_session_factory, plan.current.iteration_id, rebaseline_reason=reason)

    assert agreed(preview, apply) == [] and apply.status_code == 200
    async with db_session_factory() as read:
        assert set((await read.scalars(select(TaskScheduleBaseline.reason))).all()) == {reason}


@database_engines
@pytest.mark.parametrize("work", [False, True], ids=["no-tasks", "first-commitments"])
async def test_a_reason_with_nothing_to_commit_again_changes_no_finding(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, work
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    # The other iteration alone overfills Tuesday; the new work takes Monday.
    db.add(committed(plan.other, plan.projects[0], "Elsewhere", SECOND, 10))
    if work:
        db.add(planned(plan.current, plan.projects[1], "New", 4))
    await db.commit()
    iteration_id = plan.current.iteration_id
    async with client() as api:
        plain = (await api.post(f"/api/iterations/{iteration_id}/schedule/preview", json={})).json()

    preview, apply = await ask(db_session_factory, iteration_id, rebaseline_reason=REASON)

    assert preview.json() == plain
    assert agreed(preview, apply) == [(PREEXISTING, [str(SECOND)], ["Elsewhere"])]
    assert apply.status_code == 200


# ---------------------------------------------------------------- callers
@database_engines
@pytest.mark.parametrize("here, there, never_committed, reason, statuses", [
    ("viewer", "viewer", False, REASON, (403, 403)),
    ("viewer", "viewer", False, None, (403, 403)),
    ("manager", "viewer", False, REASON, (403, 403)),
    ("manager", "viewer", False, None, (200, 200)),
    ("manager", "manager", False, REASON, (200, 200)),
    # Without a reason a preview says nothing about the right to save a first commitment.
    ("manager", "viewer", True, None, (200, 403)),
])
async def test_who_may_not_commit_a_task_may_not_preview_it_with_a_reason(
    db_session, db_session_factory, profile_factory, team_member_factory, actor_factory, monkeypatch,
    here, there, never_committed, reason, statuses
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    # Running work of the other project in this iteration: its dates never change here.
    foreign = committed(plan.current, plan.projects[0], "Foreign", FIRST, 4)
    if never_committed:
        foreign.baseline_revision, foreign.baseline_start_date, foreign.baseline_end_date = 0, None, None
    db.add_all([foreign, planned(plan.current, plan.projects[1], "New", 4)])
    await join(db, actor_factory, [(plan.projects[1], here), (plan.projects[0], there)])
    await db.commit()

    preview, apply = await ask(db_session_factory, plan.current.iteration_id, headers=AGENT, rebaseline_reason=reason)

    assert (preview.status_code, apply.status_code) == statuses, (preview.text, apply.text)
    if statuses == (403, 403):
        assert preview.json() == apply.json()
        assert preview.json()["detail"]["code"] == "permission_denied"
    elif statuses == (200, 200):
        assert agreed(preview, apply) == []


@database_engines
@pytest.mark.parametrize("reason, statuses", [(None, (200, 403)), (REASON, (403, 403))])
async def test_a_calculated_value_of_a_task_the_caller_only_reads_is_never_applied(
    db_session, db_session_factory, profile_factory, team_member_factory, actor_factory, monkeypatch, reason, statuses
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    # The run gives this task the dates it has, and only its calculated effort is new.
    db.add(committed(plan.current, plan.projects[0], "Foreign", FIRST, 4, "planned"))
    await join(db, actor_factory, [(plan.projects[1], "manager"), (plan.projects[0], "viewer")])
    await db.commit()

    preview, apply = await ask(db_session_factory, plan.current.iteration_id, headers=AGENT, rebaseline_reason=reason)

    assert (preview.status_code, apply.status_code) == statuses, (preview.text, apply.text)
    async with db_session_factory() as read:
        assert (await read.execute(select(Task.calculated_effort_days, Task.baseline_revision))).one() == (None, 1)


@database_engines
async def test_a_reason_reveals_nothing_of_a_project_the_caller_cannot_read(
    db_session, db_session_factory, profile_factory, team_member_factory, actor_factory, monkeypatch
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    rows = moving_plan(plan, tuesday=6)
    db.add_all(rows)
    await join(db, actor_factory, [(plan.projects[1], "manager")])
    await db.commit()

    preview, apply = await ask(db_session_factory, plan.current.iteration_id, headers=AGENT, rebaseline_reason=REASON)

    assert agreed(preview, apply) == [(EXCEEDED, [str(SECOND)], ["Own"])]
    [issue] = commitment_issues(preview.json()["schedule_result"]["capacity_issues"])
    assert issue["hidden_task_count"] == 1
    assert {row["iteration_id"] for row in issue["iterations"]} == {plan.current.iteration_id}
    assert {task["task_id"] for task in issue["tasks"]} == {rows[0].id}
    for answer in (preview.text, apply.text):
        assert "Elsewhere" not in answer and "Pi" not in answer


@database_engines
@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_the_planner_tools_take_no_reason_and_save_no_commitment(
    db_session, db_session_factory, profile_factory, team_member_factory, actor_factory, monkeypatch, transport
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    db.add_all(moving_plan(plan))
    await join(db, actor_factory, [(project, "manager") for project in plan.projects])
    await db.commit()
    iteration_id, before = plan.current.iteration_id, await baselines(db_session_factory)
    path = f"/api/agent/planning/iterations/{iteration_id}/schedule"

    def receipt(key):
        return {"idempotency_key": key, "rationale": "Plan the iteration", "correlation_id": key}

    if transport == "rest":
        def headers(key):
            return {"Idempotency-Key": key, "X-Agent-Rationale": "Plan the iteration", "X-Correlation-ID": key}

        async with client(AGENT) as api:
            preview = await api.post(f"{path}/preview", headers=headers("preview"), json={"rebaseline_reason": REASON})
            assert preview.status_code == 200, preview.text
            result = preview.json()["result"]
            tokens = {"expected_input_digest": result["input_digest"], "expected_task_versions": {
                row["task_id"]: row["version"] for row in result["task_states"]}}
            refused = await api.post(f"{path}/apply", headers=headers("refused"),
                                     json={**tokens, "rebaseline_reason": REASON})
            assert refused.status_code == 422, refused.text
            applied = await api.post(f"{path}/apply", headers=headers("apply"), json=tokens)
            assert applied.status_code == 200, applied.text
    else:
        monkeypatch.setattr(mcp_server, "_session_factory", db_session_factory)
        monkeypatch.setattr(mcp_server, "_current_agent_key", lambda: CALLER)
        server = mcp_server.create_mcp_server()
        tools = {tool.name: tool.inputSchema["properties"] for tool in await server.list_tools()}
        assert not [name for name in ("agent_preview_schedule", "agent_apply_schedule") if "rebaseline_reason" in tools[name]]

        async def call(name, **arguments):
            content = await server.call_tool(name, {"iteration_id": iteration_id, **arguments})
            return json.loads((content[0] if isinstance(content, tuple) else content)[0].text)["result"]

        result = await call("agent_preview_schedule", **receipt("preview"))
        await call("agent_apply_schedule", expected_input_digest=result["input_digest"], expected_task_versions={
            row["task_id"]: row["version"] for row in result["task_states"]}, **receipt("apply"))

    assert named(result["capacity_issues"]) == [(EXCEEDED, [str(FIRST)], ["Own", "New", "Elsewhere"])]
    assert await baselines(db_session_factory) == before
    async with db_session_factory() as read:
        assert await read.scalar(select(Task.start_date).where(Task.title == "Own")) == SECOND


# ---------------------------------------------------------------- plans that change meanwhile
@database_engines
@pytest.mark.parametrize("cause, code", [("other publish", "planning_version_conflict"),
                                         ("task here", "iteration_version_conflict")])
async def test_a_plan_that_changed_since_the_preview_is_refused_before_the_reason_is_read(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, cause, code
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    rows = moving_plan(plan)
    db.add_all([*rows, planned(plan.other, plan.projects[0], "Later elsewhere", 4)])
    await db.commit()
    iteration_id = plan.current.iteration_id
    async with client() as api:
        first = await api.post(f"/api/iterations/{iteration_id}/schedule/preview", json={"rebaseline_reason": REASON})
        assert first.status_code == 200, first.text
        observed = {"expected_revision": first.json()["input_revision"]}
        if cause == "other publish":
            observed["expected_planning_revision"] = first.json()["input_planning_revision"]
            changed = await api.post(f"/api/iterations/{plan.other.iteration_id}/schedule",
                                     json=await revisions(db_session_factory, plan.other.iteration_id))
        else:
            changed = await api.put(f"/api/tasks/{rows[0].id}", json={
                "expected_version": rows[0].version, "effort_hours": 2})
        assert changed.status_code == 200, changed.text
        before = await database_rows(db_session_factory)
        for path in ("schedule/preview", "schedule"):
            for reason in (REASON, "short"):
                stale = await api.post(f"/api/iterations/{iteration_id}/{path}",
                                       json={**observed, "rebaseline_reason": reason})
                assert stale.status_code == 409, (path, reason, stale.text)
                assert stale.json()["detail"]["code"] == code
    assert await database_rows(db_session_factory) == before


@database_engines
@pytest.mark.parametrize("fenced", [True, False], ids=["first-revisions", "no-revisions"])
async def test_a_preview_waits_for_an_open_publish_and_counts_its_commitments(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, fenced
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    # Blocked work holds four hours of Tuesday but no place on the row, so the publish adds four more there.
    waiting = committed(plan.other, plan.projects[0], "Waiting elsewhere", SECOND, 4)
    waiting.blocked_reason = "Waiting for a part"
    db.add_all([*moving_plan(plan), waiting, planned(plan.other, plan.projects[0], "Later elsewhere", 4)])
    await db.commit()
    iteration_id, other_id = plan.current.iteration_id, plan.other.iteration_id
    observed = await revisions(db_session_factory, iteration_id)
    path = f"/api/iterations/{iteration_id}/schedule/preview"

    async with client() as api:
        first = await api.post(path, json={"rebaseline_reason": REASON})
        assert named(first.json()["schedule_result"]["capacity_issues"]) == []
        async with db_session_factory() as writer:
            writer.info["authority"] = Authority(None, "system", workspace_role="operator")
            async with command_transaction(writer):
                expected = await writer.scalar(select(Iteration.revision).where(Iteration.id == other_id))
                await SchedulerService(writer).schedule_iteration(
                    other_id, commit=False, commit_baseline=True, expected_revision=expected)
                running = asyncio.create_task(api.post(path, json={
                    "rebaseline_reason": REASON, **(observed if fenced else {})}))
                done, _ = await asyncio.wait({running}, timeout=0.3)
                assert not done, "the preview did not wait for the open publish"
        second = await running
        if fenced:
            assert (second.status_code, second.json()["detail"]["code"]) == (409, "planning_version_conflict")
            return
        apply = await api.post(f"/api/iterations/{iteration_id}/schedule", json={
            "rebaseline_reason": REASON, "expected_revision": second.json()["input_revision"],
            "expected_planning_revision": second.json()["input_planning_revision"]})
    assert agreed(second, apply) == [
        (EXCEEDED, [str(SECOND)], ["Own", "Waiting elsewhere", "Later elsewhere"])]


# ---------------------------------------------------------------- two causes at once
@database_engines
@pytest.mark.parametrize("cause, reason, caller, preview_answer, apply_answer", [
    ("stale", "short", "operator", (409, "iteration_version_conflict"), (409, "iteration_version_conflict")),
    ("closed", "short", "operator", (409, "iteration_closed"), (409, "iteration_closed")),
    ("overallocated", "short", "operator", (400, None), (400, None)),
    ("overflow", "short", "reads the other project", (400, None), (400, None)),
    ("overallocated", REASON, "reads the other project", (403, "permission_denied"), (409, "shared_capacity_overallocated")),
    ("outside", REASON, "reads the other project", (403, "permission_denied"), (409, "schedule_outside_allocation")),
    ("overflow", REASON, "reads the other project", (403, "permission_denied"), (403, "permission_denied")),
    ("overflow", "short", "reads this project", (403, "permission_denied"), (403, "permission_denied")),
    # Without a reason only the apply asks for the right, and it asks before it names the overflow.
    ("overflow of a first commitment", None, "reads the other project", (200, None), (403, "permission_denied")),
])
async def test_the_first_of_two_causes_answers(
    db_session, db_session_factory, profile_factory, team_member_factory, actor_factory, monkeypatch,
    cause, reason, caller, preview_answer, apply_answer
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory,
                           percent=100 if cause == "overallocated" else 50)
    # Eight committed hours on Tuesday elsewhere, where the new work goes: running foreign work holds Monday.
    foreign = committed(plan.current, plan.projects[0], "Foreign", FIRST, 4)
    if cause == "overflow of a first commitment":
        foreign.baseline_revision, foreign.baseline_start_date, foreign.baseline_end_date = 0, None, None
    db.add_all([foreign, committed(plan.other, plan.projects[0], "Elsewhere", SECOND, 8),
                planned(plan.current, plan.projects[1], "New", 60 if cause == "outside" else 4)])
    if cause == "closed":
        (await db.get(Iteration, plan.current.iteration_id)).closed_on = FIRST
    headers = OPERATOR
    if caller != "operator":
        headers = AGENT
        await join(db, actor_factory, [
            (plan.projects[1], "viewer" if caller == "reads this project" else "manager"), (plan.projects[0], "viewer")])
    await db.commit()
    iteration_id = plan.current.iteration_id
    body = await revisions(db_session_factory, iteration_id)
    if cause == "stale":
        body["expected_revision"] += 1
    await introduce(iteration_id, headers)
    before = await database_rows(db_session_factory)

    preview, apply = await ask(db_session_factory, iteration_id, headers=headers, **{**body, "rebaseline_reason": reason})

    def answer(response):
        detail = response.json().get("detail")
        return response.status_code, detail["code"] if isinstance(detail, dict) else None

    assert (answer(preview), answer(apply)) == (preview_answer, apply_answer), (preview.text, apply.text)
    assert await database_rows(db_session_factory) == before


# ---------------------------------------------------------------- no trace
@database_engines
@pytest.mark.parametrize("changed", [False, True], ids=["plain", "with-changes"])
@pytest.mark.parametrize("outcome", ["clean", "overflow", "short", "forbidden", "stale", "uncovered year", "queued work"])
async def test_a_preview_with_a_reason_leaves_every_table_and_the_log_as_they_were(
    db_session, db_session_factory, profile_factory, team_member_factory, actor_factory, monkeypatch, caplog,
    outcome, changed
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    rows = moving_plan(plan, tuesday=6 if outcome == "overflow" else 0)
    own, new = rows[:2]
    db.add_all(rows)
    if outcome == "uncovered year":
        # Four hours a day from December leave the last covered year.
        current = await db.get(Iteration, plan.current.iteration_id)
        current.start_date, current.end_date = date(2027, 12, 13), date(2027, 12, 31)
        new.effort_hours = 80
    if outcome == "forbidden":
        db.add(committed(plan.current, plan.projects[0], "Foreign", THIRD, 4))
    await join(db, actor_factory, [(plan.projects[1], "manager"),
                                   (plan.projects[0], "viewer" if outcome == "forbidden" else "manager")])
    await db.commit()
    if outcome == "queued work":
        worker = await actor_factory(role="worker", scopes=json.dumps(["work:execute"]))
        db.add(AgentTaskAssignment(task_id=own.id, task_version=own.version, actor_id=worker.id, state="queued"))
        await db.commit()
    iteration_id = plan.current.iteration_id
    reason = "zqxjk" if outcome == "short" else "zqxjk moved the launch"
    body = {"rebaseline_reason": reason, **await revisions(db_session_factory, iteration_id)}
    if outcome == "stale":
        body["expected_revision"] += 1
    if changed:
        body["changes"] = [{"task_id": new.id, "expected_version": new.version,
                            "update": {"expected_version": new.version, "title": "New name"}}]

    await introduce(iteration_id, AGENT)
    before = await database_rows(db_session_factory)
    async with client(AGENT) as api:
        with caplog.at_level(logging.DEBUG):
            response = await api.post(f"/api/iterations/{iteration_id}/schedule/preview", json=body)

    assert response.status_code == {"short": 400, "forbidden": 403, "stale": 409}.get(outcome, 200), response.text
    if response.status_code == 200:
        result = response.json()["schedule_result"]
        assert result["success"] is (outcome != "uncovered year")
        assert bool(commitment_issues(result["capacity_issues"])) is (outcome == "overflow")
    after = await database_rows(db_session_factory)
    assert {name: rows for name, rows in after.items() if rows != before[name]} == {}
    assert caplog.records and not [record for record in caplog.records if "zqxjk" in record.getMessage()]


@database_engines
async def test_the_calculation_of_a_preview_saves_no_commitment_even_before_its_rollback(
    db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch
):
    db = db_session
    plan = await half_days(db, db_session_factory, monkeypatch, profile_factory, team_member_factory)
    db.add_all(moving_plan(plan))
    await db.commit()
    before = await baselines(db_session_factory)
    async with db_session_factory() as session:
        session.info["authority"] = Authority(None, "system", workspace_role="operator")
        async with command_transaction(session, mode="preview"):
            result = await SchedulerService(session).schedule_iteration(
                plan.current.iteration_id, commit=False, check_publish=True, rebaseline_reason=REASON)
            assert result.success and commitment_issues(result.capacity_issues) == []
            await session.flush()
            inside = dict((await session.execute(select(Task.title, Task.start_date))).all())
            assert inside["Own"] == SECOND  # the calculation did run in this transaction
            rows = await session.execute(select(Task.title, Task.baseline_revision, Task.baseline_start_date))
            assert {title: (revision, day) for title, revision, day in rows} == before[0]
            assert await session.scalar(select(func.count()).select_from(TaskScheduleBaseline)) == before[1] == 0
