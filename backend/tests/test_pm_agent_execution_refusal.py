"""A PM agent is never routed execution, rework or recovery work, and may not newly hold work:execute."""

import json

import httpx
import pytest
from sqlalchemy import select

from app.main import app
from app.models.agent import AgentActor
from app.services.agent_routing_policy import AssignmentIntent
from app.services.agent_service import hash_api_key
from app.services.agent_work_service import AgentWorkService
from tests.test_delivery_scenarios import delivery_store  # noqa: F401 - fixture used by managed_store
from tests.test_managed_authority import managed_store  # noqa: F401 - fixture


ADMIN_KEY = "managed-operator-fixture"
EXECUTION_INTENTS = [AssignmentIntent.EXECUTION.value, AssignmentIntent.REWORK.value, AssignmentIntent.RECOVERY.value]


def operator_client():
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test",
                             headers={"X-Admin-API-Key": ADMIN_KEY})


def _unsaved_actor(role, scopes):
    return AgentActor(name=f"{role}-actor", display_name=role.title(), role=role, api_key_hash="unused",
                      scopes=json.dumps(sorted(scopes)), enabled=True, lifecycle_state="active")


async def _actor(factory, name, role, scopes):
    async with factory() as db:
        actor = AgentActor(name=name, display_name=name.title(), role=role, api_key_hash=hash_api_key(f"{name}-key"),
                           scopes=json.dumps(scopes), enabled=True, lifecycle_state="active")
        db.add(actor)
        await db.commit()
        return actor.id


def _refused(response):
    assert response.status_code == 409, response.text
    detail = response.json()["detail"]
    assert detail["code"] == "pm_work_execute_refused"
    assert "work:execute" in detail["message"]
    assert detail["next_step"]["kind"] == "remove_work_execute_from_pm"
    assert detail["next_step"]["commands"] == {"rest": "GET /api/agent/actors", "mcp": "agent_list_actor_roster"}
    return detail


@pytest.mark.parametrize("intent", EXECUTION_INTENTS)
@pytest.mark.parametrize("scopes", [{"work:execute"}, {"admin"}, {"work:execute", "recovery:write", "assignments:write"}])
def test_an_assignment_of_execution_rework_or_recovery_to_a_pm_is_refused(intent, scopes):
    with pytest.raises(ValueError, match="actor_role_incompatible"):
        AgentWorkService._validate_assignment_actor(_unsaved_actor("pm", scopes), intent)
    # A worker with the same scopes is accepted for the same work.
    AgentWorkService._validate_assignment_actor(_unsaved_actor("worker", scopes), intent)


def test_a_pm_may_still_be_assigned_verification():
    AgentWorkService._validate_assignment_actor(_unsaved_actor("pm", {"verification:write"}), AssignmentIntent.VERIFICATION.value)


async def test_creating_a_pm_agent_with_work_execute_is_refused_with_a_next_step(managed_store):
    factory, _, _, _ = managed_store
    async with operator_client() as operator:
        _refused(await operator.post("/api/agent/actors", json={
            "name": "executing-pm", "display_name": "Executing PM", "role": "pm",
            "scopes": ["planning:write", "work:execute"]}))
        planning_pm = await operator.post("/api/agent/actors", json={
            "name": "planning-pm", "display_name": "Planning PM", "role": "pm", "scopes": ["planning:write"]})
        assert planning_pm.status_code == 201, planning_pm.text
        worker = await operator.post("/api/agent/actors", json={
            "name": "executing-worker", "display_name": "Executing worker", "role": "worker", "scopes": ["work:execute"]})
        assert worker.status_code == 201, worker.text
    async with factory() as db:
        names = set((await db.scalars(select(AgentActor.name).where(
            AgentActor.name.in_(["executing-pm", "planning-pm", "executing-worker"])))).all())
    assert names == {"planning-pm", "executing-worker"}


async def test_an_update_that_leaves_a_pm_holding_work_execute_is_refused(managed_store):
    factory, _, _, _ = managed_store
    worker = await _actor(factory, "promoted-worker", "worker", ["tasks:read", "work:execute"])
    pm = await _actor(factory, "plain-pm", "pm", ["planning:write"])
    async with operator_client() as operator:
        # Making an executing worker a PM, or granting a PM the scope, is refused.
        _refused(await operator.patch(f"/api/agent/actors/{worker}", json={"role": "pm"}))
        _refused(await operator.patch(f"/api/agent/actors/{pm}", json={"scopes": ["planning:write", "work:execute"]}))
        _refused(await operator.patch(f"/api/agent/actors/{worker}", json={
            "role": "pm", "scopes": ["planning:write", "work:execute"]}))
        # The same role change without the scope is accepted.
        promoted = await operator.patch(f"/api/agent/actors/{worker}", json={"role": "pm", "scopes": ["planning:write"]})
        assert promoted.status_code == 200, promoted.text
        assert promoted.json()["role"] == "pm"
    async with factory() as db:
        assert json.loads((await db.get(AgentActor, pm)).scopes) == ["planning:write"]
        assert json.loads((await db.get(AgentActor, worker)).scopes) == ["planning:write"]


async def test_a_pm_that_already_holds_work_execute_is_reported_until_the_scope_is_removed(managed_store):
    factory, _, _, _ = managed_store
    # Granted before the refusal existed.
    earlier = await _actor(factory, "earlier-executing-pm", "pm", ["planning:write", "work:execute"])
    plain = await _actor(factory, "plain-pm", "pm", ["planning:write"])
    worker = await _actor(factory, "plain-worker", "worker", ["work:execute"])
    async with operator_client() as operator:
        roster = await operator.get("/api/agent/actors", params={"include_disabled": True})
        assert roster.status_code == 200, roster.text
        by_id = {item["id"]: item for item in roster.json()}
        assert [warning["code"] for warning in by_id[earlier]["warnings"]] == ["pm_holds_work_execute"]
        assert "Remove work:execute from its scopes." in by_id[earlier]["warnings"][0]["message"]
        assert by_id[plain]["warnings"] == [] and by_id[worker]["warnings"] == []
        # Changes that do not touch the role or the scopes stay possible; keeping the scope does not.
        renamed = await operator.patch(f"/api/agent/actors/{earlier}", json={"display_name": "Earlier PM"})
        assert renamed.status_code == 200, renamed.text
        _refused(await operator.patch(f"/api/agent/actors/{earlier}", json={
            "scopes": ["planning:write", "planning:read", "work:execute"]}))
        # The recovery step: remove the scope.
        recovered = await operator.patch(f"/api/agent/actors/{earlier}", json={"scopes": ["planning:write"]})
        assert recovered.status_code == 200, recovered.text
        roster = await operator.get("/api/agent/actors", params={"include_disabled": True})
    assert {item["id"]: item for item in roster.json()}[earlier]["warnings"] == []
