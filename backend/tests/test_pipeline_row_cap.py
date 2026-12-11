"""The agent pipeline row cap counts only the tasks the pipeline can show."""

import pytest

from app.models.task import Task
from app.query_limits import CollectionLimitExceededError, MAX_BOUNDED_LIST_ITEMS
from app.schemas.agent import AgentPipelinePageQuery
from app.services.agent_service import AgentService
from app.services.pipeline_read_service import InvalidPipelineCursor, PipelineReadService
from app.services.task_service import TaskService
from tests.test_delivery_scenarios import delivery_store  # noqa: F401


def pipeline_ids(pipeline):
    return {item.id for column in pipeline.values() for item in column}


async def add_tasks(db, template, count, **values):
    tasks = [Task(title=f"Task {n}", project_id=template.project_id,
                  iteration_id=template.iteration_id, status="planned", **values) for n in range(count)]
    db.add_all(tasks)
    await db.flush()
    return tasks


async def test_subtasks_of_deferred_parents_do_not_count_toward_the_pipeline_cap(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        template = await db.get(Task, scenario.tasks["parent"])
        # A deferred parent with direct subtasks, and one whose deferral reaches its grandchildren.
        direct, deep = await add_tasks(db, template, 2, is_deferred=True)
        [middle] = await add_tasks(db, template, 1, parent_id=deep.id)
        hidden = await add_tasks(db, template, MAX_BOUNDED_LIST_ITEMS // 2 + 1, parent_id=direct.id)
        hidden += await add_tasks(db, template, MAX_BOUNDED_LIST_ITEMS // 2 + 1, parent_id=middle.id)
        shown = await add_tasks(db, template, 3)
        await db.commit()
        hidden_ids = {task.id for task in [direct, deep, middle, *hidden]}
        shown_ids = {task.id for task in shown}
    assert len(hidden_ids) > MAX_BOUNDED_LIST_ITEMS

    async with factory() as db:
        ids = pipeline_ids(await AgentService(db).get_pipeline())
    assert shown_ids <= ids
    assert not hidden_ids & ids
    assert scenario.tasks["nested"] in ids


async def test_more_shown_tasks_than_the_cap_still_refuses(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        template = await db.get(Task, scenario.tasks["parent"])
        await add_tasks(db, template, MAX_BOUNDED_LIST_ITEMS + 1)
        await db.commit()
    async with factory() as db:
        with pytest.raises(CollectionLimitExceededError):
            await AgentService(db).get_pipeline()


async def test_pipeline_pages_are_complete_and_scope_bound_above_legacy_cap(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        template = await db.get(Task, scenario.tasks["parent"])
        visible = await add_tasks(db, template, 501, priority=2, tags='["pipeline-example"]')
        [hidden] = await add_tasks(db, template, 1, priority=1, is_deferred=True, tags='["pipeline-example"]')
        ids = [task.id for task in visible]
        hidden_id = hidden.id
        await db.commit()
    async with factory() as db:
        reader = PipelineReadService(db, TaskService(db))
        query = AgentPipelinePageQuery(stage="needs_definition", limit=100, label_slugs=["pipeline-example"])
        page = await reader.page(query)
        assert page.counts["needs_definition"] == 501
        assert page.next_cursor is not None
        with pytest.raises(InvalidPipelineCursor):
            await reader.page(query.model_copy(update={"cursor": page.next_cursor, "search": "different query"}))
        seen = [item.id for item in page.items]
        while page.next_cursor is not None:
            page = await reader.page(query.model_copy(update={"cursor": page.next_cursor}))
            seen.extend(item.id for item in page.items)
        assert seen == ids
        assert hidden_id not in seen
        search = await reader.page(query.model_copy(update={"search": "Task 500"}))
        assert [item.id for item in search.items] == ids[-1:]
