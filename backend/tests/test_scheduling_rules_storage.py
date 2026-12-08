"""Scheduling rules are stored in the database; the checked-in file stays read-only defaults."""

import hashlib
from pathlib import Path

import pytest

from app.config import get_settings
from app.models.identity import Principal, WorkspaceAuthorityState
from app.models.system_settings import SystemSetting
from app.services.scheduling_rules_service import SCHEDULING_RULES_SETTING_KEY, SchedulingRulesService
from tests.test_delivery_scenarios import delivery_store
from tests.test_managed_authority import client

KEY = "scheduling-rules-fixture-key"
YAML_PATH = Path(__file__).parent.parent / "app" / "config" / "scheduling_rules.yaml"


def digest() -> str:
    return hashlib.sha256(YAML_PATH.read_bytes()).hexdigest()


async def operator(factory, monkeypatch):
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", KEY)
    get_settings.cache_clear()
    async with factory() as db:
        if await db.get(WorkspaceAuthorityState, 1) is None:
            system = Principal(kind="system", display_name="Operator API")
            db.add(system)
            await db.flush()
            db.add(WorkspaceAuthorityState(id=1, operator_principal_id=system.id))
        await db.commit()
    return client(**{"X-Admin-API-Key": KEY})


@pytest.fixture(autouse=True)
def fresh_service():
    SchedulingRulesService.reset_instance()
    yield
    SchedulingRulesService.reset_instance()


async def test_save_leaves_the_file_alone_survives_restart_and_reset_returns_defaults(delivery_store, monkeypatch):
    factory, _, _ = delivery_store
    before = digest()
    async with await operator(factory, monkeypatch) as admin:
        current = await admin.get("/api/scheduling-rules")
        assert current.status_code == 200, current.text
        assert current.json()["source"] == "defaults"
        rules = current.json()["rules"]
        default_passes = [item["id"] for item in rules["scheduling_passes"]]
        rules["scheduling_passes"] = rules["scheduling_passes"][:1]

        saved = await admin.put("/api/scheduling-rules", json=rules)
        assert saved.status_code == 200, saved.text
        assert saved.json()["source"] == "database"
        assert digest() == before

        SchedulingRulesService.reset_instance()  # a restart
        again = await admin.get("/api/scheduling-rules")
        assert again.json()["source"] == "database"
        assert [item["id"] for item in again.json()["rules"]["scheduling_passes"]] == default_passes[:1]

        reset = await admin.post("/api/scheduling-rules/reset")
        assert reset.status_code == 200, reset.text
        assert reset.json()["source"] == "defaults"
        assert [item["id"] for item in reset.json()["rules"]["scheduling_passes"]] == default_passes
        SchedulingRulesService.reset_instance()
        final = await admin.get("/api/scheduling-rules")
        assert final.json()["source"] == "defaults"
    async with factory() as db:
        from sqlalchemy import select
        assert await db.scalar(select(SystemSetting).where(SystemSetting.key == SCHEDULING_RULES_SETTING_KEY)) is None
    assert digest() == before


async def test_invalid_rules_are_refused_and_nothing_is_stored(delivery_store, monkeypatch):
    factory, _, _ = delivery_store
    async with await operator(factory, monkeypatch) as admin:
        rules = (await admin.get("/api/scheduling-rules")).json()["rules"]
        rules["effort_modifiers"][0]["formula"] = "__import__('os').system('x')"
        refused = await admin.put("/api/scheduling-rules", json=rules)
        assert refused.status_code == 400, refused.text
        assert (await admin.get("/api/scheduling-rules")).json()["source"] == "defaults"


async def test_two_workers_see_the_same_rules_after_a_write_and_after_a_reset(delivery_store):
    factory, _, _ = delivery_store
    first = SchedulingRulesService(YAML_PATH)
    second = SchedulingRulesService(YAML_PATH)
    async with factory() as db:
        await second.refresh(db)
        assert (second.source, first.source) == ("defaults", "defaults")
        rules = first.get_rules_as_dict()
        rules["scheduling_passes"] = rules["scheduling_passes"][:1]
        await first.save_override(db, rules)
    async with factory() as db:
        await second.refresh(db)
    assert second.source == "database"
    assert second.get_rules_as_dict() == first.get_rules_as_dict()
    assert len(second.get_scheduling_passes()) == 1
    async with factory() as db:
        await first.reset_to_defaults(db)
    async with factory() as db:
        await second.refresh(db)
    assert second.source == "defaults"
    assert second.get_rules_as_dict() == first.get_rules_as_dict()
    assert len(second.get_scheduling_passes()) > 1


async def test_a_stored_override_that_cannot_be_used_is_reported(delivery_store):
    factory, _, _ = delivery_store
    service = SchedulingRulesService(YAML_PATH)
    async with factory() as db:
        rules = service.get_rules_as_dict()
        rules["effort_modifiers"][0]["formula"] = "__import__('os').system('x')"
        db.add(SystemSetting(key=SCHEDULING_RULES_SETTING_KEY, category="scheduling", is_secret=False, value_json=rules))
        await db.commit()
    async with factory() as db:
        await service.refresh(db)
    assert service.source == "database_invalid"
    assert len(service.get_scheduling_passes()) > 1
    async with factory() as db:
        await service.reset_to_defaults(db)
    assert service.source == "defaults"


async def another_worker_stores_one_pass(factory):
    other = SchedulingRulesService(YAML_PATH)
    rules = other.get_rules_as_dict()
    rules["scheduling_passes"] = rules["scheduling_passes"][:1]
    async with factory() as db:
        await other.save_override(db, rules)
    return other.get_rules_as_dict()


async def test_scheduling_uses_the_rules_another_worker_stored(delivery_store):
    from app.commands import command_transaction
    from app.services.scheduler_service import SchedulerService

    factory, scenario, _ = delivery_store
    local = SchedulingRulesService.get_instance()
    assert local.source == "defaults"
    stored = await another_worker_stores_one_pass(factory)
    assert local.source == "defaults"

    async with factory() as db:
        async with command_transaction(db):
            await SchedulerService(db).schedule_iteration(scenario.iterations[0], commit=False)
    assert local.source == "database"
    assert local.get_rules_as_dict() == stored


async def test_the_planning_snapshot_uses_the_rules_another_worker_stored(delivery_store):
    from app.services.agent_planning_service import AgentPlanningService

    factory, scenario, _ = delivery_store
    local = SchedulingRulesService.get_instance()
    async with factory() as db:
        before = await AgentPlanningService(db)._schedule_input_digest(scenario.iterations[0])
    stored = await another_worker_stores_one_pass(factory)

    async with factory() as db:
        after = await AgentPlanningService(db)._schedule_input_digest(scenario.iterations[0])
    assert local.source == "database"
    assert local.get_rules_as_dict() == stored
    assert after != before
