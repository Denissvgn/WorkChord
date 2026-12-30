"""The check of tests/support/lock_order.py finds a wrong order, names the route, and leaves right orders alone."""

import asyncio
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, FastAPI, HTTPException
from fastapi.responses import StreamingResponse
import httpx
import pytest
from sqlalchemy import delete, select, update
from sqlalchemy.exc import PendingRollbackError
from sqlalchemy.ext.asyncio import AsyncSession

from app import database
from app.commands import command_transaction
from app.config import get_settings
from app.main import app as workchord
from app.models.agent import AgentActor, AgentRun, AgentRunEvent, AgentTaskAssignment
from app.models.identity import CommandAudit
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.task import Task
from app.models.capacity import PlanningState
from app.models.execution_usage import ExecutionUsageRecord
from app.services.agent_service import hash_api_key
from tests.support import lock_order
from tests.support.both_databases import both_databases, both_databases_session_factory  # noqa: F401
from tests.support.lock_order import (
    APPLICATION, ITERATION_AFTER_TASK, NOT_COUNTED, PLANNING_AFTER_TASK, PROJECT_AFTER_TASK, PROJECT_BEFORE_TASK, RUN_AFTER_UPDATE,
    TASK_AFTER_HIGHER_TASK, TASK_AFTER_HOLDER,
)

# A route that only this module has: the check knows a request by the file that its code is in.
STAND_IN = compile("""from __future__ import annotations
async def stand_in_route(session, steps):
    for step in steps:
        await step(session)


async def stand_in_request(number: int, db: Database, background: BackgroundTasks):
    for step in steps:
        await step(db)
    return await answer(background)
""", APPLICATION + "routers/stand_in.py", "exec")
SIGN_IN = compile("""
async def enforce_http_authority(db: Database):
    for step in steps:
        await step(db)
""", APPLICATION + "http_authority.py", "exec")
NAMED = "POST /api/stand-in/{number} in app/routers/stand_in.py:"


@pytest.fixture
async def rows(db_session, task_factory):
    task = await task_factory()
    project = Project(name="Notes")
    first = await db_session.get(Iteration, task.iteration_id)
    second = Iteration(name="Next", start_date=first.start_date, end_date=first.end_date, calendar_id=first.calendar_id)
    agent = AgentActor(name="worker", display_name="Worker", api_key_hash="test")
    db_session.add_all([project, second, agent, PlanningState(id=1, revision=0)])
    await db_session.flush()
    run_row = AgentRun(task_id=task.id, actor_id=agent.id)
    assigned = AgentTaskAssignment(task_id=task.id, actor_id=agent.id, task_version=1)
    # Tasks with higher ids: in the same iteration, in another one, and in none.
    beside, elsewhere, backlog = (
        Task(title=name, iteration_id=place, project_id=project.id, status="planned", effort_hours=1)
        for name, place in (("Beside", first.id), ("Elsewhere", second.id), ("Backlog", None)))
    for row in (run_row, assigned, beside, elsewhere, backlog):
        db_session.add(row)
        await db_session.flush()
    await db_session.commit()
    beside_id, elsewhere_id, backlog_id, assigned_id = beside.id, elsewhere.id, backlog.id, assigned.id
    assert task.id < beside_id
    task_id, project_id, first_id, second_id = task.id, project.id, first.id, second.id
    agent_id, run_id = agent.id, run_row.id

    def run(statement):
        async def step(session):
            await session.execute(statement)
        return step

    def add(build):
        async def step(session):
            session.add(build())
            await session.flush()
        return step

    async def commit(session):
        await session.commit()

    def given_back(name):
        async def step(session):
            savepoint = await (await session.connection()).begin_nested()
            await steps[name](session)
            await savepoint.rollback()
        return step

    def write(row):
        return run(update(Task).where(Task.id == row).values(version=Task.version + 1))

    def left(mapped, row, **values):
        """A change that nothing sends to the database before the transaction ends."""
        async def step(session):
            changed = await session.get(mapped, row)
            for name, value in values.items():
                setattr(changed, name, value)
        return step

    async def refuse(_session):
        raise HTTPException(409)

    def usage():
        return ExecutionUsageRecord(original_run_id=1, run_identity="r", original_task_id=task_id, project_id=project_id,
                                    iteration_id=first_id, report_id="r", sequence=1, digest="d", payload={})

    def iteration(row, **strength):
        return run(select(Iteration.id).where(Iteration.id == row).with_for_update(**strength))

    steps = {
        "planning": run(update(PlanningState).where(PlanningState.id == 1).values(revision=PlanningState.revision + 1)),
        "iteration": iteration(first_id), "iteration 2": iteration(second_id),
        "iteration key share": iteration(first_id, read=True, key_share=True),
        "iteration nowait": iteration(first_id, nowait=True),
        "task": run(select(Task.id).where(Task.id == task_id).with_for_update(key_share=True)),
        "task nowait": run(select(Task.id).where(Task.id == task_id).with_for_update(key_share=True, nowait=True)),
        "task for update nowait": run(select(Task.id).where(Task.id == task_id).with_for_update(nowait=True)),
        "task write": run(update(Task).where(Task.id == task_id).values(version=Task.version + 1)),
        "names the project": add(lambda: CommandAudit(action="test", source="test", correlation_id="test", project_id=project_id, details={})),
        "names both": add(usage),
        "project for no key update": run(select(Project.id).where(Project.id == project_id).with_for_update(key_share=True)),
        "project for update": run(select(Project.id).where(Project.id == project_id).with_for_update()),
        "project for share": run(select(Project.id).where(Project.id == project_id).with_for_update(read=True)),
        "task for update": run(select(Task.id).where(Task.id == task_id).with_for_update()),
        "task delete": run(delete(Task).where(Task.id == task_id)),
        "agent": run(select(AgentActor.id).where(AgentActor.id == agent_id).with_for_update(key_share=True)),
        "agent for update": run(select(AgentActor.id).where(AgentActor.id == agent_id).with_for_update()),
        "run": run(select(AgentRun.id).where(AgentRun.id == run_id).with_for_update()),
        "run write": run(update(AgentRun).where(AgentRun.id == run_id).values(status="failed")),
        "run detach": run(update(AgentRun).where(AgentRun.task_id == task_id).values(task_id=None)),
        "run delete": run(delete(AgentRun).where(AgentRun.id == run_id)),
        "names the run": add(lambda: AgentRunEvent(run_id=run_id, event_type="agent.progress")),
        "new run": add(lambda: AgentRun(task_id=task_id, actor_id=agent_id)),
        "commit": commit,
        "task key share": run(select(Task.id).where(Task.id == task_id).with_for_update(read=True, key_share=True)),
        "task share": run(select(Task.id).where(Task.id == task_id).with_for_update(read=True)),
        "agent share": run(select(AgentActor.id).where(AgentActor.id == agent_id).with_for_update(read=True)),
        "agent key share": run(select(AgentActor.id).where(AgentActor.id == agent_id).with_for_update(read=True, key_share=True)),
        "assignment for update": run(select(AgentTaskAssignment.id).where(AgentTaskAssignment.id == assigned_id).with_for_update()),
        "second task": run(select(Task.id).where(Task.id == beside_id).with_for_update(key_share=True)),
        "write of a task elsewhere": write(elsewhere_id), "write of a backlog task": write(backlog_id),
        "write by title": run(update(Task).where(Task.title == "Beside").values(version=Task.version + 1)),
        "task left": left(Task, task_id, title="Changed"), "run left": left(AgentRun, run_id, model="Changed"),
        "refuse": refuse,
        "task given back": given_back("task nowait"), "agent given back": given_back("agent"),
    }
    return steps


async def findings(db_session, rows, steps, *, route=True):
    space = {}
    exec(STAND_IN, space)  # noqa: S102 - the constant above

    async def outside(session, chosen):
        for step in chosen:
            await step(session)

    with lock_order.expected_findings() as found:
        await (space["stand_in_route"] if route else outside)(db_session, [rows[step] for step in steps])
        await db_session.rollback()
    return found


@both_databases
@pytest.mark.parametrize("steps", [
    ["planning", "iteration", "task"],
    ["iteration key share", "task", "names both"],
    ["task", "names the project"],
    ["task", "commit", "iteration"],
    ["planning", "task write", "project for no key update"],
    ["planning", "iteration", "iteration 2", "task write", "iteration"],
    ["task", "agent", "run", "run write"],
    ["task write", "run detach"],
    ["task", "run"],
    ["task for update", "agent for update", "new run"],
    ["task", "iteration nowait"],
    ["task", "iteration nowait", "iteration"],
    # A task after an agent, an assignment or a run.
    ["task", "agent", "task write"],
    ["agent share", "task"],
    ["agent key share", "task"],
    ["agent", "task key share"],
    ["planning", "iteration", "agent", "task write"],
    ["agent", "task nowait"],
    ["agent given back", "task"],
    # Two tasks.
    ["task", "second task"],
    ["planning", "iteration", "second task", "task"],
    ["second task", "task nowait"],
], ids="+".join)
async def test_a_right_order_is_left_alone(db_session, rows, steps):
    assert await findings(db_session, rows, steps) == []


@both_databases
@pytest.mark.parametrize("steps,rule,row", [
    (["task", "names both"], ITERATION_AFTER_TASK, "iterations"),
    (["task", "planning"], PLANNING_AFTER_TASK, "planning_state"),
    (["planning", "task write", "iteration"], ITERATION_AFTER_TASK, "iterations"),
    (["project for update", "task"], PROJECT_BEFORE_TASK, "projects"),
    (["task", "project for share"], PROJECT_AFTER_TASK, "projects"),
    (["task for update", "run"], RUN_AFTER_UPDATE, "agent_runs"),
    (["agent for update", "run write"], RUN_AFTER_UPDATE, "agent_runs"),
    (["planning", "iteration", "task for update", "run detach"], RUN_AFTER_UPDATE, "agent_runs"),
    (["task for update", "run delete"], RUN_AFTER_UPDATE, "agent_runs"),
    (["task for update", "names the run"], RUN_AFTER_UPDATE, "agent_runs"),
    (["agent for update", "names the run"], RUN_AFTER_UPDATE, "agent_runs"),
    (["planning", "task for update", "run"], RUN_AFTER_UPDATE, "agent_runs"),
    (["task delete", "run"], RUN_AFTER_UPDATE, "agent_runs"),
    # A lock that cannot wait is held afterwards, and a later one that can wait is late.
    (["task", "iteration nowait", "iteration 2"], ITERATION_AFTER_TASK, "iterations"),
    (["task nowait", "iteration"], ITERATION_AFTER_TASK, "iterations"),
    (["task for update nowait", "run"], RUN_AFTER_UPDATE, "agent_runs"),
    (["agent", "task"], TASK_AFTER_HOLDER, "tasks"),
    (["agent for update", "task write"], TASK_AFTER_HOLDER, "tasks"),
    (["run", "task for update"], TASK_AFTER_HOLDER, "tasks"),
    (["run", "task for update", "run write"], TASK_AFTER_HOLDER, "tasks"),
    (["run", "task write"], TASK_AFTER_HOLDER, "tasks"),
    (["assignment for update", "task write"], TASK_AFTER_HOLDER, "tasks"),
    (["task key share", "agent", "task write"], TASK_AFTER_HOLDER, "tasks"),
    (["task share", "agent", "task write"], TASK_AFTER_HOLDER, "tasks"),
    (["planning", "agent", "task write"], TASK_AFTER_HOLDER, "tasks"),
    (["planning", "iteration", "agent", "write of a backlog task"], TASK_AFTER_HOLDER, "tasks"),
    (["planning", "iteration", "agent", "write of a task elsewhere"], TASK_AFTER_HOLDER, "tasks"),
    (["agent", "task delete"], TASK_AFTER_HOLDER, "tasks"),
    (["agent", "write by title"], TASK_AFTER_HOLDER, "tasks"),
    (["task", "agent", "write by title"], TASK_AFTER_HOLDER, "tasks"),
    (["agent", "task given back", "task write"], TASK_AFTER_HOLDER, "tasks"),
    (["second task", "task"], TASK_AFTER_HIGHER_TASK, "tasks"),
], ids=lambda value: "+".join(value) if isinstance(value, list) else None)
async def test_a_wrong_order_is_found_and_names_the_route(db_session, rows, steps, rule, row):
    found = await findings(db_session, rows, steps)
    assert [(finding.rule, finding.row) for finding in found] == [(rule, row)]
    assert "routers/stand_in.py" in found[0].route and "stand_in_route" in found[0].route
    assert found[0].statement and found[0].earlier in str(found[0])
    # The same outside a request is the test's own business.
    assert await findings(db_session, rows, steps, route=False) == []


@both_databases
async def test_rows_that_a_savepoint_gives_back_are_not_held(db_session, rows):
    async def give_back(session):
        savepoint = await (await session.connection()).begin_nested()
        await rows["task"](session)
        await savepoint.rollback()

    assert await findings(db_session, {**rows, "given back": give_back}, ["given back", "iteration", "task"]) == []


@both_databases
async def test_a_row_that_a_savepoint_gives_back_is_late_when_the_request_waits_for_it(db_session, rows):
    async def take_and_give_back(session):
        savepoint = await (await session.connection()).begin_nested()
        await rows["iteration nowait"](session)
        await savepoint.rollback()

    found = await findings(db_session, {**rows, "given back": take_and_give_back}, ["task", "given back", "iteration"])
    assert [(finding.rule, finding.row) for finding in found] == [(ITERATION_AFTER_TASK, "iterations")]


@both_databases
async def test_a_row_that_the_request_created_is_held_by_nobody_else(db_session, rows):
    async def create_and_lock(session):
        first = await session.scalar(select(Iteration).limit(1))
        new = Iteration(name="New", start_date=first.start_date, end_date=first.end_date, calendar_id=first.calendar_id)
        started = AgentRun(actor_id=await session.scalar(select(AgentActor.id)))
        session.add_all([new, started])
        await session.flush()
        await session.execute(select(Iteration.id).where(Iteration.id == new.id).with_for_update())
        await session.execute(select(AgentRun.id).where(AgentRun.id == started.id).with_for_update())

    steps = {**rows, "create and lock": create_and_lock}
    assert await findings(db_session, steps, ["task for update", "create and lock"]) == []
    found = await findings(db_session, steps, ["task for update", "create and lock", "run"])
    assert [finding.rule for finding in found] == [RUN_AFTER_UPDATE]


@both_databases
async def test_a_lost_connection_ends_like_without_the_check(db_session, rows):
    async def lose_it(session):
        await (await session.connection()).invalidate()

    # The error is that of the request, not one of the check.
    with pytest.raises(PendingRollbackError, match="Can't reconnect until invalid transaction is rolled back"):
        await findings(db_session, {**rows, "lose it": lose_it}, ["task", "lose it", "iteration"])
    await db_session.rollback()
    assert await findings(db_session, rows, ["iteration", "task"]) == []


async def test_a_known_place_is_known_for_its_own_rule_only():
    source = {name: (lock_order.Path(APPLICATION) / "services" / name).read_text() for name, _ in lock_order.KNOWN}
    for (name, function), (rule, reason) in lock_order.KNOWN.items():
        assert f"async def {function}(" in source[name], "a place that is gone leaves the list"
        assert rule in {ITERATION_AFTER_TASK, PROJECT_AFTER_TASK, TASK_AFTER_HOLDER} and reason


def own_session(_factory):
    return database.get_db


def replaced_session(factory):
    async def replaced():
        async with factory() as session:
            async with command_transaction(session):
                yield session
    return replaced


def replaced_session_that_commits_itself(factory):
    async def replaced():
        async with factory() as session:
            yield session
            await session.commit()
    return replaced


@pytest.fixture
def request_findings(rows, db_session_factory, monkeypatch):
    """The findings of requests to a stand-in route that takes these steps, one request after the other."""
    monkeypatch.setattr(database, "async_session_maker", db_session_factory)

    async def send(*requests, get_session=own_session, signs_in=(), answer=None, path="/api/stand-in/1", around=None):
        async def plain(_background):
            return {}

        with lock_order.expected_findings() as found:
            for steps in requests:
                session = Annotated[AsyncSession, Depends(get_session(db_session_factory), scope="function")]
                space = {"BackgroundTasks": BackgroundTasks, "Database": session, "answer": answer or plain,
                         "steps": [rows[step] for step in steps]}
                exec(STAND_IN, space)  # noqa: S102 - the constant above
                sign_in = {"Database": session, "steps": [rows[step] for step in signs_in]}
                exec(SIGN_IN, sign_in)  # noqa: S102 - the constant above
                router = APIRouter()
                web = FastAPI(dependencies=[Depends(sign_in["enforce_http_authority"])])
                for template in ("/stand-in/{number}", "/stand-in/{number}/schedule/preview"):
                    router.post(template)(space["stand_in_request"])
                web.include_router(router, prefix="/api")
                if around is not None:
                    web.middleware("http")(around)
                async with httpx.AsyncClient(transport=httpx.ASGITransport(app=web), base_url="http://test") as client:
                    response = await client.post(path)
                assert response.status_code == (409 if "refuse" in steps else 200), response.text
        return found

    return send


@both_databases
@pytest.mark.parametrize("get_session", [own_session, replaced_session, replaced_session_that_commits_itself])
@pytest.mark.parametrize("holder", ["run", "agent", "assignment for update"])
async def test_a_task_that_is_left_to_the_commit_is_late_and_names_the_route(request_findings, holder, get_session):
    found = await request_findings([holder, "task left"], get_session=get_session)
    assert [(finding.rule, finding.row, finding.statement) for finding in found] == [(TASK_AFTER_HOLDER, "tasks", "UPDATE tasks")]
    assert found[0].route.startswith(NAMED) and found[0].route.endswith(" stand_in_request")
    assert "stand_in" not in found[0].place, "the route function had returned"


@both_databases
@pytest.mark.parametrize("get_session", [own_session, replaced_session, replaced_session_that_commits_itself])
@pytest.mark.parametrize("requests", [
    [["task left"]],
    [["task", "run", "task left"]],
    [["agent share", "task left"]],
    [["task", "run left"]],
    # What a request held is gone when it has ended, and so is what it left when it is refused.
    [["run"], ["task left"]],
    [["run", "task left", "refuse"], ["task left"]],
], ids=lambda requests: " then ".join("+".join(steps) for steps in requests))
async def test_a_commit_in_the_right_order_is_left_alone(request_findings, requests, get_session):
    assert await request_findings(*requests, get_session=get_session) == []


@both_databases
async def test_a_preview_locks_what_it_gives_back_at_its_end(request_findings):
    found = await request_findings(["run", "task left"], path="/api/stand-in/1/schedule/preview")
    assert [(finding.rule, finding.row) for finding in found] == [(TASK_AFTER_HOLDER, "tasks")]
    assert found[0].route.startswith("POST /api/stand-in/{number}/schedule/preview in app/routers/stand_in.py:")


@both_databases
@pytest.mark.parametrize("moment", ["before the route", "after the route", "started task", "second session", "stream", "background"])
async def test_every_other_moment_of_a_request_counts(request_findings, rows, db_session_factory, moment):
    async def wrong_order():
        async with db_session_factory() as session:
            await rows["run"](session)
            await rows["task"](session)
            await session.rollback()

    async def around(request, call_next):
        if moment == "before the route":
            await wrong_order()
        response = await call_next(request)
        if moment == "after the route":
            await wrong_order()
        return response

    async def answer(background):
        if moment == "started task":
            await asyncio.create_task(wrong_order())
        elif moment == "second session":
            await wrong_order()
        elif moment == "background":
            background.add_task(wrong_order)
        elif moment == "stream":
            async def content():
                await wrong_order()
                yield b""
            return StreamingResponse(content())
        return {}

    found = await request_findings([], answer=answer, around=around)
    assert [(finding.rule, finding.row) for finding in found] == [(TASK_AFTER_HOLDER, "tasks")]
    # The route is not known before the request reaches it.
    assert found[0].route.startswith("POST /api/stand-in/1" if moment == "before the route" else NAMED)


@both_databases
async def test_the_sign_in_may_take_only_the_locks_that_are_named(request_findings, rows):
    named = ["planning", "agent share", "agent key share"]
    assert await request_findings(["task"], signs_in=named) == []
    # What the sign-in took does not count for the route either.
    found = await request_findings(["task", "planning"], signs_in=named)
    assert [finding.rule for finding in found] == [PLANNING_AFTER_TASK]
    for step, row in (("task", "tasks"), ("agent", "agent_actors"), ("project for share", "projects"), ("names the run", "agent_runs")):
        found = await request_findings([], signs_in=[step])
        assert {finding.rule for finding in found} == {NOT_COUNTED} and row in {finding.row for finding in found}, step
        assert all(finding.route.startswith(NAMED) and str(finding) for finding in found)


@both_databases
async def test_a_lock_that_the_check_would_leave_out_of_a_request_is_found(request_findings, monkeypatch):
    monkeypatch.setattr(lock_order, "_counted", lambda _frames: None)
    # The planning lock too: the sign-in may take it, the route may not take it unseen.
    found = await request_findings(["planning", "task left"])
    assert {(finding.rule, finding.row) for finding in found} == {(NOT_COUNTED, "planning_state"), (NOT_COUNTED, "tasks")}
    assert all(finding.route.startswith(NAMED) for finding in found)


@both_databases
async def test_the_real_sign_in_takes_exactly_the_locks_that_are_named(db_session, db_session_factory, actor_factory, monkeypatch):
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "trusted_local")
    monkeypatch.setattr(database, "async_session_maker", db_session_factory)
    get_settings.cache_clear()
    db_session.add(PlanningState(id=1, revision=0))
    for role in ("pm", "worker"):
        await actor_factory(role=role, scopes='["admin"]', api_key_hash=hash_api_key(f"sign-in-{role}"))
    await db_session.commit()
    monkeypatch.setattr(lock_order, "NOT_COUNTED_AT_SIGN_IN", {})
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=workchord), base_url="http://localhost:8001") as client:
        with lock_order.expected_findings() as found:
            for role in ("pm", "worker"):
                # The first contact of each agent. The body is refused, so the sign-in is all that runs.
                response = await client.post("/api/agent/tasks/1/events", headers={"X-Agent-API-Key": f"sign-in-{role}"}, json={})
                assert response.status_code == 422, response.text
    get_settings.cache_clear()
    assert {finding.rule for finding in found} == {NOT_COUNTED}
    assert {(finding.row, finding.statement) for finding in found} == {
        ("planning_state", "UPDATE planning_state"), ("planning_state", "INSERT planning_state"),
        ("agent_actors", "SELECT agent_actors FOR SHARE"), ("agent_actors", "INSERT INTO principals")}
