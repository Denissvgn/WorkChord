"""The agent pipeline row cap counts only the tasks the pipeline can show."""

from urllib.parse import urlencode

import pytest

from app.models.agent import AgentActor
from app.models.task import Task
from app.query_limits import CollectionLimitExceededError, MAX_BOUNDED_LIST_ITEMS
from app.services.agent_service import AgentService, hash_api_key
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_team_pm_recovery import recovery_api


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


async def test_pipeline_pages_are_complete_and_scope_bound_above_legacy_cap(delivery_store, monkeypatch):
    factory, scenario, _ = delivery_store
    pm_key = "pipeline-paging-pm"
    async with factory() as db:
        template = await db.get(Task, scenario.tasks["parent"])
        db.add(AgentActor(name="pipeline-pm", display_name="Pipeline PM", role="pm",
                          api_key_hash=hash_api_key(pm_key), scopes='["planning:read"]', enabled=True))
        visible = await add_tasks(db, template, MAX_BOUNDED_LIST_ITEMS + 1, priority=2, tags='["pipeline-example"]')
        [hidden] = await add_tasks(db, template, 1, priority=1, is_deferred=True, tags='["pipeline-example"]')
        ids = [task.id for task in visible]
        hidden_id = hidden.id
        query = {"stage": "needs_definition", "limit": 100, "project_id": template.project_id,
                 "label_slugs": ["pipeline-example"]}
        await db.commit()

    tool, path = "agent_get_pipeline_page", "/api/agent/pipeline/page"
    async with recovery_api("rest", factory, monkeypatch) as rest:
        rest_page = await rest(tool, f"{path}?{urlencode(query, doseq=True)}", pm_key)

    async with recovery_api("mcp", factory, monkeypatch) as mcp:
        await mcp(tool, path, scenario.actor_keys[0], error="agent_permission_denied", tool_args={"query": query})
        page = await mcp(tool, path, pm_key, tool_args={"query": query})
        assert page == rest_page
        assert page["counts"]["needs_definition"] == len(ids)
        assert len(page["items"]) == 100
        assert page["next_cursor"] is not None

        different_scope = {**query, "cursor": page["next_cursor"], "search": "different query"}
        await mcp(tool, path, pm_key, error="Invalid Pipeline cursor", tool_args={"query": different_scope})
        await mcp(tool, path, pm_key, error="less than or equal to 100", tool_args={"query": {**query, "limit": 101}})

        seen = [item["id"] for item in page["items"]]
        for offset in range(100, len(ids), 100):
            page = await mcp(tool, path, pm_key, tool_args={"query": {**query, "cursor": page["next_cursor"]}})
            assert [item["id"] for item in page["items"]] == ids[offset:offset + 100]
            seen.extend(item["id"] for item in page["items"])
        assert page["next_cursor"] is None
        assert seen == ids
        assert hidden_id not in seen

        search = await mcp(tool, path, pm_key, tool_args={"query": {**query, "search": f"Task {len(ids) - 1}"}})
        assert [item["id"] for item in search["items"]] == ids[-1:]
