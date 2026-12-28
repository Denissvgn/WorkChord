"""The check of tests/support/lock_order.py finds a wrong order, names the route, and leaves right orders alone."""

import pytest
from sqlalchemy import delete, select, update
from sqlalchemy.exc import PendingRollbackError

from app.models.agent import AgentActor, AgentRun, AgentRunEvent
from app.models.identity import CommandAudit
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.task import Task
from app.models.capacity import PlanningState
from app.models.execution_usage import ExecutionUsageRecord
from tests.support import lock_order
from tests.support.both_databases import both_databases, both_databases_session_factory  # noqa: F401
from tests.support.lock_order import (
    APPLICATION, ITERATION_AFTER_TASK, PLANNING_AFTER_TASK, PROJECT_AFTER_TASK, PROJECT_BEFORE_TASK, RUN_AFTER_UPDATE,
)

# A route that only this module has: the check knows a request by the file that its code is in.
STAND_IN = compile("""
async def stand_in_route(session, steps):
    for step in steps:
        await step(session)
""", APPLICATION + "routers/stand_in.py", "exec")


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
    db_session.add(run_row)
    await db_session.commit()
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

    def usage():
        return ExecutionUsageRecord(original_run_id=1, run_identity="r", original_task_id=task_id, project_id=project_id,
                                    iteration_id=first_id, report_id="r", sequence=1, digest="d", payload={})

    def iteration(row, **strength):
        return run(select(Iteration.id).where(Iteration.id == row).with_for_update(**strength))

    return {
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
    }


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
    ["run", "task for update"],
    ["run", "task for update", "run write"],
    ["task for update", "agent for update", "new run"],
    ["task", "iteration nowait"],
    ["task", "iteration nowait", "iteration"],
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
        assert rule in {ITERATION_AFTER_TASK, PROJECT_AFTER_TASK} and reason
