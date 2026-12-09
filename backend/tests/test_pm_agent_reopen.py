"""A PM agent reopens closed work with the reopen command, which checks manage; nothing else loosens."""

import json

import httpx
import pytest
from mcp.server.fastmcp.exceptions import ToolError

from app import mcp_server
from app.authority import internal_authority
from app.main import app
from app.models.agent import AgentActor
from app.models.identity import Principal, ProjectMembership
from app.models.project import Project
from app.models.task import Task
from app.services.agent_service import hash_api_key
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


async def test_a_pm_agent_reopens_a_closed_task_over_rest(managed_store):
    factory, scenario, _, _ = managed_store
    await add_agent(factory, scopes=PM_SCOPES, role="manager", project_id=scenario.projects[0])
    task_id, version = await closed_task(factory, scenario)
    async with client(**{"X-Agent-API-Key": KEY}) as pm:
        reopened = await pm.post(f"/api/tasks/{task_id}/commands", json=reopen_body(version))
        assert reopened.status_code == 200, reopened.text
    assert await task_state(factory, task_id) == ("active", None)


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
async def test_agents_without_manage_are_refused_reopen(managed_store, scopes, role, agent_role):
    factory, scenario, _, _ = managed_store
    await add_agent(factory, scopes=scopes, role=role, project_id=scenario.projects[0], agent_role=agent_role)
    task_id, version = await closed_task(factory, scenario)
    async with client(**{"X-Agent-API-Key": KEY}) as agent:
        refused = await agent.post(f"/api/tasks/{task_id}/commands", json=reopen_body(version))
        assert refused.status_code in {403, 404}, refused.text
    assert await task_state(factory, task_id) == ("closed", version)


async def test_a_pm_agent_in_another_project_cannot_reopen(managed_store):
    factory, scenario, _, _ = managed_store
    async with factory() as db:
        elsewhere = Project(name="Elsewhere")
        db.add(elsewhere)
        await db.commit()
        elsewhere_id = elsewhere.id
    await add_agent(factory, scopes=PM_SCOPES, role="manager", project_id=elsewhere_id)
    task_id, version = await closed_task(factory, scenario)
    async with client(**{"X-Agent-API-Key": KEY}) as pm:
        refused = await pm.post(f"/api/tasks/{task_id}/commands", json=reopen_body(version))
        assert refused.status_code in {403, 404}, refused.text
    assert await task_state(factory, task_id) == ("closed", version)


async def test_the_status_route_still_moves_no_closed_task_and_activation_still_needs_execute(managed_store):
    factory, scenario, _, _ = managed_store
    await add_agent(factory, scopes=PM_SCOPES, role="manager", project_id=scenario.projects[0])
    task_id, version = await closed_task(factory, scenario)
    async with factory() as db:
        planned_version = (await db.get(Task, scenario.tasks["planned"])).version
    async with client(**{"X-Agent-API-Key": KEY}) as pm:
        moved = await pm.put(f"/api/tasks/{task_id}/status", json={"status": "active", "expected_version": version})
        assert moved.status_code >= 400, moved.text
        started = await pm.put(f"/api/tasks/{scenario.tasks['planned']}/status",
                               json={"status": "active", "expected_version": planned_version})
        assert started.status_code == 403, started.text
    assert await task_state(factory, task_id) == ("closed", version)
    async with factory() as db:
        with internal_authority(db):
            assert (await db.get(Task, scenario.tasks["planned"])).status == "planned"


def test_the_reopen_hold_names_the_pm_agent_and_no_execution_scope():
    from types import SimpleNamespace

    from app.services.delivery_dependency_service import reopen_step
    action, command = reopen_step(SimpleNamespace(id=42, version=7))
    assert "work:execute" not in action and "planning:write" in action
    assert command["payload"] == {"action": "reopen", "expected_version": 7,
                                  "reason": "Its acceptance no longer matches its current version; resubmit it for independent review."}
    assert command["mcp_arguments"] == {"task_id": 42, "payload": command["payload"]}
