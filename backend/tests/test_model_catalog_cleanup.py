"""Model cleanup operates on reviewed catalog entries and retains execution evidence."""

from sqlalchemy import select

from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry, AgentRun
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_managed_authority import client, managed_store  # noqa: F401


URL = "/api/team-directory/model-cleanup"


def model(key, **overrides):
    fields = dict(key=key, provider="studio", configured_model_alias="Builder", reasoning_tier=2,
                  context_tier="medium", cost_tier="medium", latency_tier="balanced")
    return AgentModelCatalogEntry(**(fields | overrides))


async def test_catalog_cleanup_rechecks_preview_and_retains_history(managed_store):
    factory, scenario, tokens, _ = managed_store
    async with factory() as db:
        keep, extra, disabled = model("builder"), model("pi.builder", publisher_key="studio"), model("old", enabled=False)
        db.add_all([keep, extra, disabled, model("builder.high", effort="high")])
        await db.flush()
        retired_actor = await db.get(AgentActor, scenario.actors[1])
        retired_actor.enabled, retired_actor.lifecycle_state = False, "disabled"
        binding = AgentModelBinding(actor_id=retired_actor.id, model_catalog_id=extra.id, is_default=True)
        db.add(binding)
        await db.flush()
        run = AgentRun(actor_id=retired_actor.id, model_binding_id=binding.id, model_binding_revision=1, status="completed")
        db.add(run)
        await db.commit()
        binding_id, run_id = binding.id, run.id
    async with client(tokens[0]) as member:
        assert (await member.get(URL)).status_code == 403
        assert (await member.post(URL, json={"revision": "0"*64},
                    headers={"X-CSRF-Token": "csrf-0", "Origin": "https://test"})).status_code == 403
    async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as admin:
        preview = await admin.get(URL)
        assert preview.status_code == 200, preview.text
        plan = preview.json()
        assert plan["duplicates"] == [{"remove": "pi.builder", "keep": "builder"}]
        assert plan["disabled"] == ["old"] and plan["remaining"] == 2 and not plan["blockers"]
        async with factory() as db:
            db.add(model("vision", modality_tags=["image"]))
            await db.commit()
        stale = await admin.post(URL, json={"revision": plan["revision"]})
        assert stale.status_code == 409, stale.text
        plan = (await admin.get(URL)).json()
        applied = await admin.post(URL, json={"revision": plan["revision"]})
        assert applied.status_code == 200, applied.text
        catalog = (await admin.get("/api/agent/model-catalog?include_disabled=true")).json()
        assert {m["key"] for m in catalog} == {"builder", "builder.high", "vision"}
        assert (await admin.get("/api/agent/model-bindings?include_disabled=true")).json() == []
        assert (await admin.get(URL)).json()["duplicates"] == []
    async with factory() as db:
        original = await db.get(AgentModelBinding, binding_id)
        archived = await db.get(AgentModelCatalogEntry, original.model_catalog_id)
        assert archived.key == "pi.builder" and archived.archived_at and not archived.enabled
        assert not original.enabled and not original.is_default
        assert (await db.get(AgentRun, run_id)).model_binding_id == binding_id


async def test_cleanup_protects_active_bindings_and_keeps_the_in_use_key(managed_store):
    factory, scenario, _, _ = managed_store
    async with factory() as db:
        older, current = model("first"), model("current")
        db.add_all([older, current])
        await db.flush()
        db.add(AgentModelBinding(actor_id=scenario.actors[0], model_catalog_id=current.id))
        await db.commit()
    async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as admin:
        first = (await admin.get(URL)).json()
        assert first["duplicates"] == [{"remove": "first", "keep": "current"}]
        async with factory() as db:
            db.add(AgentModelBinding(actor_id=scenario.actors[1], model_catalog_id=older.id))
            await db.commit()
        blocked = (await admin.get(URL)).json()
        assert blocked["blockers"]
        assert (await admin.post(URL, json={"revision": blocked["revision"]})).status_code == 409
        async with factory() as db:
            assert all(m.enabled for m in await db.scalars(select(AgentModelCatalogEntry)))
