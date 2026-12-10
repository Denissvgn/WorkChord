import json

from sqlalchemy import select

from app.models.agent import (AgentActor, AgentModelBinding, AgentRun, AgentTeamManagedObject,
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
