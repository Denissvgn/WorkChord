"""What recorded quota evidence allows: newer readings, expiry, resets, misbound evidence, sharing and access."""

import json
from datetime import timedelta
from decimal import Decimal
from types import SimpleNamespace

import pytest
from sqlalchemy import select, update

from app.authority import Authority
from app.cli.iteration_ci import Hold
from app.cli.iteration_limits import SubscriptionGate
from app.database import Base
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry
from app.models.supplier_quota import (
    SupplierAccount,
    SupplierDispatchHold,
    SupplierQuotaLedgerEntry,
    SupplierQuotaWindow,
    SupplierQuotaWindowState,
)
from app.models.task import Task
from app.schemas.supplier_quota import (
    QuotaObservation,
    SupplierAllocationSet,
    SupplierActorLink,
    SupplierCapacityRead,
    SupplierObservationCreate,
    SupplierQuotaMeasurement,
)
from app.services import quota_planning, work_metrics
from app.services.agent_routing_service import AgentRoutingConflictError
from app.services.capacity_service import CapacityService
from app.services.supplier_capacity_service import SupplierCapacityService
from app.services.supplier_limit_service import SupplierLimitService
from app.services.supplier_quota_service import SupplierQuotaError, SupplierQuotaService, quota_observation
from app.utils.time import as_utc
from tests.support.authority import as_authority, http_authority_override  # noqa: F401
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_iteration_limits import snapshot
from tests.test_quota_planning import _agent, _calendar, _in_project, _issues, _iteration, _row, _work
from tests.test_supplier_capacity import clock as supplier_clock, run_clock  # noqa: F401
from tests.test_supplier_quota import (  # noqa: F401
    CATALOG_KEY,
    NOW,
    OPERATOR,
    RESETS,
    _client,
    _measurement,
    _store,
    _subscription_account,
    _worker,
    operator_key,
)
from tests.test_supplier_run_charges import _api_account, _end, _entries, _grant, _start

H = timedelta(hours=1)
SECOND = timedelta(seconds=1)
STARTS = {"current", "not_applicable"}


@pytest.fixture
def clock(supplier_clock, monkeypatch):  # noqa: F811
    for module in (quota_planning, work_metrics):
        monkeypatch.setattr(module, "utc_now", lambda: supplier_clock.now())
    return supplier_clock


async def _report(factory, actor_id, used, *, resets=RESETS, observed, **extra):
    async with factory() as db:
        return await SupplierQuotaService(db).record_measurement(
            await db.get(AgentActor, actor_id),
            SupplierQuotaMeasurement(**_measurement(used, observed=observed, resets=resets, **extra)))


async def _agent_capacity(factory, actor_id, catalog_key=None):
    async with factory() as db:
        read = await SupplierCapacityService(db).read(actor_id=actor_id, catalog_key=catalog_key)
    # Every server answer fits the published shape.
    return SupplierCapacityRead.model_validate(read).model_dump(mode="json")["agents"][0]


async def _seen(factory, actor_id, catalog_key=None):
    found = (await _agent_capacity(factory, actor_id, catalog_key))["observation"]
    return found["state"], found["reason"], found["next_action"]


async def _rows(factory, *models):
    """Full copies of whole tables, every column included."""
    async with factory() as db:
        return {model.__tablename__: [dict(row) for row in (await db.execute(
            select(model.__table__).order_by(*model.__table__.primary_key.columns))).mappings()] for model in models}


async def _everything(factory):
    async with factory() as db:
        return {table.name: sorted(repr(tuple(row)) for row in (await db.execute(select(table))).all())
                for table in Base.metadata.sorted_tables}


@pytest.mark.parametrize(("stored", "newer", "hours", "left", "left_after", "findings"), [
    # 76.57 points of dated work: a margin of 0.43 points on the recorded reading.
    ("23", 24, 76.57, 77, 76, {"supplier_quota_drift"}),
    ("46", 86, 40, 54, 14, {"supplier_quota_drift", "supplier_quota_overcommitted"}),
])
async def test_a_newer_reading_is_shown_before_and_changes_the_plan_after_it_is_recorded(
        delivery_store, clock, tmp_path, stored, newer, hours, left, left_after, findings):
    factory, _, _ = delivery_store
    async with factory() as db:
        account = SupplierAccount(key="team-subscription", name="Team subscription", provider="anthropic",
                                  harness="claude-code", kind="subscription", quota_unit="percent",
                                  created_by="person", revision=1)
        db.add(account)
        await db.flush()
        db.add(SupplierQuotaWindow(account_id=account.id, key="weekly", applies_to=[], quota_limit=Decimal(100),
                                   revision=1))
        iteration = _iteration("Replay", NOW.date(), NOW.date() + timedelta(days=11), _calendar())
        profile, _ = await _agent(db, "replay", CATALOG_KEY, account, "1.0")
        row = _row(iteration, profile, "Replay agent")
        db.add_all([iteration, row])
        await db.flush()
        db.add(_work(row, "Dated work", hours, start_date=NOW.date(), end_date=RESETS.date()))
        await db.commit()
        actor_id = await db.scalar(select(AgentActor.id).where(AgentActor.name == "replay"))
        account_id, iteration_id = account.id, iteration.id
    await _report(factory, actor_id, stored, observed=NOW)
    clock.set(NOW + 3 * H)

    async def decision():
        async with factory() as db:
            issues, plan = await _issues(db, iteration_id)
        (usage,) = plan.utilization
        return {item["code"]: item for item in issues}, usage, await _agent_capacity(factory, actor_id)

    before, usage, capacity = await decision()
    # The recorded reading is valid, has no reservations or estimates and covers the work.
    assert not before and Decimal(capacity["available_units"]) == left
    window, = capacity["windows"]
    assert (Decimal(window["estimated"]), Decimal(window["reserved"]), window["stale"]) == (0, 0, False)
    observation = capacity["observation"]
    assert (observation["state"], observation["reason"], observation["confidence"]) == (
        "current", "newer_reading_unknown", "measured")
    assert (observation["age_seconds"], observation["window_key"]) == (3 * 3600, "weekly")
    assert observation["observed_at"] == NOW.isoformat().replace("+00:00", "Z")
    assert usage["observation"]["state"] == "current" and usage["observation"]["age_seconds"] == 3 * 3600

    # The host compares the live reading, shows both figures, holds and writes nothing.
    untouched = await _everything(factory)
    gate = SubscriptionGate(
        actor_id, account_id, tmp_path / "journal.json", capacity=lambda: capacity,
        resolve=lambda: {"actor_id": actor_id, "account_id": account_id, "status": "set"},
        measure=lambda payload: pytest.fail("A comparison reports nothing"),
        read=lambda: snapshot(newer, RESETS), clock=clock.now)
    with pytest.raises(Hold, match="Refresh usage before dispatch"):
        gate.check(report=False)
    shown, = gate.comparison["windows"]
    assert (shown["key"], shown["state"], gate.comparison["synchronized"]) == ("weekly", "unsynchronized", False)
    assert [Decimal(shown[side][field]) for side in ("recorded", "observed") for field in ("used", "remaining")] == [
        Decimal(stored), left, newer, left_after]
    assert not (tmp_path / "journal.json").exists() and await _everything(factory) == untouched
    unchanged, _, capacity = await decision()
    assert not unchanged and Decimal(capacity["available_units"]) == left

    # Recorded through the existing measurement, the newer reading decides at once.
    await _report(factory, actor_id, newer, observed=clock.now())
    after, usage, capacity = await decision()
    assert set(after) == findings
    drift = after["supplier_quota_drift"]
    assert (drift["available_units"], drift["planned_units"]) == (left_after, hours)
    assert drift["observation"]["state"] == "current" and drift["observation"]["age_seconds"] == 0
    assert Decimal(capacity["available_units"]) == left_after and capacity["observation"]["age_seconds"] == 0


async def test_a_reading_ends_after_a_day_and_at_the_reset(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor, other = scenario.actors
    account = await _subscription_account(factory, [actor])
    await _subscription_account(factory, [other], name="Second subscription")
    unmeasured = ("unavailable", "quota_not_measured", "report_reading")
    assert await _seen(factory, actor) == unmeasured
    await _report(factory, actor, 40, observed=NOW)
    history = await _rows(factory, SupplierQuotaLedgerEntry)

    clock.set(NOW + 24 * H)
    assert (await _seen(factory, actor))[0] == "current"
    clock.set(NOW + 24 * H + SECOND)
    assert await _seen(factory, actor) == ("expired", "quota_reading_expired", "report_reading")
    clock.set(RESETS - SECOND)
    assert (await _seen(factory, actor))[0] == "expired"
    clock.set(RESETS)
    capacity = await _agent_capacity(factory, actor)
    # The projected full window is an assumption, not a reading.
    assert Decimal(capacity["available_units"]) == 100
    observation = capacity["observation"]
    assert (observation["state"], observation["confidence"], observation["observed_at"]) == ("reset", "assumed", None)
    # The second account never had a reading, and none of these reads wrote history.
    assert await _seen(factory, other) == unmeasured
    assert await _rows(factory, SupplierQuotaLedgerEntry) == history
    async with factory() as db:
        window, = (await SupplierQuotaService(db).get_account(account))["windows"]
    assert window["observation"]["state"] == "reset"


async def test_a_reading_near_its_reset_is_valid_only_until_the_reset(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor = scenario.actors[0]
    await _subscription_account(factory, [actor])
    clock.set(RESETS - H)
    await _report(factory, actor, 40, observed=RESETS - H)
    observation = (await _agent_capacity(factory, actor))["observation"]
    assert observation["state"] == "current" and observation["expires_at"] == observation["resets_at"]
    clock.set(RESETS)
    assert (await _seen(factory, actor))[0] == "reset"


async def test_a_run_started_after_an_unobserved_reset_does_not_make_the_window_measured(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    actor = scenario.actors[0]
    await _subscription_account(factory, [actor])
    await _report(factory, actor, 40, observed=NOW)
    started = RESETS + H
    clock.set(started)
    run = await _start(factory, actor, scenario.tasks["planned"], started)
    capacity = await _agent_capacity(factory, actor)
    window, = capacity["windows"]
    # The run wrote the new instance and its estimate, but nobody has read the provider since the reset.
    assert Decimal(window["estimated"]) > 0 and not window["reset_pending"]
    assert (window["source"], capacity["observation"]["state"]) == ("window_reset", "reset")
    await _end(factory, run, started + H)
    clock.set(started + H)
    await _report(factory, actor, 5, observed=started + H, resets=RESETS + timedelta(days=7))
    assert (await _seen(factory, actor))[0] == "current"


async def test_a_session_window_reported_as_the_week_does_not_shorten_it(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor, other = scenario.actors
    account = await _subscription_account(factory, [actor])
    await _subscription_account(factory, [other], name="Second subscription")
    await _report(factory, actor, 100, observed=NOW)
    await _report(factory, other, 30, observed=NOW)
    exhausted = ("exhausted", "supplier_quota_exhausted", "wait_for_reset")
    assert await _seen(factory, actor) == exhausted
    before = await _rows(factory, SupplierQuotaWindowState, SupplierDispatchHold, SupplierQuotaLedgerEntry)

    clock.set(NOW + H)
    await _report(factory, actor, 10, observed=NOW + H, resets=NOW + 5 * H)
    after = await _rows(factory, SupplierQuotaWindowState, SupplierDispatchHold, SupplierQuotaLedgerEntry)
    assert after["supplier_quota_window_states"] == before["supplier_quota_window_states"]
    assert after["supplier_dispatch_holds"] == before["supplier_dispatch_holds"]
    # The reading is kept for the record beside the unchanged history.
    *kept, added = after[SupplierQuotaLedgerEntry.__tablename__]
    assert kept == before[SupplierQuotaLedgerEntry.__tablename__]
    assert (added["account_id"], added["kind"], added["amount"]) == (account, "observation", 0)
    assert added["details"]["superseded_reason"] == "reset_before_recorded_window"
    # The five hours pass: the week is still used up, and WorkChord still refuses the work.
    clock.set(NOW + 6 * H)
    assert await _seen(factory, actor) == exhausted
    async with factory() as db:
        refusal = await SupplierLimitService(db).refusal_for(await db.get(AgentActor, actor))
    assert isinstance(refusal, AgentRoutingConflictError) and refusal.code == "supplier_quota_exhausted"
    detail = json.dumps(refusal.__dict__, default=str)
    assert '"source": "measured"' in detail and NOW.isoformat() in detail
    assert (await _seen(factory, other))[0] == "current"


@pytest.mark.parametrize(("earlier", "applied"), [(30 * SECOND * 60, True), (H, True), (H + SECOND, False)])
async def test_a_small_correction_of_the_reset_still_applies(delivery_store, clock, earlier, applied):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor = scenario.actors[0]
    account = await _subscription_account(factory, [actor])
    await _report(factory, actor, 40, observed=NOW)
    clock.set(NOW + H)
    await _report(factory, actor, 45, observed=NOW + H, resets=RESETS - earlier)
    async with factory() as db:
        state = await db.scalar(select(SupplierQuotaWindowState))
        assert (as_utc(state.resets_at), int(state.used)) == ((RESETS - earlier, 45) if applied else (RESETS, 40))
        # A person can still correct a wrong recorded reset by more than that.
        await SupplierQuotaService(db).record_observation(account, SupplierObservationCreate(
            window_key="weekly", used=Decimal(45), resets_at=RESETS - timedelta(days=1), observed_at=NOW + H))
    observation = (await _agent_capacity(factory, actor))["observation"]
    assert (observation["state"], observation["confidence"]) == ("current", "person")
    await _report(factory, actor, 46, observed=NOW + H + SECOND * 60, resets=RESETS - timedelta(days=1))
    async with factory() as db:
        assert int((await db.scalar(select(SupplierQuotaWindowState))).used) == 46


async def test_a_measured_reset_replaces_an_assumed_one(delivery_store, clock):
    """After an unobserved reset the next one is only projected; a provider can have started the week elsewhere."""
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    actor = scenario.actors[0]
    await _subscription_account(factory, [actor])
    await _report(factory, actor, 40, observed=NOW)
    clock.set(RESETS + 8 * 24 * H)
    await _start(factory, actor, scenario.tasks["planned"], clock.now())
    real = RESETS + timedelta(days=12)
    await _report(factory, actor, 7, observed=clock.now(), resets=real)
    observation = (await _agent_capacity(factory, actor))["observation"]
    assert observation["state"] == "current" and observation["resets_at"] == real.isoformat().replace("+00:00", "Z")


async def test_late_future_and_foreign_readings_allow_nothing(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor, other = scenario.actors
    await _subscription_account(factory, [actor])
    second = await _subscription_account(factory, [other], name="Second subscription")
    clock.set(NOW + 2 * H)
    await _report(factory, actor, 100, observed=NOW + 2 * H)
    states = await _rows(factory, SupplierQuotaWindowState)
    # An older reading arrives late: it is recorded and changes nothing, the models it applies to included.
    scopes = await _rows(factory, SupplierQuotaWindow)
    late = _measurement(10)
    late["windows"][0]["applies_to"] = ["another.model"]
    async with factory() as db:
        await SupplierQuotaService(db).record_measurement(await db.get(AgentActor, actor),
                                                          SupplierQuotaMeasurement(**late))
    assert await _rows(factory, SupplierQuotaWindowState) == states
    assert await _rows(factory, SupplierQuotaWindow) == scopes
    assert (await _seen(factory, actor))[0] == "exhausted"
    ledger = await _rows(factory, SupplierQuotaLedgerEntry)
    with pytest.raises(SupplierQuotaError, match="future"):
        await _report(factory, actor, 10, observed=NOW + 3 * H)
    assert await _rows(factory, SupplierQuotaLedgerEntry) == ledger

    # The agent moves to the other login. A reading taken before the move is not evidence for the new account.
    async with factory() as db:
        await SupplierQuotaService(db).link_actor(second, actor, SupplierActorLink())
    assert await _seen(factory, actor) == ("unavailable", "quota_not_measured", "report_reading")
    late = await _report(factory, actor, 10, observed=NOW + H)
    assert (late["quota_recorded"], late["reason"]) == (False, "supplier_measurement_before_assignment")
    assert (await _seen(factory, actor))[0] == "unavailable"
    assert await _rows(factory, SupplierQuotaWindowState) == states


async def test_a_paused_session_and_its_end_give_no_permission(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor, peer = scenario.actors
    await _subscription_account(factory, [actor, peer])
    until = NOW + 30 * H
    await _report(factory, actor, 40, observed=NOW, session_limited_until=until.isoformat())
    observation = (await _agent_capacity(factory, actor))["observation"]
    assert (observation["state"], observation["reason"], observation["next_action"], observation["expires_at"]) == (
        "paused", "session_limited", "wait_for_session", until.isoformat().replace("+00:00", "Z"))
    # The session belongs to one agent; its peer on the same login may start.
    assert (await _seen(factory, peer))[0] == "current"
    clock.set(until - SECOND)
    assert (await _seen(factory, actor))[0] == "paused"
    # When the pause ends, the reading behind it is too old to start from.
    clock.set(until)
    assert (await _seen(factory, actor))[0] == "expired"


async def test_open_work_can_use_up_a_valid_reading(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    actor = scenario.actors[0]
    await _subscription_account(factory, [actor])
    await _report(factory, actor, 99, observed=NOW)
    await _start(factory, actor, scenario.tasks["planned"], NOW)
    assert await _seen(factory, actor) == ("exhausted", "quota_reserved_by_open_work", "report_reading")
    clock.set(NOW + 25 * H)
    assert (await _seen(factory, actor))[0] == "expired"


async def test_the_worst_window_of_the_model_decides(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor = scenario.actors[0]
    await _subscription_account(factory, [actor])
    body = _measurement(40)
    body["windows"].append({"key": "weekly-model", "used_percent": "100", "applies_to": [CATALOG_KEY],
                            "resets_at": (RESETS + H).isoformat()})
    body["windows"].append({"key": "weekly-other", "used_percent": "100", "applies_to": ["another.model"],
                            "resets_at": (RESETS + 2 * H).isoformat()})
    async with factory() as db:
        await SupplierQuotaService(db).record_measurement(await db.get(AgentActor, actor),
                                                          SupplierQuotaMeasurement(**body))
    observation = (await _agent_capacity(factory, actor))["observation"]
    assert (observation["state"], observation["window_key"]) == ("exhausted", "weekly-model")


async def test_two_adapters_share_one_reading_and_missing_exhausted_and_inapplicable_differ(delivery_store, clock):
    factory, scenario, _ = delivery_store
    _, _, claude, local = await _store(factory, scenario)
    first, second = scenario.actors
    shared = await _subscription_account(factory, [first, second])
    await _report(factory, first, 40, observed=NOW, harness="claude-code")
    await _report(factory, second, 40, observed=NOW, harness="another-adapter")
    pair = [await _agent_capacity(factory, actor) for actor in (first, second)]
    # The account was measured twice and used once.
    assert [Decimal(item["available_units"]) for item in pair] == [60, 60]
    assert pair[0]["observation"] == pair[1]["observation"] and pair[0]["observation"]["state"] == "current"
    assert [entry.used_after for entry in await _entries(factory, shared, ("observation",))] == [40, 40]

    async with factory() as db:
        api_entry = AgentModelCatalogEntry(key="openai.gpt-test.high", provider="openai", configured_model_alias="gpt",
                                           reasoning_tier=3, effort="high", context_tier="large", cost_tier="high",
                                           latency_tier="balanced")
        db.add(api_entry)
        await db.flush()
        agents = {name: AgentActor(name=name, display_name=name, role="worker", api_key_hash=name, scopes="[]")
                  for name in ("unsupported", "unlinked", "paid", "unfunded", "local", "unapproved")}
        agents["local"].quota_free_local = True
        db.add_all(agents.values())
        await db.flush()
        models = {"unsupported": claude, "unlinked": claude, "paid": api_entry.id, "unfunded": api_entry.id,
                  "local": local, "unapproved": local}
        db.add_all(AgentModelBinding(actor_id=agents[name].id, model_catalog_id=model, is_default=True)
                   for name, model in models.items())
        # One runtime can serve two providers: the first agent also runs an approved local model.
        db.add(AgentModelBinding(actor_id=first, model_catalog_id=local, is_default=False))
        (await db.get(AgentActor, first)).quota_free_local = True
        await db.commit()
        ids = {name: agent.id for name, agent in agents.items()}
    await _subscription_account(factory, [ids["unsupported"]], name="Login without a reader")
    api = await _api_account(factory, [ids["paid"]])
    async with factory() as db:
        await SupplierQuotaService(db).link_actor(api, ids["unfunded"], SupplierActorLink())

    assert await _seen(factory, ids["unsupported"]) == ("unavailable", "quota_not_measured", "report_reading")
    assert await _seen(factory, ids["unlinked"]) == ("unavailable", "supplier_account_not_set", "link_account")
    assert await _seen(factory, ids["local"]) == ("not_applicable", "free_local", "none")
    assert await _seen(factory, ids["unapproved"]) == ("unavailable", "quota_local_approval_required", "link_account")
    assert await _seen(factory, ids["unfunded"]) == (
        "unavailable", "agent_cost_allocation_missing", "review_cost_limit")
    assert (await _seen(factory, first))[0] == "current"
    assert await _seen(factory, first, "local.qwen.medium") == ("not_applicable", "free_local", "none")
    # An API account stays in money and needs no provider reading, however long nobody entered one.
    clock.set(NOW + 72 * H)
    paid = await _agent_capacity(factory, ids["paid"])
    assert (paid["quota_unit"], paid["currency"], Decimal(paid["available_units"])) == ("cost", "USD", 200)
    assert paid["observation"] == {**quota_observation("current"), "confidence": "booked", "window_key": "month",
                                   "resets_at": "2027-01-01T00:00:00Z", "revision": paid["observation"]["revision"]}
    async with factory() as db:
        await SupplierLimitService(db).set_allocation(api, ids["paid"], SupplierAllocationSet(
            amount=Decimal(1), reason="Below the smallest reservation"))
    assert await _seen(factory, ids["paid"]) == (
        "exhausted", "agent_cost_allocation_reached", "review_cost_limit")
    async with factory() as db:
        await db.execute(update(SupplierAccount).where(SupplierAccount.id == shared).values(state="disabled"))
        await db.commit()
    assert await _seen(factory, first) == ("unavailable", "supplier_account_disabled", "link_account")


async def _planned_agent(factory, scenario):
    """One subscription agent that plans by quota, with its task, for the reads that use its capacity."""
    async with factory() as db:
        profile, entry = await _agent(db, "planned-agent", CATALOG_KEY, None, None)
        iteration = _iteration("Reads", NOW.date(), NOW.date() + timedelta(days=11), _calendar())
        row = _row(iteration, profile, "Planned agent")
        db.add_all([iteration, row])
        await db.flush()
        work = _work(row, "Dated work", 80, start_date=NOW.date(), end_date=RESETS.date())
        db.add(work)
        await db.flush()
        project = await _in_project(db, iteration, "Reads project")
        work.project_id = project.id
        await db.commit()
        actor = await db.scalar(select(AgentActor.id).where(AgentActor.name == "planned-agent"))
        ids = SimpleNamespace(actor=actor, profile=profile.id, iteration=iteration.id, project=project.id,
                              task=work.id, entry=entry.id)
    ids.account = await _subscription_account(factory, [actor])
    from app.schemas.supplier_quota import SupplierModelSettingUpdate
    async with factory() as db:
        await SupplierCapacityService(db).set_model(ids.account, CATALOG_KEY,
                                                    SupplierModelSettingUpdate(person_weight=Decimal(1)))
    return ids


def _reads(ids):
    day = NOW.date().isoformat()
    return [
        ("GET", f"/api/supplier-capacity?actor_id={ids.actor}"),
        ("GET", "/api/supplier-capacity"),
        ("GET", f"/api/supplier-accounts/{ids.account}"),
        ("GET", f"/api/team-member-profiles/{ids.profile}/capacity?start={day}&end={day}"),
        ("GET", f"/api/iterations/{ids.iteration}/planning-readiness"),
        ("GET", f"/api/iterations/{ids.iteration}/model-targets"),
        ("GET", f"/api/tasks/{ids.task}/model-choice"),
        ("POST", f"/api/iterations/{ids.iteration}/schedule/preview"),
    ]


async def test_reads_and_the_plan_preview_write_nothing_and_one_reading_writes_its_rows(delivery_store, clock,
                                                                                       operator_key):  # noqa: F811
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    ids = await _planned_agent(factory, scenario)
    await _report(factory, ids.actor, 40, observed=NOW)
    # An expired reading, then a reset that nobody wrote yet.
    for moment, state in ((NOW + 25 * H, "expired"), (RESETS + H, "reset")):
        clock.set(moment)
        before = await _everything(factory)
        async with _client() as client:
            for method, path in _reads(ids):
                response = await client.request(method, path, headers=OPERATOR,
                                                json={"changes": []} if method == "POST" else None)
                assert response.status_code == 200, (path, response.text)
                if path.endswith(f"actor_id={ids.actor}"):
                    assert response.json()["agents"][0]["observation"]["state"] == state
                if "/capacity?" in path:
                    assert response.json()["supplier_quota"]["observation"]["state"] == state
                if path.endswith("/planning-readiness"):
                    (usage,), issues = response.json()["quota_utilization"], response.json()["supplier_quota_issues"]
                    assert usage["observation"]["state"] == state
                    assert all(issue["observation"]["state"] == state for issue in issues)
                    assert ("supplier_quota_drift" in {issue["code"] for issue in issues}) == (state == "expired")
        after = await _everything(factory)
        # Using the admin key records that use; nothing else changes.
        assert {name for name in before if before[name] != after[name]} <= {"workspace_authority_state"}

    rows = len(await _entries(factory, ids.account))
    await _report(factory, ids.actor, 5, observed=RESETS + H, resets=RESETS + timedelta(days=7))
    added = (await _entries(factory, ids.account))[rows:]
    assert [(entry.kind, entry.used_after) for entry in added] == [("window_reset", 0), ("observation", 5)]
    assert await _everything(factory) != after


@pytest.mark.usefixtures("http_authority_override")
async def test_a_reader_without_quota_access_learns_no_reading_times(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    ids = await _planned_agent(factory, scenario)
    await _report(factory, ids.actor, 40, observed=NOW)
    restricted = quota_observation("restricted")
    assert QuotaObservation(**restricted).confidence == "none"
    assert {value for key, value in restricted.items() if key not in ("state", "confidence", "next_action")} == {None}
    # A worker of the project reads its plan but no supplier accounts.
    outsider = Authority(None, "agent", projects={ids.project: "manager"}, scopes=frozenset({"tasks:read"}))
    planner = Authority(None, "agent", projects={ids.project: "manager"}, scopes=frozenset({"planning:read"}))
    for authority, expected in ((outsider, "restricted"), (planner, "current")):
        async with factory() as db:
            db.info["authority"] = authority
            basis = await CapacityService(db).capacity_basis(ids.profile)
            issues, plan = await _issues(db, ids.iteration)
            db.info.pop("authority")
        found = [basis["supplier_quota"]["observation"], plan.utilization[0]["observation"],
                 *(issue["observation"] for issue in issues if issue["code"].startswith("supplier_quota"))]
        assert len(found) > 2 and {item["state"] for item in found} == {expected}
        if expected == "restricted":
            assert all(item == restricted for item in found)
    async with _client() as client:
        assert (await as_authority(client, Authority(None, "human")).get("/api/supplier-capacity")).status_code == 403
        person = as_authority(client, "human", project_roles={ids.project: "viewer"})
        reader = (await person.get(f"/api/supplier-capacity?actor_id={ids.actor}")).json()["agents"][0]
        assert reader["observation"]["state"] == "current" and "remaining" not in reader["observation"]
    # A worker reads its own observation with its own key.
    async with factory() as db:
        (await db.get(AgentActor, scenario.actors[0])).supplier_account_id = ids.account
        await db.commit()
    async with _client() as client:
        own = (await client.get("/api/supplier-capacity", headers=_worker(scenario))).json()["agents"]
    assert [item["observation"]["state"] for item in own] == ["current"]


def test_only_a_current_or_inapplicable_observation_starts_a_lane():
    from app.cli.iteration_dispatch import SUPPLIER_EVIDENCE_HOLDS, _supplier_start

    states = set(QuotaObservation.model_json_schema()["properties"]["state"]["enum"])
    actions = set(QuotaObservation.model_json_schema()["properties"]["next_action"]["enum"])
    assert set(SUPPLIER_EVIDENCE_HOLDS) == actions - {"none"} and STARTS < states

    def lane(state, reason=None, action="none", **changes):
        row = {"actor_id": 7, "catalog_key": "vendor.model/high"}
        agent = {"actor_id": 7, "catalog_key": "vendor.model/high",
                 "observation": {**quota_observation(state, reason, action), "age_seconds": 5}, **changes}

        def read(path):
            assert path == "/supplier-capacity?actor_id=7&catalog_key=vendor.model%2Fhigh"
            return {"agents": [agent]}

        try:
            _supplier_start(read, row)
        except Hold as hold:
            return str(hold), row
        return None, row

    for state in states:
        reason, row = lane(state)
        assert (reason is None) == (state in STARTS)
        assert row["quota_observation"]["state"] == state and "age_seconds" not in row["quota_observation"]
        assert reason is None or row["next_owner"] and row["corrective_action"]
    held = {action: lane(state, reason, action) for state, reason, action in (
        ("expired", "quota_reading_expired", "report_reading"),
        ("exhausted", "supplier_quota_exhausted", "wait_for_reset"),
        ("paused", "session_limited", "wait_for_session"),
        ("unavailable", "supplier_account_not_set", "link_account"),
        ("unavailable", "agent_cost_allocation_missing", "review_cost_limit"))}
    assert {action: (reason, row["next_owner"]) for action, (reason, row) in held.items()} == {
        "report_reading": ("supplier_reading_required", "worker"),
        "wait_for_reset": ("supplier_quota_exhausted", "pm"),
        "wait_for_session": ("supplier_session_limited", "worker"),
        "link_account": ("supplier_source_unavailable", "operator"),
        "review_cost_limit": ("agent_cost_allocation_missing", "pm")}
    # An older server without the field, or another agent's row, never reads as permission.
    assert lane("current", observation=None)[0] == "supplier_observation_unavailable"
    assert lane("current", actor_id=8)[0] == "supplier_capacity_unavailable"
