"""A PM agent reopens closed work with the reopen command, which checks manage; nothing else loosens."""

import json

import httpx
import pytest
import pytest_asyncio
from mcp.server.fastmcp.exceptions import ToolError
from sqlalchemy import select

from app import mcp_server
from app.authority import internal_authority
from app.main import app
from app.models.agent import AgentActor, TaskEvent
from app.models.identity import CommandAudit, Principal, ProjectMembership
from app.models.task import Task
from app.models.task_brief import TaskReviewRecord
from app.models.task_status_log import TaskStatusLog
from app.services.agent_service import hash_api_key
from app.services.task_review_projection import has_current_acceptance
from app.services.task_status_service import TaskStatusService
from tests.test_acceptance_attribution import historical_acceptance
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)
from tests.test_managed_authority import managed_store  # noqa: F401  (fixture)

PM_SCOPES = ["planning:read", "planning:write", "tasks:read", "tasks:write"]
KEY = "reopen-agent-key"


def client(**headers):
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test", headers=headers)


async def add_agent(factory, *, scopes, role=None, project_id=None, agent_role="pm"):
    async with factory() as db:
        actor = AgentActor(name="reopen-agent", display_name="Reopen agent", role=agent_role, enabled=True,
                           api_key_hash=hash_api_key(KEY), scopes=json.dumps(scopes))
        db.add(actor)
        await db.flush()
        principal = Principal(kind="agent", display_name=actor.display_name, agent_actor_id=actor.id)
        db.add(principal)
        await db.flush()
        if role is not None:
            db.add(ProjectMembership(principal_id=principal.id, project_id=project_id, role=role))
        await db.commit()
        return principal.id


async def closed_task(factory, scenario):
    """The scenario's closed leaf, recorded as accepted at its current version."""
    async with factory() as db:
        with internal_authority(db):
            task = await db.get(Task, scenario.tasks["closed_low"])
            assert task.status == "closed" and task.parent_id is None
            task.accepted_version = task.version
            await db.commit()
            return task.id, task.version


def reopen_body(version):
    return {"action": "reopen", "expected_version": version, "reason": "Acceptance no longer matches the version"}


async def task_state(factory, task_id):
    async with factory() as db:
        with internal_authority(db):
            task = await db.get(Task, task_id)
            return task.status, task.accepted_version


@pytest_asyncio.fixture
async def stale_reopen_tree(managed_store):
    factory, scenario, _, principal_ids = managed_store
    async with factory() as db:
        leaf = await db.get(Task, scenario.tasks["closed_low"])
        summary = dict(project_id=leaf.project_id, iteration_id=leaf.iteration_id, status="closed",
                       priority=leaf.priority, is_summary=True, effort_hours=0)
        root = Task(title="Delivery summary", **summary)
        parent = Task(title="Component summary", parent=root, **summary)
        db.add(parent)
        await db.flush()
        leaf.parent_id = parent.id
        for task in (leaf, parent, root):
            db.add(TaskStatusLog(task_id=task.id, from_status="resolved", to_status="closed",
                                 triggered_by="user" if task is leaf else "auto"))
        review = await historical_acceptance(db, leaf, principal_ids[0])
        assert await has_current_acceptance(db, leaf)
        leaf.version += 1
        await db.commit()
        assert not await has_current_acceptance(db, leaf)
        return {task.id: task.version for task in (leaf, parent, root)}, review.id


async def assert_tree_still_closed(factory, versions, review_id):
    async with factory() as db:
        review = await db.get(TaskReviewRecord, review_id)
        for task_id, version in versions.items():
            task = await db.get(Task, task_id)
            assert (task.status, task.version, task.accepted_version) == (
                "closed", version, review.task_version if task_id == review.task_id else None,
            )
        logs = (await db.scalars(select(TaskStatusLog).where(TaskStatusLog.task_id.in_(versions)))).all()
        assert sorted((log.task_id, log.to_status) for log in logs) == sorted((task_id, "closed") for task_id in versions)


async def test_a_pm_agent_reopens_a_closed_task_over_rest(managed_store):
    factory, scenario, _, _ = managed_store
    await add_agent(factory, scopes=PM_SCOPES, role="manager", project_id=scenario.projects[0])
    task_id, version = await closed_task(factory, scenario)
    async with client(**{"X-Agent-API-Key": KEY}) as pm:
        reopened = await pm.post(f"/api/tasks/{task_id}/commands", json=reopen_body(version))
        assert reopened.status_code == 200, reopened.text
    assert await task_state(factory, task_id) == ("active", None)


async def test_a_planning_pm_reopens_a_stale_leaf_and_its_ancestors(managed_store, stale_reopen_tree):
    factory, scenario, _, principal_ids = managed_store
    project_id = scenario.projects[0]
    pm_id = await add_agent(factory, scopes=["planning:read", "planning:write"], role="manager", project_id=project_id)
    versions, review_id = stale_reopen_tree
    leaf_id, parent_id, root_id = versions
    correlation = "reopen-stale-leaf"
    async with client(**{"X-Agent-API-Key": KEY, "X-Correlation-ID": correlation}) as pm:
        reopened = await pm.post(f"/api/tasks/{leaf_id}/commands", json=reopen_body(versions[leaf_id]))
        assert reopened.status_code == 200, reopened.text
        assert reopened.json()["status"] == "active"
    async with factory() as db:
        leaf = await db.get(Task, leaf_id)
        parent = await db.get(Task, parent_id)
        root = await db.get(Task, root_id)
        assert (leaf.parent_id, parent.parent_id, root.parent_id) == (parent_id, root_id, None)
        assert parent.is_summary and root.is_summary
        for task in (leaf, parent, root):
            assert (task.status, task.version) == ("active", versions[task.id] + 1)
            assert (task.accepted_at, task.accepted_by_principal_id, task.accepted_version) == (None, None, None)
            logs = (await db.scalars(select(TaskStatusLog).where(TaskStatusLog.task_id == task.id)
                                        .order_by(TaskStatusLog.id))).all()
            assert [(log.from_status, log.to_status) for log in logs] == [("resolved", "closed"), ("closed", "active")]
            assert logs[-1].triggered_by == ("user" if task.id == leaf_id else "auto")
        review = await db.get(TaskReviewRecord, review_id)
        assert (review.task_id, review.principal_id, review.verdict, review.task_version) == (
            leaf_id, principal_ids[0], "accept", versions[leaf_id] - 1,
        )
        audits = (await db.scalars(select(CommandAudit).where(
            CommandAudit.correlation_id == correlation, CommandAudit.action.like("tasks:%")))).all()
        assert sorted(row.details["entity_id"] for row in audits) == sorted(versions)
        assert all(row.principal_id == pm_id and row.project_id == project_id and row.source == "rest"
                   and row.action == "tasks:manage" and "status" in row.details["changed_fields"] for row in audits)
        events = (await db.scalars(select(TaskEvent).where(TaskEvent.correlation_id == correlation))).all()
        assert {(event.task_id, event.event_type, event.actor_type) for event in events} == {
            (leaf_id, "task_reopen", "agent"), (parent_id, "status_changed", "auto"), (root_id, "status_changed", "auto"),
        }
        assert all(json.loads(event.payload)["principal_id"] == pm_id for event in events)


async def test_a_pm_agent_reopens_a_closed_task_over_mcp(managed_store):
    factory, scenario, _, _ = managed_store
    await add_agent(factory, scopes=PM_SCOPES, role="manager", project_id=scenario.projects[0])
    task_id, version = await closed_task(factory, scenario)
    mcp_server.set_mcp_session_factory(factory)
    token = mcp_server._http_agent_key.set(KEY)
    try:
        await mcp_server.mcp.call_tool("agent_apply_task_command", {"task_id": task_id, "payload": reopen_body(version)})
    finally:
        mcp_server._http_agent_key.reset(token)
        mcp_server.reset_mcp_session_factory()
    assert await task_state(factory, task_id) == ("active", None)


@pytest.mark.parametrize(("scopes", "role", "agent_role"), [
    (PM_SCOPES, "executor", "pm"),
    (PM_SCOPES, "editor", "pm"),
    (["planning:read", "tasks:read", "tasks:write"], "manager", "pm"),
    (["tasks:read", "tasks:write", "work:execute"], "executor", "worker"),
    (PM_SCOPES, None, "pm"),
])
async def test_agents_without_manage_are_refused_reopen(managed_store, stale_reopen_tree, scopes, role, agent_role):
    factory, scenario, _, _ = managed_store
    await add_agent(factory, scopes=scopes, role=role, project_id=scenario.projects[0], agent_role=agent_role)
    versions, review_id = stale_reopen_tree
    task_id = next(iter(versions))
    async with client(**{"X-Agent-API-Key": KEY}) as agent:
        refused = await agent.post(f"/api/tasks/{task_id}/commands", json=reopen_body(versions[task_id]))
        assert refused.status_code in {403, 404}, refused.text
    await assert_tree_still_closed(factory, versions, review_id)


async def test_a_pm_agent_in_another_project_cannot_reopen(managed_store, stale_reopen_tree):
    factory, scenario, _, _ = managed_store
    await add_agent(factory, scopes=PM_SCOPES, role="manager", project_id=scenario.projects[1])
    versions, review_id = stale_reopen_tree
    task_id = next(iter(versions))
    async with client(**{"X-Agent-API-Key": KEY}) as pm:
        refused = await pm.post(f"/api/tasks/{task_id}/commands", json=reopen_body(versions[task_id]))
        assert refused.status_code in {403, 404}, refused.text
    await assert_tree_still_closed(factory, versions, review_id)


async def test_reopen_rolls_back_when_an_active_sibling_already_drives_the_parent(managed_store, stale_reopen_tree):
    factory, scenario, _, principal_ids = managed_store
    await add_agent(factory, scopes=["planning:read", "planning:write"], role="manager", project_id=scenario.projects[0])
    versions, review_id = stale_reopen_tree
    leaf_id, parent_id, _ = versions
    async with factory() as db:
        leaf = await db.get(Task, leaf_id)
        sibling = Task(title="Active sibling", project_id=leaf.project_id, iteration_id=leaf.iteration_id,
                       parent_id=parent_id, priority=leaf.priority, status="active")
        db.add(sibling)
        await db.commit()
        sibling_id, sibling_version = sibling.id, sibling.version
        accepted_at = leaf.accepted_at
        parent = await db.get(Task, parent_id)
        assert parent.status == "closed"
        assert TaskStatusService.derive_parent_status([leaf.status, sibling.status]) == "active"

    correlation = "reopen-with-active-sibling"
    async with client(**{"X-Agent-API-Key": KEY, "X-Correlation-ID": correlation}) as pm:
        refused = await pm.post(f"/api/tasks/{leaf_id}/commands", json=reopen_body(versions[leaf_id]))
        assert refused.status_code == 403, refused.text
        assert refused.json()["detail"]["code"] == "permission_denied"

    await assert_tree_still_closed(factory, versions, review_id)
    async with factory() as db:
        leaf = await db.get(Task, leaf_id)
        assert (leaf.accepted_at, leaf.accepted_by_principal_id) == (accepted_at, principal_ids[0])
        review = await db.get(TaskReviewRecord, review_id)
        assert (review.task_id, review.principal_id, review.verdict, review.task_version) == (
            leaf_id, principal_ids[0], "accept", versions[leaf_id] - 1,
        )
        sibling = await db.get(Task, sibling_id)
        assert (sibling.parent_id, sibling.status, sibling.version) == (parent_id, "active", sibling_version)
        assert await db.scalar(select(CommandAudit.id).where(CommandAudit.correlation_id == correlation)) is None
        assert await db.scalar(select(TaskEvent.id).where(TaskEvent.correlation_id == correlation)) is None


@pytest.mark.parametrize("supplied_child", [None, "unrelated_child", "reopened_leaf"])
async def test_an_unrelated_rollup_is_refused_and_rolls_back_the_reopen(managed_store, stale_reopen_tree, monkeypatch, supplied_child):
    factory, scenario, _, _ = managed_store
    await add_agent(factory, scopes=PM_SCOPES, role="manager", project_id=scenario.projects[0])
    versions, review_id = stale_reopen_tree
    leaf_id, parent_id, root_id = versions
    unrelated_id = scenario.tasks["parent"]
    unrelated_child_id = scenario.tasks["nested"]
    async with factory() as db:
        unrelated = await db.get(Task, unrelated_id)
        nested = await db.get(Task, unrelated_child_id)
        unrelated.status, unrelated.is_summary = "closed", True
        unrelated.priority, unrelated.effort_hours = nested.priority, 0
        nested.status = "active"
        unrelated_version = unrelated.version
        await db.commit()

    reconcile = TaskStatusService.reconcile_parent_chain
    supplied_id = {None: None, "unrelated_child": unrelated_child_id, "reopened_leaf": leaf_id}[supplied_child]

    async def reconcile_with_unrelated_parent(service, task_id, **kwargs):
        await reconcile(service, task_id, **kwargs)
        if task_id == parent_id:
            assert (await service.db.get(Task, root_id)).status == "active"
            await reconcile(service, unrelated_id, commit=False, reopened_task_id=supplied_id)

    monkeypatch.setattr(TaskStatusService, "reconcile_parent_chain", reconcile_with_unrelated_parent)
    correlation = "reopen-with-unrelated-rollup"
    async with client(**{"X-Agent-API-Key": KEY, "X-Correlation-ID": correlation}) as pm:
        refused = await pm.post(f"/api/tasks/{leaf_id}/commands", json=reopen_body(versions[leaf_id]))
        assert refused.status_code == 403, refused.text
        assert refused.json()["detail"]["code"] == "permission_denied"
    await assert_tree_still_closed(factory, versions, review_id)
    async with factory() as db:
        unrelated = await db.get(Task, unrelated_id)
        assert (unrelated.status, unrelated.version) == ("closed", unrelated_version)
        assert await db.scalar(select(CommandAudit.id).where(CommandAudit.correlation_id == correlation)) is None
        assert await db.scalar(select(TaskEvent.id).where(TaskEvent.correlation_id == correlation)) is None


async def test_direct_lifecycle_edits_still_require_execution_or_review(managed_store, stale_reopen_tree):
    factory, scenario, _, _ = managed_store
    await add_agent(factory, scopes=PM_SCOPES, role="manager", project_id=scenario.projects[0])
    versions, review_id = stale_reopen_tree
    task_id, parent_id, _ = versions
    planned_id, resolved_id = scenario.tasks["planned"], scenario.tasks["resolved"]
    async with factory() as db:
        planned_version = (await db.get(Task, planned_id)).version
        resolved_version = (await db.get(Task, resolved_id)).version
    async with client(**{"X-Agent-API-Key": KEY}) as pm:
        for closed_id in (task_id, parent_id):
            moved = await pm.put(f"/api/tasks/{closed_id}/status",
                                 json={"status": "active", "expected_version": versions[closed_id]})
            assert moved.status_code == 403, moved.text
        parent_reopen = await pm.post(f"/api/tasks/{parent_id}/commands", json=reopen_body(versions[parent_id]))
        assert parent_reopen.status_code == 409, parent_reopen.text
        assert parent_reopen.json()["detail"]["code"] == "composite_task"
        started = await pm.put(f"/api/tasks/{planned_id}/status",
                               json={"status": "active", "expected_version": planned_version})
        assert started.status_code == 403, started.text
        accepted = await pm.put(f"/api/tasks/{resolved_id}/status",
                                json={"status": "closed", "expected_version": resolved_version})
        assert accepted.status_code == 403, accepted.text
        assert accepted.json()["detail"]["code"] == "independent_review_required"
    await assert_tree_still_closed(factory, versions, review_id)
    async with factory() as db:
        planned, resolved = await db.get(Task, planned_id), await db.get(Task, resolved_id)
        assert (planned.status, planned.version) == ("planned", planned_version)
        assert (resolved.status, resolved.version) == ("resolved", resolved_version)


def test_the_reopen_hold_names_the_pm_agent_and_no_execution_scope():
    from types import SimpleNamespace

    from app.services.delivery_dependency_service import reopen_step
    action, command = reopen_step(SimpleNamespace(id=42, version=7))
    assert "work:execute" not in action and "planning:write" in action
    assert command["payload"] == {"action": "reopen", "expected_version": 7,
                                  "reason": "Its acceptance no longer matches its current version; resubmit it for independent review."}
    assert command["mcp_arguments"] == {"task_id": 42, "payload": command["payload"]}
