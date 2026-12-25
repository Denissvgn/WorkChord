"""What recorded quota evidence allows: newer readings, expiry, resets, misbound evidence, sharing and access."""

import asyncio
import json
from datetime import datetime, timedelta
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
    SupplierAccountMerge,
    SupplierAllocationSet,
    SupplierActorLink,
    SupplierCapacityRead,
    SupplierCorrectionCreate,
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
    assert added["details"]["superseded_reason"] == "possible_session_window"
    # The five hours pass: the week is still used up, and WorkChord still refuses the work.
    clock.set(NOW + 6 * H)
    assert await _seen(factory, actor) == exhausted
    async with factory() as db:
        refusal = await SupplierLimitService(db).refusal_for(await db.get(AgentActor, actor))
    assert isinstance(refusal, AgentRoutingConflictError) and refusal.code == "supplier_quota_exhausted"
    detail = json.dumps(refusal.__dict__, default=str)
    assert '"source": "measured"' in detail and NOW.isoformat() in detail
    assert (await _seen(factory, other))[0] == "current"


# What a reading does to a recorded state, by who recorded it. WIN: use and reset of the reading. USE: its use, the
# recorded reset stays. NEW: a new window opens. OLD: kept only for the record, nothing changes.
# Each row: how long before the recorded reset it is read, where its reset lies, then the result for use 10, 40, 60
# and 100 against a recorded 40.
OBSERVED_USE = {
    "one hour earlier": (48 * H, -H, "WIN WIN WIN WIN"),
    "one hour earlier, in the last hours": (3 * H, -H, "WIN WIN WIN WIN"),
    "over one hour earlier, in the last hours": (3 * H, -H - SECOND, "OLD USE USE USE"),
    "over one hour earlier, days ahead": (48 * H, -H - SECOND, "WIN WIN WIN WIN"),
    "days earlier, a session ahead": (48 * H, -43 * H, "OLD USE USE USE"),
    "days earlier, six hours ahead": (48 * H, -42 * H, "OLD USE USE USE"),
    "days earlier, over six hours ahead": (48 * H, -42 * H + SECOND, "WIN WIN WIN WIN"),
    "a day earlier": (48 * H, -24 * H, "WIN WIN WIN WIN"),
    "equal": (48 * H, 0 * H, "WIN WIN WIN WIN"),
    "equal, in the last hours": (2 * H, 0 * H, "WIN WIN WIN WIN"),
    "one hour later, in the last hours": (2 * H, H, "WIN WIN WIN WIN"),
    "over one hour later, in the last hours": (2 * H, H + SECOND, "OLD WIN WIN WIN"),
    "later, six hours ahead": (2 * H, 4 * H, "OLD WIN WIN WIN"),
    "later, over six hours ahead": (2 * H, 4 * H + SECOND, "WIN WIN WIN WIN"),
    "under a day later": (48 * H, 24 * H - SECOND, "WIN WIN WIN WIN"),
    "a day later": (48 * H, 24 * H, "NEW NEW NEW NEW"),
    "read at the reset": (0 * H, 5 * H, "NEW NEW NEW NEW"),
}
# A person entered use after a passed reset: the use counts like any other, the reset is still an assumption.
ASSUMED_RESET = {label: (before, end, results.replace("USE", "WIN"))
                 for label, (before, end, results) in OBSERVED_USE.items()}
# Nobody touched the window since its reset passed: every measured reading replaces the assumption.
UNTOUCHED = {label: (before, end, results.replace("USE", "WIN").replace("OLD", "WIN"))
             for label, (before, end, results) in OBSERVED_USE.items()}
RECORDED_STATES = {"measured": OBSERVED_USE, "person with a reset": OBSERVED_USE, "estimated": OBSERVED_USE,
                   "person after a passed reset": ASSUMED_RESET, "passed reset, written": UNTOUCHED}
WEEK = timedelta(days=7)


async def _new_agent(factory, name):
    """One more agent with its own subscription account."""
    async with factory() as db:
        entry = await db.scalar(select(AgentModelCatalogEntry.id).where(AgentModelCatalogEntry.key == CATALOG_KEY))
        actor = AgentActor(name=name, display_name=name, role="worker", api_key_hash=name,
                           scopes='["runs:write","tasks:read","tasks:write"]')
        db.add(actor)
        await db.flush()
        db.add(AgentModelBinding(actor_id=actor.id, model_catalog_id=entry, is_default=True))
        await db.commit()
        actor_id = actor.id
    return actor_id, await _subscription_account(factory, [actor_id], name=name)


async def _enter(factory, account_id, used, observed, resets=None):
    """What an admin enters in Quotas, or sends with a reset time."""
    async with factory() as db:
        await SupplierQuotaService(db).record_observation(account_id, SupplierObservationCreate(
            window_key="weekly", used=Decimal(used), observed_at=observed, resets_at=resets))


async def _recorded(factory, account_id):
    """The window's instances, oldest first, and its holds."""
    async with factory() as db:
        states = (await db.execute(select(SupplierQuotaWindowState.__table__).join(
            SupplierQuotaWindow, SupplierQuotaWindow.id == SupplierQuotaWindowState.window_id).where(
            SupplierQuotaWindow.account_id == account_id).order_by(SupplierQuotaWindowState.id))).mappings().all()
        holds = (await db.execute(select(SupplierDispatchHold.__table__).where(
            SupplierDispatchHold.account_id == account_id))).mappings().all()
    return [dict(row) for row in states], [dict(row) for row in holds]


async def _allowed(factory, actor_id):
    """The observation, the dispatcher's hold for this lane, and the server's own refusal."""
    from app.cli.iteration_dispatch import _supplier_start

    capacity = await _agent_capacity(factory, actor_id)
    lane = None
    try:
        _supplier_start(lambda path: {"agents": [capacity]}, {"actor_id": actor_id, "catalog_key": CATALOG_KEY})
    except Hold as hold:
        lane = str(hold)
    async with factory() as db:
        refusal = await SupplierLimitService(db).refusal_for(await db.get(AgentActor, actor_id))
    return capacity["observation"], lane, getattr(refusal, "code", None)


def _gate(tmp_path, actor_id, account_id, capacity, reading, clock, **changes):
    """The host check on a live reading of the week, reading capacity as it was fetched."""
    return SubscriptionGate(**{**dict(
        actor=actor_id, account=account_id, state=tmp_path / f"{actor_id}.json", capacity=lambda: capacity,
        resolve=lambda: {"actor_id": actor_id, "account_id": account_id, "status": "set"},
        measure=lambda payload: pytest.fail("Nothing may be reported"),
        read=lambda: snapshot(*reading), clock=clock.now), **changes})


def _held(gate, **options):
    """Why the host check holds, or None when it allows the next step."""
    try:
        gate.check(**options)
    except Hold as hold:
        return str(hold)
    return None


@pytest.mark.parametrize("recorded", RECORDED_STATES)
async def test_what_each_reading_does_to_each_recorded_state(delivery_store, clock, tmp_path, recorded):
    """Expected results come from the table above; the reset is RESETS in every recorded state."""
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    for label, (before, end, results) in RECORDED_STATES[recorded].items():
        for used, result in zip((10, 40, 60, 100), results.split()):
            at, resets, cell = RESETS - before, RESETS + end, f"{label}, {used}"
            clock.set(RESETS - WEEK - 2 * H)
            actor, account = await _new_agent(factory, cell)
            if recorded in ("measured", "estimated"):
                clock.set(at - H)
                await _report(factory, actor, 40, observed=at - H)
                if recorded == "estimated":
                    await _start(factory, actor, scenario.tasks["planned"], at - H)
            elif recorded == "person with a reset":
                clock.set(at - H)
                await _enter(factory, account, 40, at - H, RESETS)
            else:
                await _report(factory, actor, 70, observed=clock.now(), resets=RESETS - WEEK)
                clock.set(at - H)
                async with factory() as db:
                    window = await db.scalar(select(SupplierQuotaWindow).where(
                        SupplierQuotaWindow.account_id == account))
                    await SupplierQuotaService(db).current_state(await db.get(SupplierAccount, account), window, at - H)
                    await db.commit()
                if recorded == "person after a passed reset":
                    await _enter(factory, account, 40, at - H)
            states, holds = await _recorded(factory, account)
            source = states[-1]["last_source"]
            assert (source, as_utc(states[-1]["resets_at"])) == ({
                "measured": "measured", "estimated": "estimated", "passed reset, written": "window_reset"
            }.get(recorded, "person"), RESETS), cell
            clock.set(at)
            capacity = await _agent_capacity(factory, actor)
            asked = _held(_gate(tmp_path, actor, account, capacity, (used, resets), clock), report=False)

            receipt = await _report(factory, actor, used, observed=at, resets=resets)
            after, holds_after = await _recorded(factory, account)
            state, entry = after[-1], (await _entries(factory, account, ("observation",)))[-1]
            seen, lane, refusal = await _allowed(factory, actor)
            capacity = await _agent_capacity(factory, actor)
            if (after, holds_after) == (states, holds):
                kind = "OLD"
            else:
                assert (state["used"], state["last_source"], as_utc(state["last_observed_at"])) == (
                    used, "measured", at), cell
                kind = ("NEW" if len(after) > len(states) else "USE" if resets != as_utc(state["resets_at"]) else "WIN")
                assert as_utc(state["resets_at"]) == (RESETS if kind == "USE" else resets), cell
            assert kind == result, cell
            again = _gate(tmp_path, actor, account, capacity, (used, resets), clock)
            if result == "OLD":
                assert (receipt["quota_recorded"], receipt["reason"]) == (False, "possible_session_window"), cell
                assert receipt["next_step"]["kind"] == "recheck_weekly_window", cell
                assert (entry.details["superseded_reason"], entry.amount) == ("possible_session_window", 0), cell
                assert (seen["state"], lane, refusal) == ("current", None, None), cell
                # The host check names the reason and both ways out, and asks for no second reading.
                assert "possible_session_window" in asked and resets.isoformat() in asked, cell
                assert "after its reset, or have an admin" in _held(again, report=True), cell
                assert again.comparison["windows"][0]["state"] == "superseded", cell
                continue
            assert (receipt["quota_recorded"], receipt["reason"], receipt["next_step"]) == (True, None, None), cell
            assert "superseded" not in entry.details and (
                entry.details.get("kept_resets_at") == (RESETS.isoformat() if result == "USE" else None)), cell
            assert (seen["state"], lane, refusal) == (
                ("exhausted", "supplier_quota_exhausted", "supplier_quota_exhausted") if used == 100
                else ("current", None, None)), cell
            # Before the report the check asks for it, unless WorkChord holds these figures already.
            known = source == "measured" and used == 40 and (result == "USE" or result == "WIN" and resets == RESETS)
            assert asked == (None if known else "Refresh usage before dispatch"), cell
            # After it, the same live figures leave nothing to record.
            held = _held(again, report=False)
            assert "limit reached" in held if used == 100 else held is None, cell
            assert again.comparison["synchronized"], cell


async def test_a_reset_entered_too_late_does_not_hide_newer_readings(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor = scenario.actors[0]
    account = await _subscription_account(factory, [actor])
    # An admin rounds the first reset to the end of a day, six hours too late.
    await _enter(factory, account, 23, NOW, RESETS + 6 * H)
    clock.set(NOW + 4 * H)
    await _report(factory, actor, 90, observed=clock.now())
    observation, lane, refusal = await _allowed(factory, actor)
    assert (observation["state"], lane, refusal) == ("current", None, None)
    assert Decimal((await _agent_capacity(factory, actor))["available_units"]) == 10
    clock.set(NOW + 5 * H)
    await _report(factory, actor, 100, observed=clock.now())
    observation, lane, refusal = await _allowed(factory, actor)
    assert (observation["state"], observation["expires_at"]) == ("exhausted", RESETS.isoformat().replace("+00:00", "Z"))
    assert lane == refusal == "supplier_quota_exhausted"


async def test_the_linked_accounts_readings_count_after_one_of_another_login(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    first, second = scenario.actors
    await _subscription_account(factory, [first, second])
    await _report(factory, first, 90, observed=NOW)
    clock.set(NOW + H)
    # The second runtime is still signed in to another login, whose week ends two days later.
    await _report(factory, second, 5, observed=clock.now(), resets=RESETS + 48 * H)
    for hours, actor, used, state in ((2, first, 97, "current"), (3, second, 100, "exhausted")):
        clock.set(NOW + hours * H)
        assert (await _report(factory, actor, used, observed=clock.now()))["reason"] is None
        assert Decimal((await _agent_capacity(factory, first))["available_units"]) == 100 - used
        observation, lane, refusal = await _allowed(factory, first)
        assert observation["state"] == state and (lane is None) == (refusal is None) == (state == "current")


async def test_a_use_entered_after_an_unobserved_reset_leaves_the_reset_open(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor = scenario.actors[0]
    account = await _subscription_account(factory, [actor])
    await _report(factory, actor, 40, observed=NOW)
    clock.set(RESETS + 24 * H)
    # Quotas sends no reset time for a window that has a state.
    await _enter(factory, account, 10, clock.now())
    clock.set(RESETS + 26 * H)
    real = RESETS + timedelta(days=5)
    assert (await _report(factory, actor, 100, observed=clock.now(), resets=real))["reason"] is None
    observation, lane, refusal = await _allowed(factory, actor)
    assert (observation["state"], observation["confidence"], observation["expires_at"]) == (
        "exhausted", "measured", real.isoformat().replace("+00:00", "Z"))
    assert lane == refusal == "supplier_quota_exhausted"


@pytest.mark.parametrize("vouched", [True, False])
async def test_a_person_who_names_the_assumed_reset_vouches_for_it(delivery_store, clock, vouched):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor = scenario.actors[0]
    account = await _subscription_account(factory, [actor])
    await _report(factory, actor, 40, observed=NOW)
    clock.set(RESETS + 24 * H)
    await _enter(factory, account, 100, clock.now(), RESETS + WEEK if vouched else None)
    clock.set(RESETS + 25 * H)
    session = clock.now() + 5 * H
    # A session window lowers neither, and only the entry without a reset gives way to more use.
    await _report(factory, actor, 10, observed=clock.now(), resets=session)
    assert (await _allowed(factory, actor))[1:] == ("supplier_quota_exhausted", "supplier_quota_exhausted")
    clock.set(RESETS + 26 * H)
    await _report(factory, actor, 100, observed=clock.now(), resets=session)
    states, _ = await _recorded(factory, account)
    assert as_utc(states[-1]["resets_at"]) == (RESETS + WEEK if vouched else session)


async def test_a_corrected_use_is_not_lowered_by_a_session_window(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor = scenario.actors[0]
    account = await _subscription_account(factory, [actor])
    await _report(factory, actor, 40, observed=NOW)
    clock.set(RESETS + H)
    async with factory() as db:
        await SupplierQuotaService(db).record_correction(account, SupplierCorrectionCreate(
            window_key="weekly", amount=Decimal(100), reason="The provider page shows a used-up week"))
    clock.set(RESETS + 2 * H)
    receipt = await _report(factory, actor, 10, observed=clock.now(), resets=clock.now() + 5 * H)
    assert receipt["reason"] == "possible_session_window"
    assert (await _allowed(factory, actor))[1:] == ("supplier_quota_exhausted", "supplier_quota_exhausted")


@pytest.mark.parametrize("ahead", [timedelta(days=9), timedelta(days=30)])
async def test_a_reset_entered_days_too_far_ahead_can_be_corrected(delivery_store, clock, ahead):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor, other = scenario.actors
    measured = await _subscription_account(factory, [actor])
    entered = await _subscription_account(factory, [other], name="Second subscription")
    # Such a window seems to start only after the genuine week ends.
    for account in (measured, entered):
        await _enter(factory, account, 23, NOW, RESETS + ahead)
    clock.set(NOW + H)
    session = await _report(factory, actor, 10, observed=clock.now(), resets=clock.now() + 5 * H)
    assert session["reason"] == "possible_session_window"
    clock.set(NOW + 2 * H)

    async def corrected(account, agent):
        (state,), _ = await _recorded(factory, account)
        assert (as_utc(state["starts_at"]), as_utc(state["resets_at"]), state["used"]) == (RESETS - WEEK, RESETS, 100)
        assert (await _allowed(factory, agent))[1:] == ("supplier_quota_exhausted", "supplier_quota_exhausted")

    assert (await _report(factory, actor, 100, observed=clock.now()))["reason"] is None
    await corrected(measured, actor)
    # A reset that has already passed is still refused.
    async with factory() as db:
        with pytest.raises(SupplierQuotaError, match="precedes the window"):
            await SupplierQuotaService(db).record_observation(entered, SupplierObservationCreate(
                window_key="weekly", used=Decimal(100), resets_at=NOW + H, observed_at=clock.now()))
    refused = None
    try:
        await _enter(factory, entered, 100, clock.now(), RESETS)
    except SupplierQuotaError as error:
        refused = error.code
    assert refused is None
    await corrected(entered, other)
    # The next genuine week opens as usual.
    clock.set(RESETS + H)
    await _report(factory, actor, 3, observed=clock.now(), resets=RESETS + WEEK)
    assert (await _allowed(factory, actor))[0]["state"] == "current"


async def test_a_moved_window_start_stays_after_the_previous_window(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor = scenario.actors[0]
    account = await _subscription_account(factory, [actor])
    await _report(factory, actor, 40, observed=NOW)
    clock.set(RESETS + H)
    await _report(factory, actor, 5, observed=clock.now(), resets=RESETS + timedelta(days=20))
    clock.set(RESETS + 2 * H)
    await _report(factory, actor, 60, observed=clock.now(), resets=RESETS + timedelta(days=5))
    (old, new), _ = await _recorded(factory, account)
    assert as_utc(new["starts_at"]) == as_utc(old["resets_at"]) == RESETS
    assert (new["used"], as_utc(new["resets_at"])) == (60, RESETS + timedelta(days=5))


@pytest.mark.parametrize("correction", ["weekly reading", "admin", "admin with the reset"])
async def test_a_used_up_session_reported_as_the_week_is_corrected_at_once(delivery_store, clock, correction):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor = scenario.actors[0]
    account = await _subscription_account(factory, [actor])
    await _report(factory, actor, 40, observed=NOW)
    clock.set(NOW + H)
    await _report(factory, actor, 100, observed=clock.now(), resets=clock.now() + 4 * H)
    observation, lane, refusal = await _allowed(factory, actor)
    # It holds the lane until the recorded reset, not only for the session.
    assert (observation["state"], observation["expires_at"]) == ("exhausted", RESETS.isoformat().replace("+00:00", "Z"))
    assert lane == refusal == "supplier_quota_exhausted"
    clock.set(NOW + 2 * H)
    if correction == "weekly reading":
        await _report(factory, actor, 45, observed=clock.now())
    else:
        await _enter(factory, account, 45, clock.now(), RESETS if correction == "admin with the reset" else None)
    observation, lane, refusal = await _allowed(factory, actor)
    assert (observation["state"], lane, refusal) == ("current", None, None)
    _, (hold,) = await _recorded(factory, account)
    assert as_utc(hold["lifted_at"]) == clock.now()


async def test_a_lower_reading_counts_once_its_own_reset_has_passed(delivery_store, clock):
    """The recorded reset is two days late. A lower reading in the last hours waits, the next week's does not."""
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    agent, helped = scenario.actors
    accounts = [await _subscription_account(factory, [agent]),
                await _subscription_account(factory, [helped], name="Second subscription")]
    start = RESETS - 3 * H
    clock.set(start - H)
    for account in accounts:
        await _enter(factory, account, 80, clock.now(), RESETS + 48 * H)
    clock.set(start)
    for actor in (agent, helped):
        assert (await _report(factory, actor, 60, observed=start))["reason"] == "possible_session_window"
        assert Decimal((await _agent_capacity(factory, actor))["available_units"]) == 20
    # The admin's step works at once, the agent's step after the reset that its reading named.
    clock.set(start + H)
    await _enter(factory, accounts[1], 60, clock.now(), RESETS)
    assert Decimal((await _agent_capacity(factory, helped))["available_units"]) == 40
    clock.set(RESETS + H)
    assert (await _report(factory, agent, 2, observed=clock.now(), resets=RESETS + WEEK))["reason"] is None
    assert Decimal((await _agent_capacity(factory, agent))["available_units"]) == 98
    assert (await _allowed(factory, agent))[0]["state"] == "current"


async def test_a_hold_outlives_an_early_reset_and_the_observation_says_so(delivery_store, clock, tmp_path):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor = scenario.actors[0]
    account = await _subscription_account(factory, [actor])
    await _report(factory, actor, 100, observed=NOW)
    clock.set(NOW + H)
    early = RESETS + timedelta(days=3)
    await _report(factory, actor, 5, observed=clock.now(), resets=early)
    held_until = RESETS.isoformat().replace("+00:00", "Z")
    held = ("exhausted", "supplier_quota_exhausted", "wait_for_reset")

    async def check():
        observation, lane, refusal = await _allowed(factory, actor)
        assert (observation["state"], observation["reason"], observation["next_action"]) == held
        assert observation["expires_at"] == held_until and lane == refusal == "supplier_quota_exhausted"
        assert observation["resets_at"] == early.isoformat().replace("+00:00", "Z")

    await check()
    async with factory() as db:
        window, = (await SupplierQuotaService(db).get_account(account))["windows"]
    assert (window["observation"]["state"], window["observation"]["expires_at"], window["state"]["used"]) == (
        "exhausted", RESETS, 5)
    # The live figures are recorded, and still the host check allows no start before the hold ends.
    capacity = await _agent_capacity(factory, actor)
    with pytest.raises(Hold, match=f"no work before {held_until}"):
        _gate(tmp_path, actor, account, capacity, (5, early), clock).check(report=False)
    # Nothing an admin enters for the new window ends the old window's hold.
    clock.set(NOW + 2 * H)
    await _enter(factory, account, 5, clock.now(), early)
    await check()
    clock.set(RESETS - SECOND)
    await _report(factory, actor, 6, observed=clock.now(), resets=early)
    await check()
    clock.set(RESETS)
    observation, lane, refusal = await _allowed(factory, actor)
    assert (observation["state"], lane, refusal) == ("current", None, None)


async def test_a_hold_counts_only_for_the_models_of_its_window(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor = scenario.actors[0]
    await _subscription_account(factory, [actor])
    for hours, used, resets in ((0, 100, RESETS), (1, 5, RESETS + timedelta(days=3))):
        clock.set(NOW + hours * H)
        await _report(factory, actor, 40, observed=clock.now(), windows=[
            {"key": "weekly", "used_percent": "40", "resets_at": RESETS.isoformat()},
            {"key": "weekly-other", "used_percent": str(used), "resets_at": resets.isoformat(),
             "applies_to": ["another.model"]}])
    assert (await _allowed(factory, actor))[0]["state"] == "current"


async def test_a_repeated_report_repeats_its_receipt_and_writes_nothing(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor = scenario.actors[0]
    await _subscription_account(factory, [actor])
    clock.set(NOW + H)
    await _report(factory, actor, 40, observed=NOW + H)
    for observed, used, resets, reason in ((NOW + H, 40, RESETS, None), (NOW, 10, RESETS, "newer_reading_recorded"),
                                           (NOW + H + SECOND, 10, NOW + 5 * H, "possible_session_window")):
        clock.set(NOW + 2 * H)
        first = await _report(factory, actor, used, observed=observed, resets=resets)
        written = await _rows(factory, SupplierQuotaWindowState, SupplierQuotaLedgerEntry)
        again = await _report(factory, actor, used, observed=observed, resets=resets)
        assert await _rows(factory, SupplierQuotaWindowState, SupplierQuotaLedgerEntry) == written
        for receipt in (first, again):
            assert (receipt["quota_recorded"], receipt["reason"]) == (reason is None, reason)


async def test_a_receipt_names_a_kept_reading_beside_a_counted_one(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor = scenario.actors[0]
    await _subscription_account(factory, [actor])

    def windows(weekly, model, resets=RESETS):
        return [{"key": "weekly", "used_percent": str(weekly), "resets_at": RESETS.isoformat()},
                {"key": "weekly-model", "used_percent": str(model), "resets_at": resets.isoformat()}]

    await _report(factory, actor, 40, observed=NOW, windows=windows(40, 70))
    clock.set(NOW + H)
    receipt = await _report(factory, actor, 40, observed=clock.now(), windows=windows(45, 10, NOW + 5 * H))
    assert (receipt["quota_recorded"], receipt["reason"]) == (True, "possible_session_window")
    used = {row["key"]: Decimal(row["used"]) for row in (await _agent_capacity(factory, actor))["windows"]}
    assert used == {"weekly": 45, "weekly-model": 70}


async def test_the_host_check_records_what_the_server_accepts(delivery_store, clock, tmp_path):
    """The real check against the real service: more use, a corrected 100 percent, a new week, and a refusal to send."""
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor = scenario.actors[0]
    account = await _subscription_account(factory, [actor])
    loop, sent, reads = asyncio.get_running_loop(), [], []

    def call(coroutine):
        return asyncio.run_coroutine_threadsafe(coroutine, loop).result(60)

    async def measure(payload):
        sent.append(payload)
        async with factory() as db:
            return await SupplierQuotaService(db).record_measurement(
                await db.get(AgentActor, actor), SupplierQuotaMeasurement(**payload))

    async def check(hours, used, resets, *, report=True):
        clock.set(NOW + hours * H)
        reads.clear()

        def live():
            reads.append(used)
            clock.set(clock.now() + SECOND)
            return snapshot(used, resets)

        gate = _gate(tmp_path, actor, account, None, None, clock, read=live, measure=lambda body: call(measure(body)))
        gate.capacity = lambda: call(_agent_capacity(factory, actor))
        before = len(sent)
        try:
            result = await asyncio.to_thread(gate.check, report=report)
            assert result["windows"]["weekly"]["used"] == f"{used:.6f}"
            hold = None
        except Hold as caught:
            hold = str(caught)
        return hold, len(sent) - before, len(reads)

    # An admin entered a reset six hours too late.
    await _enter(factory, account, 23, NOW, RESETS + 6 * H)
    assert await check(1, 30, RESETS, report=False) == ("Refresh usage before dispatch", 0, 2)
    assert await check(2, 30, RESETS) == (None, 1, 2)
    assert await check(3, 35, RESETS) == (None, 1, 1)
    # A used-up session was sent as the week. The genuine lower figure needs two agreeing readings, then counts.
    clock.set(NOW + 4 * H)
    await _report(factory, actor, 100, observed=clock.now(), resets=clock.now() + 5 * H)
    assert (await _allowed(factory, actor))[1] == "supplier_quota_exhausted"
    assert await check(5, 36, RESETS) == (None, 1, 2)
    assert (await _allowed(factory, actor))[1:] == (None, None)
    # Less use and a reset within a session's reach: one reading, a reason, nothing sent and nothing pending.
    hold, posts, live_reads = await check(6, 10, NOW + 10 * H)
    assert "possible_session_window" in hold and (posts, live_reads) == (0, 1)
    assert "pending" not in json.loads((tmp_path / f"{actor}.json").read_text())
    # More use counts there; the recorded reset stays and the next check is satisfied.
    assert await check(7, 50, NOW + 12 * H) == (None, 1, 1)
    assert await check(8, 50, NOW + 12 * H, report=False) == (None, 0, 1)
    hold, posts, _ = await check(80, 100, RESETS)
    assert "limit reached" in hold and posts == 1
    assert await check(82, 1, RESETS + WEEK) == (None, 1, 2)


async def test_a_reading_overtaken_while_it_is_sent_leaves_nothing_pending(delivery_store, clock, tmp_path):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor, peer = scenario.actors
    account = await _subscription_account(factory, [actor, peer])
    await _report(factory, actor, 40, observed=NOW)
    capacity = await _agent_capacity(factory, actor)
    clock.set(NOW + 2 * H)
    # A peer on the same login records a newer reading between the check's own read and its report.
    await _report(factory, peer, 60, observed=NOW + 2 * H)
    receipt = await _report(factory, actor, 50, observed=NOW + H)
    entries = [{"kind": "observation", "actor_id": actor, "account_id": account, "window_key": "weekly",
                "details": entry.details} for entry in await _entries(factory, account, ("observation",))]
    journal = tmp_path / f"{actor}.json"
    clock.set(NOW + H)
    gate = _gate(tmp_path, actor, account, capacity, (50, RESETS), clock, measure=lambda payload: receipt)
    with pytest.raises(Hold, match="newer_reading_recorded"):
        gate.check(report=True)
    assert set(json.loads(journal.read_text())) == {"binding"}
    # The same when the answer was lost: the ledger shows what became of the reading.
    gate.measure = lambda payload: (_ for _ in ()).throw(TimeoutError())
    with pytest.raises(TimeoutError):
        gate.check(report=True)
    assert "pending" in json.loads(journal.read_text())
    clock.set(NOW + 2 * H)
    later = await _agent_capacity(factory, actor)
    with pytest.raises(Hold, match="newer_reading_recorded"):
        _gate(tmp_path, actor, account, later, (60, RESETS), clock, ledger=lambda: entries[-1:]).check(report=True)
    assert set(json.loads(journal.read_text())) == {"binding"}


async def test_a_merge_gives_the_moved_agent_the_observation_of_the_kept_account(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    kept_agent, moved = scenario.actors
    kept = await _subscription_account(factory, [kept_agent])
    source = await _subscription_account(factory, [moved], name="Second subscription")
    await _report(factory, kept_agent, 100, observed=NOW)
    await _report(factory, moved, 10, observed=NOW)
    assert (await _allowed(factory, moved))[0]["state"] == "current"
    clock.set(NOW + H)
    async with factory() as db:
        await SupplierQuotaService(db).merge_accounts(kept, SupplierAccountMerge(source_account_id=source))
    observation, lane, refusal = await _allowed(factory, moved)
    assert observation["state"] == "exhausted" and lane == refusal == "supplier_quota_exhausted"
    assert observation == (await _allowed(factory, kept_agent))[0]
    # A reading from before the merge belongs to the old login.
    late = await _report(factory, moved, 10, observed=NOW + H - SECOND)
    assert (late["quota_recorded"], late["reason"]) == (False, "supplier_measurement_before_assignment")
    assert (await _allowed(factory, moved))[0]["state"] == "exhausted"
    async with factory() as db:
        window, = (await SupplierQuotaService(db).get_account(source))["windows"]
    assert (window["observation"]["state"], window["observation"]["reason"]) == (
        "unavailable", "supplier_account_disabled")


async def test_a_changed_model_binding_is_judged_by_the_windows_of_the_new_model(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor = scenario.actors[0]
    await _subscription_account(factory, [actor])
    await _report(factory, actor, 40, observed=NOW, windows=[
        {"key": "weekly", "used_percent": "40", "resets_at": RESETS.isoformat()},
        {"key": "weekly-other", "used_percent": "100", "resets_at": RESETS.isoformat(),
         "applies_to": ["another.model"]}])
    assert (await _allowed(factory, actor))[0]["state"] == "current"
    async with factory() as db:
        entry = AgentModelCatalogEntry(key="another.model", provider="anthropic", configured_model_alias="other",
                                       reasoning_tier=3, effort="high", context_tier="large", cost_tier="high",
                                       latency_tier="balanced")
        db.add(entry)
        await db.flush()
        binding = await db.scalar(select(AgentModelBinding).where(AgentModelBinding.actor_id == actor))
        binding.model_catalog_id = entry.id
        await db.commit()
    capacity = await _agent_capacity(factory, actor)
    assert (capacity["catalog_key"], capacity["observation"]["state"], capacity["observation"]["window_key"]) == (
        "another.model", "exhausted", "weekly-other")
    async with factory() as db:
        refusal = await SupplierLimitService(db).refusal_for(await db.get(AgentActor, actor))
    assert refusal.code == "supplier_quota_exhausted"


async def test_an_api_account_starts_the_new_month_with_its_whole_total(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    actor = scenario.actors[0]
    account = await _api_account(factory, [actor])
    turn = datetime(2027, 1, 1, tzinfo=NOW.tzinfo)
    clock.set(turn - H)
    async with factory() as db:
        total = (await SupplierQuotaService(db).get_account(account))["windows"][0]["limit"]
        await SupplierQuotaService(db).record_observation(account, SupplierObservationCreate(
            window_key="month", used=total))
    untouched = await _rows(factory, SupplierQuotaWindowState, SupplierQuotaLedgerEntry)
    clock.set(turn - SECOND)
    async with factory() as db:
        refusal = await SupplierLimitService(db).refusal_for(await db.get(AgentActor, actor))
    observation = (await _agent_capacity(factory, actor))["observation"]
    assert (observation["state"], observation["reason"]) == ("exhausted", refusal.code)
    clock.set(turn)
    capacity = await _agent_capacity(factory, actor)
    async with factory() as db:
        assert await SupplierLimitService(db).refusal_for(await db.get(AgentActor, actor)) is None
    observation = capacity["observation"]
    # Booked spending needs no provider reading, so the turn of the month asks for none.
    assert (observation["state"], observation["confidence"], observation["next_action"]) == ("current", "booked", "none")
    assert observation["resets_at"] == "2027-02-01T00:00:00Z" and capacity["currency"] == "USD"
    assert await _rows(factory, SupplierQuotaWindowState, SupplierQuotaLedgerEntry) == untouched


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
