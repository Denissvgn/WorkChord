"""A refused start names the first task in the dependency chain that is blocked for its own reason."""

from datetime import date

import pytest

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.task import Task, TaskDependency
from app.models.task_postponement import TaskPostponement, TaskReactivationRequirement
from app.services.task_bulk_operation_service import TaskBulkOperationService
from app.schemas.task import TaskCreate
from app.services.delivery_dependency_service import DeliveryDependencyService
from app.services.task_domain_service import TaskDomainService
from app.services.task_root_blocker_service import MAX_CHAIN_DEPTH, TaskRootBlockerService
from app.services.task_service import TaskService
from app.utils.time import utc_now
from tests.test_delivery_merge_prerequisites import accept, observe
from tests.test_delivery_scenarios import delivery_store  # noqa: F401


async def chain(db, scenario, *, dated_middle=True):
    """Return (prerequisite, middle, last): last depends on middle, which depends on prerequisite."""
    tasks = TaskService(db)
    project = scenario.projects[0]
    prerequisite = await tasks.create(None, TaskCreate(title="Deliver component", project_id=project))
    middle = await tasks.create(None, TaskCreate(title="Integrate component", project_id=project))
    last = await tasks.create(None, TaskCreate(title="Release component", project_id=project))
    for task in (prerequisite, middle, last):
        task.start_date, task.end_date = date(2026, 2, 2), date(2026, 2, 3)
    if not dated_middle:
        middle.start_date = middle.end_date = None
    db.add(TaskDependency(task_id=last.id, depends_on_id=middle.id))
    await db.commit()
    return prerequisite, middle, last


async def refusal(db, task):
    with pytest.raises(ValueError) as caught:
        await TaskService(db).change_status(task.id, "active", expected_version=task.version)
    return str(caught.value)


def start_blocker(actions):
    return next(blocker for action in actions.actions if action.action == "start_manual"
                for blocker in action.blockers if blocker.code == "dependencies_incomplete")


async def assert_root(db, middle, last, code, *, mentions):
    middle_id, last_id = middle.id, last.id
    message = await refusal(db, last)
    assert message.startswith("Cannot change status: dependency 'Integrate component' is not complete")
    assert f"Root blocker: task {middle_id} 'Integrate component' ({code})" in message
    assert mentions in message
    root = start_blocker(await TaskDomainService(db).allowed_actions(last_id, root_blocker=True)).root_blocker
    assert (root.task_id, root.title, root.code) == (middle_id, "Integrate component", code)
    assert root.message and mentions in root.next_action


async def test_stale_acceptance_on_closed_prerequisite_is_the_root(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        prerequisite, middle, last = await chain(db, scenario)
        prerequisite.status, prerequisite.accepted_at, prerequisite.accepted_version = "closed", utc_now(), prerequisite.version
        await db.commit()
        await DeliveryDependencyService(db).add(middle.id, "task", prerequisite.id, middle.version, "main")
        await assert_root(db, middle, last, "prerequisite_acceptance_required", mentions=f"Reopen task {prerequisite.id}")


async def test_unobserved_merge_is_the_root(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        prerequisite, middle, last = await chain(db, scenario)
        await observe(db, prerequisite, 51, status=None, merge=False)
        await accept(db, prerequisite)
        await DeliveryDependencyService(db).add(middle.id, "task", prerequisite.id, middle.version, "main")
        await assert_root(db, middle, last, "prerequisite_merge_not_observed", mentions="catch-up")


async def test_missing_dates_are_the_root(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        _, middle, last = await chain(db, scenario, dated_middle=False)
        await assert_root(db, middle, last, "execution_dates_missing", mentions="Add it to an iteration")


async def test_unblocked_chain_ends_at_the_incomplete_task_and_does_not_change_what_blocks(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        _, middle, last = await chain(db, scenario)
        middle_id, last_id = middle.id, last.id
        root = await TaskRootBlockerService(db).root_blocker(last_id)
        assert (root["task_id"], root["code"]) == (middle_id, "dependency_not_complete")
        assert "Root blocker" in await refusal(db, last)
        assert await TaskRootBlockerService(db).root_blocker(middle_id) is None


async def test_cycles_and_long_chains_end_the_walk(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        _, middle, last = await chain(db, scenario)
        middle_id, last_id = middle.id, last.id
        db.add(TaskDependency(task_id=middle_id, depends_on_id=last_id))
        await db.commit()
        assert (await TaskRootBlockerService(db).root_blocker(last_id))["task_id"] == middle_id
        tasks = TaskService(db)
        previous = await tasks.create(None, TaskCreate(title="Head", project_id=scenario.projects[0]))
        head = previous
        links = []
        for index in range(MAX_CHAIN_DEPTH + 5):
            item = await tasks.create(None, TaskCreate(title=f"Link {index}", project_id=scenario.projects[0]))
            item.start_date, item.end_date = date(2026, 2, 2), date(2026, 2, 3)
            db.add(TaskDependency(task_id=previous.id, depends_on_id=item.id))
            links.append(item)
            previous = item
        await db.commit()
        # The walk stops at the depth limit instead of following the whole chain.
        assert (await TaskRootBlockerService(db).root_blocker(head.id))["task_id"] == links[MAX_CHAIN_DEPTH - 1].id


async def three(db, scenario):
    """(first, second, last): last depends on both first and second, in that order."""
    tasks = TaskService(db)
    first = await tasks.create(None, TaskCreate(title="First", project_id=scenario.projects[0]))
    second = await tasks.create(None, TaskCreate(title="Second", project_id=scenario.projects[0]))
    last = await tasks.create(None, TaskCreate(title="Last", project_id=scenario.projects[0]))
    for task in (first, second, last):
        task.start_date, task.end_date = date(2026, 2, 2), date(2026, 2, 3)
    db.add_all([TaskDependency(task_id=last.id, depends_on_id=first.id), TaskDependency(task_id=last.id, depends_on_id=second.id)])
    await db.commit()
    return first, second, last


async def test_branch_with_its_own_reason_beats_a_generic_leaf(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first, second, last = await three(db, scenario)
        first.status = "active"
        second.start_date = second.end_date = None
        await db.commit()
        root = await TaskRootBlockerService(db).root_blocker(last.id)
        assert (root["task_id"], root["code"]) == (second.id, "execution_dates_missing")


@pytest.mark.parametrize("reason", ["blocked", "postponed", "postponed_requirement", "deferred", "canceled"])
async def test_stopped_dependencies_are_their_own_reason(delivery_store, reason):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first, _, last = await three(db, scenario)
        first_id, last_id = first.id, last.id
        if reason == "blocked":
            first.blocked_reason = "Waiting for vendor"
        elif reason.startswith("postponed"):
            first.status = "postponed"
            if reason == "postponed_requirement":
                db.add(TaskPostponement(task_id=first_id, from_status="planned", reason="Paused", task_version=first.version))
                await db.flush()
                postponement = await db.scalar(select(TaskPostponement).where(TaskPostponement.task_id == first_id))
                db.add(TaskReactivationRequirement(postponement_id=postponement.id, task_id=first_id, position=0,
                    kind="owner_decision", description="Owner approves scope"))
        elif reason == "deferred":
            first.is_deferred = True
        else:
            first.canceled_at = utc_now()
        await db.commit()
        root = await TaskRootBlockerService(db).root_blocker(last_id)
        expected = {"blocked": "task_blocked", "postponed": "task_postponed", "postponed_requirement": "task_postponed",
                    "deferred": "task_deferred", "canceled": "task_canceled"}[reason]
        assert (root["task_id"], root["code"]) == (first_id, expected)
        if reason == "postponed_requirement":
            assert "Owner approves scope" in root["next_action"]
        ru = await TaskRootBlockerService(db).root_blocker(last_id, language="ru")
        assert ru["message"] != root["message"]


async def test_summary_dependency_descends_into_incomplete_children(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        tasks = TaskService(db)
        project = scenario.projects[0]
        parent = await tasks.create(None, TaskCreate(title="Parent", project_id=project))
        child = await tasks.create(None, TaskCreate(title="Child", project_id=project, parent_id=parent.id))
        last = await tasks.create(None, TaskCreate(title="Last", project_id=project))
        child.start_date = child.end_date = None
        last.start_date, last.end_date = date(2026, 2, 2), date(2026, 2, 3)
        db.add(TaskDependency(task_id=last.id, depends_on_id=parent.id))
        await db.commit()
        child_id, last_id = child.id, last.id
        root = await TaskRootBlockerService(db).root_blocker(last_id)
        assert (root["task_id"], root["code"]) == (child_id, "execution_dates_missing")


async def test_walk_runs_only_for_single_task_reads_and_refusals(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        _, middle, last = await chain(db, scenario, dated_middle=False)
        plain = start_blocker(await TaskDomainService(db).allowed_actions(last.id))
        assert plain.root_blocker is None
        assert start_blocker(await TaskDomainService(db).allowed_actions(last.id, root_blocker=True)).root_blocker.task_id == middle.id


async def test_bulk_status_change_names_the_root_blocker(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        _, middle, last = await chain(db, scenario, dated_middle=False)
        middle_id, last_id = middle.id, last.id
        loaded = await db.scalar(select(Task).where(Task.id == last_id).options(
            selectinload(Task.dependencies).selectinload(TaskDependency.depends_on)).execution_options(populate_existing=True))
        error = await TaskBulkOperationService(db)._status_transition_error(loaded, "active", "en")
        assert f"Root blocker: task {middle_id} 'Integrate component' (execution_dates_missing)" in error
