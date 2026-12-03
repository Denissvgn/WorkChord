"""A refused start names the first task in the dependency chain that is blocked for its own reason."""

from datetime import date

import pytest

from app.models.task import TaskDependency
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
    root = start_blocker(await TaskDomainService(db).allowed_actions(last_id)).root_blocker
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
        await assert_root(db, middle, last, "execution_dates_missing", mentions="Auto-Schedule")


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
