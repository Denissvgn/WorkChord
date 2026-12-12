import json

import pytest

from sqlalchemy import func, select

from app.models.agent import (AgentActor, AgentModelBinding, AgentRun, AgentTaskAssignment, AgentTeamManagedObject,
                              AgentTeamTopology, AgentTeamTopologyMember, TaskEvent)
from app.models.identity import Principal, ProjectMembership
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_managed_authority import client, managed_store  # noqa: F401
from tests.test_model_catalog_cleanup import model


async def test_review_and_delete_one_agent(managed_store):
    factory, scenario, tokens, _ = managed_store
    async with factory() as db:
        actor = AgentActor(name="remove-me", display_name="Old agent", api_key_hash="purge-fixture",
                           lifecycle_state="disabled", enabled=False)
        entry = model("purge-test")
        topology = AgentTeamTopology(topology_key="old-team", manifest_digest="0"*64, manifest_payload="{}")
        db.add_all([actor, entry, topology])
        await db.flush()
        principal = Principal(agent_actor_id=actor.id, kind="agent", display_name=actor.name)
        binding = AgentModelBinding(actor_id=actor.id, model_catalog_id=entry.id)
        payload = json.dumps({"actor_id": actor.id, "actor_key": "worker"})
        receipt = TaskEvent(actor_id=actor.id, actor_type="agent", event_type="agent.team_runtime_acknowledged",
                            payload=payload)
        setup_member = AgentTeamTopologyMember(topology_id=topology.id, actor_key="worker", actor_id=actor.id,
            actor_name=actor.name, role="worker", desired_member_digest="1"*64, desired_member_payload="{}",
            scope_preset="worker", profile_key="worker", skill_package_name="worker", skill_package_version="1",
            skill_package_checksum="1"*64, model_binding_keys="[]", default_model_binding_key="default",
            assignment_modes="[]", runtime_ref="worker-runtime", credential_ref="worker-key")
        db.add_all([principal, binding, receipt, setup_member])
        await db.flush()
        mapping = AgentTeamManagedObject(topology_id=topology.id, object_type="model_binding",
            logical_key="worker-default", object_id=binding.id, object_revision=1, desired_digest="1"*64)
        db.add(mapping)
        db.add(ProjectMembership(principal_id=principal.id, project_id=scenario.projects[0], role="executor"))
        await db.commit()
        url = f"/api/team-directory/agents/{actor.id}/deletion"
    async with client(tokens[0]) as member:
        assert (await member.get(url)).status_code == 403
        assert (await member.post(url, json={"revision": "0"*64},
                    headers={"X-CSRF-Token": "csrf-0", "Origin": "https://test"})).status_code == 403
    async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as admin:
        response = await admin.get(url)
        assert response.status_code == 200, response.text
        plan = response.json()
        assert plan["setup_members"] == 1
        assert (plan["blockers"], plan["project_grants"], plan["bindings"], plan["setup_receipts"]) == ([], 1, 1, 1)
        async with factory() as db:
            db.add(ProjectMembership(principal_id=principal.id, project_id=scenario.projects[1], role="executor"))
            await db.commit()
        assert (await admin.post(url, json={"revision": plan["revision"]})).status_code == 409
        plan = (await admin.get(url)).json()
        response = await admin.post(url, json={"revision": plan["revision"]})
        assert response.status_code == 200, response.text
        assert (await admin.get(url)).status_code == 404
        assert (await admin.post(url, json={"revision": plan["revision"]})).status_code == 404
    async with factory() as db:
        assert await db.get(AgentActor, actor.id) is None
        assert await db.get(Principal, principal.id) is None
        assert await db.get(AgentModelBinding, binding.id) is None
        assert await db.get(AgentTeamManagedObject, mapping.id) is None
        assert await db.get(AgentTeamTopologyMember, setup_member.id) is None
        assert (await db.get(AgentTeamTopology, topology.id)).revision == 2
        kept = await db.get(TaskEvent, receipt.id)
        assert kept.actor_id is None and kept.payload == payload
        assert await db.get(AgentActor, scenario.actors[0]) is not None
        deletion = await db.scalar(select(TaskEvent).where(TaskEvent.event_type == "agent.identity_deleted"))
        assert json.loads(deletion.payload)["actor_name"] == "remove-me"


async def test_agent_history_and_profile_are_protected(managed_store):
    factory, scenario, _, _ = managed_store
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[0])
        actor.profile_id = scenario.profile
        actor.lifecycle_state, actor.enabled = "disabled", False
        db.add(AgentRun(actor_id=actor.id, status="completed"))
        await db.commit()
        url = f"/api/team-directory/agents/{actor.id}/deletion"
    async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as admin:
        plan = (await admin.get(url)).json()
        assert "agent_runs" in plan["blockers"] and "linked profile or non-agent identity" in plan["blockers"]
        assert (await admin.post(url, json={"revision": plan["revision"]})).status_code == 409


@pytest.mark.parametrize("history", ["assignments", "large_event_history"])
async def test_archive_from_directory_preserves_actor_and_history(managed_store, history):
    factory, scenario, tokens, _ = managed_store
    async with factory() as db:
        actor = AgentActor(name="retired", display_name="Retired", api_key_hash="retired-fixture",
                           lifecycle_state="disabled", enabled=False)
        db.add(actor)
        await db.flush()
        task = scenario.tasks["planned"]
        if history == "assignments":
            assignment = AgentTaskAssignment(actor_id=actor.id, task_id=task, task_version=1,
                                             purpose="execution", state="cancelled")
            db.add(assignment)
        else:
            db.add_all(TaskEvent(actor_id=actor.id, actor_type="agent", event_type="task.activity",
                                 task_id=task) for _ in range(650))
        await db.commit()
    url = f"/api/team-directory/agents/{actor.id}"
    async with client(tokens[0]) as member:
        assert (await member.post(url + "/archive", json={"revision": "0"*64},
                    headers={"X-CSRF-Token": "csrf-0", "Origin": "https://test"})).status_code == 403
    async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as admin:
        plan = (await admin.get(url + "/deletion")).json()
        assert plan["action"] == "archive"
        coverage_url = "/api/supplier-accounts/coverage"
        coverage = next(item for item in (await admin.get(coverage_url)).json() if item["actor_id"] == actor.id)
        directory_url = "/api/actor-directory?q=Retired"
        assert any(row["id"] == actor.id for row in (await admin.get(directory_url)).json()["items"])
        args = {"revision": plan["revision"]}
        assert (await admin.post(url + "/deletion", json=args)).status_code == 409
        async with factory() as db:
            running = AgentRun(actor_id=actor.id, status="running")
            db.add(running)
            await db.commit()
        assert (await admin.post(url + "/archive", json=args)).status_code == 409
        blocked = (await admin.get(url + "/deletion")).json()
        assert (blocked["action"], blocked["protected_reason"]) == ("blocked", "work")
        async with factory() as db:
            (await db.get(AgentRun, running.id)).status = "completed"
            await db.commit()
        plan = (await admin.get(url + "/deletion")).json()
        result = await admin.post(url + "/archive", json={"revision": plan["revision"]})
        assert result.status_code == 200 and result.json() == plan
        assert (await admin.post(url + "/archive", json={"revision": plan["revision"]})).status_code == 409
        assert (await admin.get(url + "/deletion")).json()["protected_reason"] == "archived"
        roster_url = "/api/agent/actors?include_disabled=true"
        full_roster = {a["id"]: a for a in (await admin.get(roster_url)).json()}
        assert full_roster[actor.id]["directory_archived"] is True
        assert full_roster[scenario.actors[0]]["directory_archived"] is False
        assert actor.id not in {a["id"] for a in (await admin.get(roster_url + "&directory_only=true")).json()}
        assert (await admin.get(directory_url)).json()["items"] == []
        assert actor.id not in (await admin.get("/api/operating-teams/transition")).json()["unlinked_agents"]
        assert actor.id not in {item["actor_id"] for item in (await admin.get(coverage_url)).json()}
        stale = await admin.put(f"{coverage_url}/{actor.id}", json={
            "expected_revision": coverage["revision"], "account_id": None, "free_local": True,
            "reason": "Approve local execution",
        })
        assert stale.status_code == 409, stale.text
        assert stale.json()["detail"]["code"] == "quota_coverage_changed"
    async with factory() as db:
        assert not (await db.get(AgentActor, actor.id)).enabled
        if history == "assignments":
            assert (await db.get(AgentTaskAssignment, assignment.id)).actor_id == actor.id
        else:
            assert await db.scalar(select(func.count(TaskEvent.id)).where(TaskEvent.actor_id == actor.id)) == 650
