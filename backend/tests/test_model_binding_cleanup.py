"""Cleanup keeps resumable routing and historical bindings independently addressable."""

from app.models.agent import AgentActor, AgentModelBinding, AgentRun
from app.utils.time import utc_now
from tests.test_agent_model_catalog_api import _command_headers
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_managed_authority import client, managed_store  # noqa: F401
from tests.test_model_catalog_cleanup import model


URL = "/api/team-directory/binding-cleanup"


async def test_binding_cleanup_rechecks_actor_and_preserves_history(managed_store):
    factory, scenario, tokens, _ = managed_store
    active_id, retired_id = scenario.actors
    async with factory() as db:
        active_model = model("active")
        old_model = model("old", enabled=False, archived_at=utc_now())
        retired = await db.get(AgentActor, retired_id)
        retired.enabled, retired.lifecycle_state = False, "disabled"
        onboarding = AgentActor(name="pending", display_name="Pending", enabled=False,
                                lifecycle_state="onboarding", api_key_hash="pending-fixture")
        db.add_all([active_model, old_model, onboarding])
        await db.flush()
        target = AgentModelBinding(actor_id=retired_id, model_catalog_id=active_model.id, is_default=True)
        kept = AgentModelBinding(actor_id=active_id, model_catalog_id=active_model.id, enabled=False)
        pending = AgentModelBinding(actor_id=onboarding.id, model_catalog_id=active_model.id)
        hidden = AgentModelBinding(actor_id=retired_id, model_catalog_id=old_model.id, enabled=False)
        db.add_all([target, kept, pending, hidden])
        await db.flush()
        run = AgentRun(actor_id=retired_id, model_binding_id=target.id, model_binding_revision=1, status="running")
        db.add(run)
        await db.commit()
        target_id, hidden_id, run_id, catalog_id = target.id, hidden.id, run.id, active_model.id
        keep_ids = {kept.id, pending.id}

    async with client(tokens[0]) as member:
        assert (await member.get(URL)).status_code == 403
        assert (await member.post(URL, json={"revision": "0"*64},
                    headers={"X-CSRF-Token": "csrf-0", "Origin": "https://test"})).status_code == 403
    async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as admin:
        plan = (await admin.get(URL)).json()
        assert (plan["bindings"], plan["hidden_by_catalog"], plan["live_work"]) == (2, 1, True)
        assert [row["id"] for row in plan["agents"]] == [retired_id]
        assert (await admin.post(URL, json={"revision": plan["revision"]})).status_code == 409
        async with factory() as db:
            (await db.get(AgentRun, run_id)).status = "completed"
            await db.commit()
        plan = (await admin.get(URL)).json()
        async with factory() as db:
            actor = await db.get(AgentActor, retired_id)
            actor.enabled, actor.lifecycle_state = True, "active"
            await db.commit()
        assert (await admin.post(URL, json={"revision": plan["revision"]})).status_code == 409
        async with factory() as db:
            actor = await db.get(AgentActor, retired_id)
            actor.enabled, actor.lifecycle_state = False, "disabled"
            await db.commit()
        plan = (await admin.get(URL)).json()
        assert not plan["live_work"]
        result = await admin.post(URL, json={"revision": plan["revision"]})
        assert result.status_code == 200 and result.json() == plan
        visible = (await admin.get("/api/agent/model-bindings?include_disabled=true")).json()
        assert {b["id"] for b in visible} == keep_ids
        assert (await admin.get(URL)).json()["bindings"] == 0
        async with factory() as db:
            assert (await db.get(AgentModelBinding, hidden_id)).archived_at
            assert (await db.get(AgentRun, run_id)).model_binding_id == target_id
            actor = await db.get(AgentActor, retired_id)
            actor.enabled, actor.lifecycle_state = True, "active"
            await db.commit()
        recreated = await admin.post("/api/agent/model-bindings", headers=_command_headers("new-binding"),
                                     json={"actor_id": retired_id, "model_catalog_id": catalog_id})
        assert recreated.status_code == 201, recreated.text
        assert recreated.json()["target_id"] == target_id
        assert recreated.json()["authoritative_revision"] == 3
