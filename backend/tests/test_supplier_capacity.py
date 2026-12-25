"""Model capacity: weights learned from recorded usage, person overrides, and available units and hours."""

import importlib
from contextlib import contextmanager
from datetime import timedelta
from decimal import Decimal

import pytest
import sqlalchemy as sa
from alembic import command
from sqlalchemy import create_engine, event, inspect, select

from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry
from app.models.supplier_quota import SupplierAccount, SupplierModelSetting, SupplierQuotaLedgerEntry
from app.models.task import Task
from app.schemas.supplier_quota import (
    SupplierAccountCreate,
    SupplierAllocationSet,
    SupplierModelSettingUpdate,
    SupplierWindowUpdate,
)
from app.services.supplier_limit_service import SupplierLimitService
from app.services.agent_model_catalog_service import AgentModelCatalogService
from app.services import supplier_capacity_service
from app.services.supplier_capacity_service import SupplierCapacityService, median
from app.services.supplier_quota_service import SupplierQuotaError, SupplierQuotaService
from app.services.upgrade_service import alembic_config
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_supplier_quota import CATALOG_KEY, OPERATOR, PM, _client, _store, _subscription_account, operator_key  # noqa: F401
from tests.test_supplier_run_charges import (
    NOW,
    _api_account,
    _attribute,
    _matched_session,
    _charge,
    _end,
    _grant,
    _measure,
    _report,
    _report_usage,
    _start,
    _weekly,
)
from tests.test_supplier_run_charges import clock as run_clock  # noqa: F401

H = timedelta(hours=1)


@pytest.fixture
def clock(run_clock, monkeypatch):
    monkeypatch.setattr(supplier_capacity_service, "utc_now", lambda: run_clock.now())
    return run_clock


async def _effort(factory, task_id, hours):
    async with factory() as db:
        (await db.get(Task, task_id)).effort_hours = hours
        await db.commit()


async def _read(factory, **query):
    async with factory() as db:
        return await SupplierCapacityService(db).read(**query)


async def _set(factory, account_id, **body):
    async with factory() as db:
        return await SupplierCapacityService(db).set_model(account_id, CATALOG_KEY, SupplierModelSettingUpdate(**body))


async def _measured_run(factory, clock, actor_id, task_id, start, hours, before, after):
    """A run measured on its own: a measurement at its start and one at its end."""
    clock.set(start)
    await _measure(factory, actor_id, before, start)
    run_id = await _start(factory, actor_id, task_id, start)
    await _matched_session(factory, run_id)
    end = start + hours * H
    await _end(factory, run_id, end)
    clock.set(end)
    await _measure(factory, actor_id, after, end)
    assert (await _attribute(factory, run_id, resolution_percent="0.1"))["eligible"]
    return run_id


def test_median_of_odd_and_even_samples():
    assert median([Decimal("2.2"), Decimal("1.8"), Decimal("2.0")]) == Decimal("2.000000")
    assert median([Decimal("1"), Decimal("4"), Decimal("2"), Decimal("3")]) == Decimal("2.500000")


async def test_subscription_weight_is_learned_and_capacity_follows_the_worked_example(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    task = scenario.tasks["planned"]
    await _effort(factory, task, None)
    account_id = await _subscription_account(factory, [worker])

    # Samples 2.0 and 1.8 %/h: two samples, the model is still learning.
    await _measured_run(factory, clock, worker, task, NOW, 3, "30", "36")
    await _measured_run(factory, clock, worker, task, NOW + 3 * H, 2, "36", "39.6")
    learning = (await _read(factory, catalog_key=CATALOG_KEY))["models"][0]
    assert (learning["status"], learning["reason"], learning["available_hours"]) == ("learning", "weight_learning", None)
    assert learning["weight"]["sample_count"] == 2 and learning["weight"]["suggested_weight_per_hour"] is None
    # The remaining quota is known even while learning: 100 - 39.6.
    assert learning["available_units"] == Decimal("60.400000")

    # A third sample (2.2 %/h): 14 points over 7 active hours give 2.0 %/h.
    await _measured_run(factory, clock, worker, task, NOW + 5 * H, 2, "39.6", "44")
    clock.set(NOW + 7.5 * H)
    await _measure(factory, worker, "46", NOW + 7.5 * H)
    read = await _read(factory, account_id=account_id)
    model = read["models"][0]
    assert (model["status"], model["catalog_key"], model["binding_window"]) == ("available", CATALOG_KEY, "weekly")
    assert model["weight"] == {"weight_per_hour": Decimal("2.000000"), "source": "measured", "person_weight": None,
                               "suggested_weight_per_hour": Decimal("2.000000"), "sample_count": 3,
                               "samples_required": 3, "revision": model["weight"]["revision"],
                               "subscription_learning": {"confidence": "sufficient", "active_hours": Decimal(7),
                                                         "censored_count": 0, "lower_per_hour": Decimal("1.957143"),
                                                         "upper_per_hour": Decimal("2.042857")}}
    # Worked example A: 54% left at 2.0 %/h is 27 Opus hours.
    assert (model["account_remaining_units"], model["available_units"], model["available_hours"]) == (
        Decimal("54.000000"), Decimal("54.000000"), Decimal("27.000000"))
    assert model["windows"][0]["key"] == "weekly" and model["windows"][0]["source"] == "measured"
    assert model["target_utilization_percent"] == Decimal("80.000000")
    # Both agents share the account's pool: each sees what the account has left, never more.
    agents = {agent["actor_id"]: agent for agent in read["agents"]}
    assert worker in agents
    for agent in agents.values():
        if agent["account_id"] != account_id:
            continue
        assert (agent["share"], agent["allocation_remaining"]) == ("pool", None)
        assert agent["available_units"] <= model["account_remaining_units"]

    # A new measurement changes the capacity.
    clock.set(NOW + 8 * H)
    await _measure(factory, worker, "60", NOW + 8 * H)
    after = (await _read(factory, actor_id=worker))["agents"][0]
    assert (after["available_units"], after["available_hours"]) == (Decimal("40.000000"), Decimal("20.000000"))

    # The run's estimate is the weight × the task's remaining effort, capped at 8 hours.
    await _effort(factory, task, 3.0)
    run_id = await _start(factory, worker, task, NOW + 8 * H)
    charge = await _charge(factory, run_id)
    assert charge.expected_amount == Decimal("6.000000") and charge.details["expected_basis"] == "weight"
    await _effort(factory, task, 20.0)
    second = await _start(factory, worker, task, NOW + 8 * H)
    assert (await _charge(factory, second)).expected_amount == Decimal("16.000000")
    state = await _weekly(factory, account_id)
    assert Decimal(state["estimated"]) == Decimal("22")
    # Estimates count against what is left: 100 - 60 - 22.
    assert (await _read(factory, actor_id=worker))["agents"][0]["available_hours"] == Decimal("9.000000")

    # Estimates past the limit never make capacity negative.
    await _start(factory, worker, task, NOW + 8 * H)
    await _start(factory, worker, task, NOW + 8 * H)
    over = (await _read(factory, actor_id=worker))["agents"][0]
    assert over["account_remaining_units"] < 0 and over["available_units"] == 0 and over["available_hours"] == 0


async def test_sustained_change_replaces_old_intervals_and_masked_reads_hide_bounds(delivery_store, clock):
    from app.services.supplier_quota_service import PERCENT, WORKER

    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    await _subscription_account(factory, [worker])
    used = 1
    for index in range(13):
        amount = 2 if index < 3 else 4
        await _measured_run(factory, clock, worker, scenario.tasks["planned"], NOW + index * H, 1, used, used + amount)
        used += amount
        if index in (2, 12):
            weight = (await _read(factory, actor_id=worker))["agents"][0]["weight"]
            assert weight["weight_per_hour"] == amount
            assert weight["sample_count"] == min(index + 1, 10)
    for access in (PERCENT, WORKER):
        masked = (await _read(factory, actor_id=worker, viewer_id=worker, access=access))["agents"][0]
        assert masked["weight"]["subscription_learning"] is None
        assert masked["weight"]["weight_per_hour"] is None


async def test_quota_samples_are_scoped_to_the_runtime_at_begin(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    task = scenario.tasks["planned"]
    account_id = await _subscription_account(factory, [worker])
    await _measured_run(factory, clock, worker, task, NOW, 2, "30", "36")
    async with factory() as db:
        entry = await db.scalar(select(AgentModelCatalogEntry).where(AgentModelCatalogEntry.key == CATALOG_KEY))
        account = await db.get(SupplierAccount, account_id)
        service = SupplierCapacityService(db)
        assert await service.samples(account, entry.id) == [Decimal("3")]
        entry.configured_model_alias = "new-runtime"
        entry.revision += 1
        await db.flush()
        assert await service.samples(account, entry.id) == []
        entry.configured_model_alias = "claude-opus-5-5"
        entry.effort = "low"
        await db.flush()
        assert await service.samples(account, entry.id) == []
        entry.effort = "high"
        await db.flush()
        assert await service.samples(account, entry.id) == [Decimal("3")]


async def test_catalog_edit_keeps_past_charges_and_resets_learning(delivery_store, clock, operator_key):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    account = await _subscription_account(factory, [worker])
    for i in range(3):
        await _measured_run(factory, clock, worker, scenario.tasks["planned"], NOW + 2 * i * H,
                            2, str(30 + i * 4), str(34 + i * 4))
    before = (await _read(factory, actor_id=worker))["agents"][0]
    assert before["weight"]["sample_count"] == 3 and before["weight"]["weight_per_hour"] == Decimal("2")
    async with _client() as client:
        headers = {**OPERATOR, "Idempotency-Key": "new-model", "X-Correlation-ID": "change-model",
                   "X-Agent-Rationale": "Use the new provider alias."}
        receipt = await client.patch(f"/api/agent/model-catalog/{before['catalog_entry_id']}", headers=headers,
                                     json={"expected_revision": 1, "configured_model_alias": "new-runtime"})
        assert receipt.status_code == 200, receipt.text
        coverage = await client.get("/api/supplier-accounts/coverage", headers=OPERATOR)
        assert coverage.status_code == 200
        entry = next(row for row in coverage.json() if row["actor_id"] == worker)["bindings"][0]
        assert entry["configured_model_alias"] == "new-runtime" and entry["catalog_key"] == CATALOG_KEY
        old = (await client.get(f"/api/supplier-accounts/{account}/runs", headers=OPERATOR)).json()["items"]
        assert len(old) == 3 and all(row["configured_model_alias"] == "claude-opus-5-5" for row in old)
    after = (await _read(factory, actor_id=worker))["agents"][0]
    assert after["weight"]["sample_count"] == 0 and after["weight"]["weight_per_hour"] is None
    assert after["account_remaining_units"] == before["account_remaining_units"]


async def test_a_person_weight_wins_until_cleared(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    task = scenario.tasks["planned"]
    await _effort(factory, task, None)
    account_id = await _subscription_account(factory, [worker])
    await _measured_run(factory, clock, worker, task, NOW, 3, "30", "36")

    entered = await _set(factory, account_id, person_weight=Decimal("4"), reason="Calibrated by hand")
    assert (entered["status"], entered["weight"]["weight_per_hour"], entered["weight"]["source"]) == (
        "available", Decimal("4.000000"), "person")
    # The suggestion stays empty until three samples exist; the sample count is shown beside the entry.
    assert entered["weight"]["suggested_weight_per_hour"] is None and entered["weight"]["sample_count"] == 1
    assert entered["available_hours"] == Decimal("16.000000")
    revision = entered["weight"]["revision"]

    await _measured_run(factory, clock, worker, task, NOW + 3 * H, 2, "36", "39")
    await _measured_run(factory, clock, worker, task, NOW + 5 * H, 2, "39", "42")
    kept = (await _read(factory, catalog_key=CATALOG_KEY))["models"][0]
    assert (kept["weight"]["weight_per_hour"], kept["weight"]["source"]) == (Decimal("4.000000"), "person")
    # Twelve points across seven active hours, independent of the person setting.
    assert kept["weight"]["suggested_weight_per_hour"] == Decimal("1.714286")

    with pytest.raises(SupplierQuotaError) as stale:
        await _set(factory, account_id, person_weight=None, expected_revision=revision)
    assert stale.value.code == "supplier_model_revision_conflict"
    current = kept["weight"]["revision"]
    cleared = await _set(factory, account_id, person_weight=None, default_target_utilization_percent=Decimal("60"),
                         expected_revision=current)
    assert (cleared["weight"]["weight_per_hour"], cleared["weight"]["source"]) == (Decimal("1.714286"), "measured")
    assert cleared["target_utilization_percent"] == Decimal("60.000000")
    async with factory() as db:
        entries = (await db.scalars(select(SupplierQuotaLedgerEntry).where(
            SupplierQuotaLedgerEntry.account_id == account_id, SupplierQuotaLedgerEntry.kind == "configuration")
            .order_by(SupplierQuotaLedgerEntry.id))).all()
    changes = [entry.details for entry in entries if entry.details.get("action") == "model_setting_changed"]
    assert len(changes) == 2 and changes[0]["changes"]["person_weight"] == [None, "4.000000"]
    assert changes[1]["changes"]["weight_source"] == ["person", "measured"]
    edits = [e for e in entries if e.details.get("action") == "model_setting_changed"]
    assert edits[-1].reason is None and edits[-2].reason == "Calibrated by hand"


async def test_missing_account_weight_or_local_model_reads_unknown_or_learning(delivery_store, clock):
    factory, scenario, _ = delivery_store
    _, _, entry_id, local_id = await _store(factory, scenario)
    worker = scenario.actors[0]
    async with factory() as db:
        actor = await db.get(AgentActor, worker)
        none = await SupplierCapacityService(db).agent_capacity(actor)
        entry = await db.get(AgentModelCatalogEntry, entry_id)
        model = await SupplierCapacityService(db).model_capacity(entry)
        local = await SupplierCapacityService(db).model_capacity(await db.get(AgentModelCatalogEntry, local_id))
    assert (none["status"], none["reason"], none["available_hours"]) == ("unknown", "supplier_account_not_set", None)
    assert (model["status"], model["reason"]) == ("unknown", "supplier_account_not_set")
    assert (local["status"], local["reason"]) == ("unknown", "local_model")

    # An API account before any weight: the remaining money is known, the hours are learning.
    # The agent draws on its $200 allocation, the smaller of its share and the account's $500.
    account_id = await _api_account(factory, [worker])
    learning = (await _read(factory, actor_id=worker))["agents"][0]
    assert (learning["status"], learning["share"], learning["available_units"], learning["allocation_remaining"],
            learning["account_remaining_units"]) == (
        "learning", "allocation", Decimal("200.000000"), Decimal("200.000000"), Decimal("500.000000"))
    assert learning["available_hours"] is None
    with pytest.raises(SupplierQuotaError) as refused:
        async with factory() as db:
            await SupplierCapacityService(db).set_model(account_id, "local.qwen.medium",
                                                        SupplierModelSettingUpdate(person_weight=Decimal("1")))
    assert refused.value.code == "supplier_local_model"


async def test_api_weight_from_settled_reports_and_worked_example_b(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    task = scenario.tasks["planned"]
    await _effort(factory, task, 5.0)
    account_id = await _api_account(factory, [worker])

    # Without a weight the expected charge is the account default.
    for index, (cost, hours) in enumerate([("16", 2), ("12", 1.5), ("40", 4)]):
        start = NOW + index * 5 * H
        clock.set(start)
        run_id = await _start(factory, worker, task, start)
        if index == 0:
            assert (await _charge(factory, run_id)).expected_amount == Decimal("10.000000")
        end = start + timedelta(hours=hours)
        await _end(factory, run_id, end)
        clock.set(end)
        await _report_usage(factory, worker, run_id, _report(start, end, reported_cost=Decimal(cost), currency="USD"))
    model = (await _read(factory, account_id=account_id))["models"][0]
    # Samples 8, 8 and 10 per hour: the weight is the median, $8/h.
    assert (model["weight"]["weight_per_hour"], model["weight"]["source"], model["weight"]["sample_count"]) == (
        Decimal("8.000000"), "measured", 3)
    # $500 - $68 spent leaves $432: 54 hours at $8/h.
    assert (model["available_units"], model["available_hours"]) == (Decimal("432.000000"), Decimal("54.000000"))

    # Worked example B: astra begins a 5 h task, expected 5 × $8 = $40.
    clock.set(NOW + 20 * H)
    run_id = await _start(factory, worker, task, NOW + 20 * H)
    assert (await _charge(factory, run_id)).expected_amount == Decimal("40.000000")
    agent = (await _read(factory, actor_id=worker))["agents"][0]
    # The agent's $200 allocation less $68 spent and $40 reserved leaves $92 of the account's $392: 11.5 hours.
    assert (agent["account_remaining_units"], agent["allocation_remaining"]) == (
        Decimal("392.000000"), Decimal("92.000000"))
    assert (agent["available_units"], agent["available_hours"]) == (Decimal("92.000000"), Decimal("11.500000"))

    # Without an allocation the agent is handed no work, so it has nothing available.
    async with factory() as db:
        await SupplierLimitService(db).remove_allocation(account_id, worker, SupplierAllocationSet(amount=0))
    missing = (await _read(factory, actor_id=worker))["agents"][0]
    assert (missing["reason"], missing["allocation_remaining"], missing["available_units"],
            missing["available_hours"]) == ("agent_cost_allocation_missing", None, Decimal("0.000000"), Decimal("0"))
    async with factory() as db:
        await SupplierLimitService(db).set_allocation(account_id, worker, SupplierAllocationSet(
            amount=Decimal("200"), reason="Restore the share"))

    # Planning readers see the hours, never money or weights.
    async with factory() as db:
        masked = (await SupplierCapacityService(db).read(account_id=account_id, access="percent"))["agents"][0]
    assert masked["available_hours"] == Decimal("11.500000")
    assert masked["available_units"] is None and masked["account_remaining_units"] is None
    assert masked["weight"]["weight_per_hour"] is None and masked["windows"][0]["remaining"] is None


async def test_capacity_routes_and_catalog_and_binding_reads(delivery_store, clock, operator_key):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    worker = scenario.actors[0]
    account_id = await _api_account(factory, [worker])
    async with _client() as client:
        refused = await client.put(f"/api/supplier-accounts/{account_id}/models/{CATALOG_KEY}", headers=PM,
                                   json={"person_weight": "8"})
        assert refused.status_code == 403
        empty = await client.put(f"/api/supplier-accounts/{account_id}/models/{CATALOG_KEY}", headers=OPERATOR,
                                 json={})
        assert empty.status_code == 422
        put = await client.put(f"/api/supplier-accounts/{account_id}/models/{CATALOG_KEY}", headers=OPERATOR,
                               json={"person_weight": "8", "reason": "Provider pricing"})
        assert put.status_code == 200, put.text
        assert put.json()["status"] == "available" and Decimal(put.json()["available_hours"]) == Decimal("62.5")

        read = await client.get("/api/supplier-capacity", headers=PM, params={"catalog_key": CATALOG_KEY})
        assert read.status_code == 200, read.text
        body = read.json()
        assert body["models"][0]["account_id"] == account_id
        assert [agent["actor_id"] for agent in body["agents"]] == [worker]
        missing = await client.get("/api/supplier-capacity", headers=PM, params={"account_id": 999})
        assert missing.status_code == 404
        worker_read = await client.get("/api/supplier-capacity",
                                       headers={"X-Agent-API-Key": scenario.actor_keys[0]})
        # A worker reads only its own agent: no models, no other accounts or agents.
        assert worker_read.status_code == 200 and worker_read.json()["models"] == []
        assert [agent["actor_id"] for agent in worker_read.json()["agents"]] == [worker]
        worker_other = await client.get("/api/supplier-capacity", params={"account_id": account_id},
                                        headers={"X-Agent-API-Key": scenario.actor_keys[0]})
        assert worker_other.status_code == 403

        catalog = await client.get("/api/agent/model-catalog", headers=PM)
        assert catalog.status_code == 200, catalog.text
        by_key = {item["key"]: item for item in catalog.json()}
        assert by_key[CATALOG_KEY]["capacity"]["status"] == "available"
        assert Decimal(by_key[CATALOG_KEY]["capacity"]["available_hours"]) == Decimal("62.5")
        assert by_key["local.qwen.medium"]["capacity"]["reason"] == "local_model"
        one = await client.get(f"/api/agent/model-catalog/{CATALOG_KEY}", headers=PM)
        assert one.json()["capacity"]["account_id"] == account_id

        bindings = await client.get("/api/agent/model-bindings", headers=PM)
        assert bindings.status_code == 200, bindings.text
        by_actor = {item["actor_id"]: item for item in bindings.json()}
        assert by_actor[worker]["capacity"]["status"] == "available"
        assert by_actor[worker]["capacity"]["actor_id"] == worker
        other = scenario.actors[1]
        assert by_actor[other]["capacity"]["reason"] == "supplier_account_not_set"
        async with factory() as db:
            binding_id = await db.scalar(select(AgentModelBinding.id).where(AgentModelBinding.actor_id == worker))
        single = await client.get(f"/api/agent/model-bindings/{binding_id}", headers=PM)
        assert single.json()["capacity"]["share"] == "allocation"


@contextmanager
def _counted(db):
    engine = db.sync_session.get_bind()
    statements = []

    def count(*_args):
        statements.append(1)

    event.listen(engine, "before_cursor_execute", count)
    try:
        yield statements
    finally:
        event.remove(engine, "before_cursor_execute", count)


async def _add_models(factory, account_id, actor_id, first, count):
    async with factory() as db:
        for index in range(first, first + count):
            entry = AgentModelCatalogEntry(key=f"anthropic.model-{index:03d}.high", provider="Anthropic",
                                           configured_model_alias=f"model-{index}", reasoning_tier=2, effort="high",
                                           context_tier="large", cost_tier="medium", latency_tier="balanced")
            db.add(entry)
            await db.flush()
            db.add(AgentModelBinding(actor_id=actor_id, model_catalog_id=entry.id, is_default=False))
            db.add(SupplierModelSetting(account_id=account_id, catalog_entry_id=entry.id, person_weight=Decimal("2"),
                                        weight_per_hour=Decimal("2"), weight_source="person", sample_count=0,
                                        revision=1))
        await db.commit()


async def test_catalog_and_binding_reads_take_the_same_queries_for_few_and_many_models(delivery_store, clock):
    factory, scenario, _ = delivery_store
    _, pm_id, _, _ = await _store(factory, scenario)
    worker = scenario.actors[0]
    account_id = await _api_account(factory, [worker])

    async def queries():
        async with factory() as db:
            pm = await db.get(AgentActor, pm_id)
            service = AgentModelCatalogService(db)
            with _counted(db) as catalog:
                entries = await service.list_catalog(pm)
            with _counted(db) as bindings:
                bound = await service.list_bindings(pm)
        assert all(entry.capacity is not None for entry in entries)
        assert all(binding.capacity is not None for binding in bound)
        # Catalog and binding reads say how far the capacity they show can be trusted.
        assert {entry.capacity.observation.state for entry in entries if entry.key.startswith("anthropic.model-")} == {
            "current"}
        assert all(binding.capacity.observation.state in {"current", "unavailable"} for binding in bound)
        assert {entry.capacity.status for entry in entries if entry.key.startswith("anthropic.model-")} == {
            "available"}
        return len(entries), len(catalog), len(bindings)

    await _add_models(factory, account_id, worker, 0, 3)
    few_entries, few_catalog, few_bindings = await queries()
    await _add_models(factory, account_id, worker, 3, 48)
    many_entries, many_catalog, many_bindings = await queries()
    assert many_entries - few_entries == 48
    assert (many_catalog, many_bindings) == (few_catalog, few_bindings)


async def test_a_window_that_excludes_the_model_is_not_an_input(delivery_store, clock):
    factory, scenario, _ = delivery_store
    _, _, entry_id, _ = await _store(factory, scenario)
    async with factory() as db:
        created = await SupplierQuotaService(db).create_account(SupplierAccountCreate(
            name="Claude", provider="anthropic", harness="claude-code", kind="subscription"))
    async with factory() as db:
        await SupplierQuotaService(db).update_window(created["id"], "weekly", SupplierWindowUpdate(
            applies_to=["anthropic.claude-sonnet-5-5.high"]))
    async with factory() as db:
        account = await db.get(SupplierAccount, created["id"])
        entry = await db.get(AgentModelCatalogEntry, entry_id)
        excluded = await SupplierCapacityService(db).capacity(account, entry)
    assert (excluded["status"], excluded["reason"], excluded["windows"]) == ("unknown", "window_not_applicable", [])


MIGRATION = importlib.import_module("app.migrations.versions.20261206_0054_supplier_model_settings")


@pytest.mark.parametrize(
    "dialect",
    [
        pytest.param("sqlite", marks=pytest.mark.sqlite),
        pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network]),
    ],
)
def test_model_settings_migration_applies_and_downgrades(dialect, request, tmp_path, configure_database):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_supplier_models.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, MIGRATION.revision)
            assert "supplier_model_settings" in inspect(db).get_table_names()
            command.downgrade(config, MIGRATION.down_revision)
            assert "supplier_model_settings" not in inspect(db).get_table_names()
            command.upgrade(config, MIGRATION.revision)
            accounts = sa.table("supplier_accounts", sa.column("id"), sa.column("key"), sa.column("name"),
                                sa.column("provider"), sa.column("kind"), sa.column("quota_unit"),
                                sa.column("created_by"), sa.column("revision"), sa.column("created_at"),
                                sa.column("updated_at"))
            db.execute(accounts.insert().values(key="anthropic-claude-code-subscription", name="Claude",
                                                provider="anthropic", kind="subscription", quota_unit="percent",
                                                created_by="auto", revision=1, created_at=NOW, updated_at=NOW))
            entries = sa.table("agent_model_catalog_entries", sa.column("id"), sa.column("key"), sa.column("provider"),
                               sa.column("configured_model_alias"), sa.column("reasoning_tier"),
                               sa.column("context_tier"), sa.column("cost_tier"), sa.column("latency_tier"),
                               sa.column("created_at"), sa.column("updated_at"))
            db.execute(entries.insert().values(key=CATALOG_KEY, provider="Anthropic", configured_model_alias="opus",
                                               reasoning_tier=3, context_tier="large", cost_tier="high",
                                               latency_tier="balanced", created_at=NOW, updated_at=NOW))
            account = db.scalar(select(accounts.c.id))
            entry = db.scalar(select(entries.c.id))
            with pytest.raises(sa.exc.IntegrityError):
                with db.begin_nested():
                    db.execute(SupplierModelSetting.__table__.insert().values(
                        account_id=account, catalog_entry_id=entry, weight_per_hour=Decimal("2"), revision=1,
                        created_at=NOW, updated_at=NOW))
            db.execute(SupplierModelSetting.__table__.insert().values(
                account_id=account, catalog_entry_id=entry, person_weight=Decimal("2"),
                weight_per_hour=Decimal("2"), weight_source="person", revision=1, created_at=NOW, updated_at=NOW))
            db.commit()
            with pytest.raises(RuntimeError, match="discard supplier model weights"):
                command.downgrade(config, MIGRATION.down_revision)
            db.rollback()
    finally:
        engine.dispose()
