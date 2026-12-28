"""The check of tests/support/lock_order.py finds a wrong order, names the route, and leaves right orders alone."""

import pytest
from sqlalchemy import select, update

from app.models.identity import CommandAudit
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.task import Task
from app.models.capacity import PlanningState
from app.models.execution_usage import ExecutionUsageRecord
from tests.support import lock_order
from tests.support.both_databases import both_databases, both_databases_session_factory  # noqa: F401
from tests.support.lock_order import (
    APPLICATION, ITERATION_AFTER_TASK, PLANNING_AFTER_TASK, PROJECT_AFTER_TASK, PROJECT_BEFORE_TASK,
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
    db_session.add_all([project, second, PlanningState(id=1, revision=0)])
    await db_session.commit()
    task_id, project_id, first_id, second_id = task.id, project.id, first.id, second.id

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
        "task": run(select(Task.id).where(Task.id == task_id).with_for_update(key_share=True)),
        "task write": run(update(Task).where(Task.id == task_id).values(version=Task.version + 1)),
        "names the project": add(lambda: CommandAudit(action="test", source="test", correlation_id="test", project_id=project_id, details={})),
        "names both": add(usage),
        "project for no key update": run(select(Project.id).where(Project.id == project_id).with_for_update(key_share=True)),
        "project for update": run(select(Project.id).where(Project.id == project_id).with_for_update()),
        "project for share": run(select(Project.id).where(Project.id == project_id).with_for_update(read=True)),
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


async def test_a_known_place_is_known_for_its_own_rule_only():
    source = {name: (lock_order.Path(APPLICATION) / "services" / name).read_text() for name, _ in lock_order.KNOWN}
    for (name, function), (rule, reason) in lock_order.KNOWN.items():
        assert f"async def {function}(" in source[name], "a place that is gone leaves the list"
        assert rule in {ITERATION_AFTER_TASK, PROJECT_AFTER_TASK} and reason
