"""After an agent's session limit, automatic work waits for a new reading of this agent or an admin's entry."""

import asyncio
from datetime import datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import select, update

from app import mcp_server
from app.cli.iteration_ci import Hold
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry
from app.models.supplier_quota import SupplierQuotaWindow, SupplierQuotaWindowState
from app.schemas.supplier_quota import (
    SupplierAccountMerge, SupplierActorLink, SupplierObservationCreate, SupplierQuotaMeasurement,
)
from app.services import supplier_quota_service
from app.services.supplier_quota_service import SupplierQuotaService
from app.utils.time import as_utc
from tests.test_iteration_limits import snapshot
from tests.test_iteration_wake_server import _model, _poll_with
from tests.test_mcp_quota_card_tools import call as call_tool
from tests.test_quota_observation import (  # noqa: F401
    H, NOW, RESETS, SECOND, _agent_capacity, _allowed, _client, _enter, _gate, _measurement, _report, _seen, _store,
    _subscription_account, _worker, clock, delivery_store, run_clock, supplier_clock,
)
from tests.test_supplier_cost_limits import _allocate, _api_account

END = NOW + 2 * H
AWAITED = ("reset", "session_limited", "report_reading")
CURRENT = ("current", "newer_reading_unknown", "none")


async def _limited(factory, scenario, clock, *, used=40):  # noqa: F811
    """Two agents of one account. The first one reported a session limit that ends at END."""
    entries = await _store(factory, scenario)
    first, second = scenario.actors
    account = await _subscription_account(factory, [first, second])
    clock.set(NOW)
    await _report(factory, first, used, observed=NOW, session_limited_until=END.isoformat())
    return first, second, account, entries


async def _enter_window(factory, account, window, at):
    async with factory() as db:
        await SupplierQuotaService(db).record_observation(account, SupplierObservationCreate(
            window_key=window, used=Decimal(41), observed_at=at, resets_at=RESETS))


async def test_the_clock_alone_ends_a_pause_without_a_permission(delivery_store, clock):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, second, *_ = await _limited(factory, scenario, clock)
    clock.set(END - SECOND)
    before = (await _agent_capacity(factory, first))["observation"]
    assert before["state"] == "paused"
    clock.set(END)
    after, lane, refusal = await _allowed(factory, first)
    changed = {"state": "reset", "reason": "session_limited", "next_action": "report_reading", "expires_at": None}
    assert after == {**before, **changed, "age_seconds": before["age_seconds"] + 1}
    # The dispatcher and the coordinator hold. The server itself refuses nothing, so a start by hand stays possible.
    assert (lane, refusal) == ("supplier_reading_required", None)
    assert await _poll_with(factory, first) == (("refresh_capacity", "worker"), [])
    assert await _seen(factory, second) == CURRENT
    # Much later the reading is too old for everybody, and that is what the agent shows then.
    clock.set(NOW + 25 * H)
    assert (await _seen(factory, first))[0] == (await _seen(factory, second))[0] == "expired"


async def test_a_report_of_the_agent_itself_frees_it(delivery_store, clock):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, *_ = await _limited(factory, scenario, clock)
    clock.set(END + SECOND)
    assert await _seen(factory, first) == AWAITED
    await _report(factory, first, 40, observed=clock.now())  # The figure is the same.
    assert await _seen(factory, first) == CURRENT
    # A report that shows no limit ends the next one at once, as before.
    again = clock.now() + H
    clock.set(again)
    await _report(factory, first, 42, observed=again, session_limited_until=(again + 2 * H).isoformat())
    assert (await _seen(factory, first))[0] == "paused"
    clock.set(again + H)
    await _report(factory, first, 42, observed=clock.now())
    assert await _seen(factory, first) == CURRENT


@pytest.mark.parametrize("named", [timedelta(0), -H], ids=["the end", "a time before the end"])
@pytest.mark.parametrize("route", ["REST", "MCP"])
async def test_a_reading_that_still_names_an_ended_limit_frees_the_agent(delivery_store, clock, route, named):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, *_ = await _limited(factory, scenario, clock)

    async def send(**extra):
        body = _measurement("40", observed=clock.now(), **extra)
        if route == "REST":
            async with _client() as http:
                answer = await http.post("/api/agent/supplier-quota/measurements", headers=_worker(scenario), json=body)
            assert answer.status_code == 200, answer.text
            return answer.json()
        mcp_server.set_mcp_session_factory(factory)
        try:
            return await call_tool("agent_report_supplier_quota", scenario.actor_keys[0], payload=body)
        finally:
            mcp_server.reset_mcp_session_factory()

    clock.set(END)
    assert await _seen(factory, first) == AWAITED
    receipt = await send(session_limited_until=(END + named).isoformat())
    assert (receipt["quota_recorded"], receipt["session_limited_until"]) == (True, None)
    assert await _seen(factory, first) == CURRENT
    # A time still ahead is a new limit.
    clock.set(END + SECOND)
    receipt = await send(session_limited_until=(END + H).isoformat())
    assert receipt["quota_recorded"] and receipt["session_limited_until"] is not None
    observation = (await _agent_capacity(factory, first))["observation"]
    assert (observation["state"], as_utc(datetime.fromisoformat(observation["expires_at"]))) == ("paused", END + H)


async def _report_without_window(factory, actor, clock, **extra):  # noqa: F811
    async with factory() as db:
        return await SupplierQuotaService(db).record_measurement(await db.get(AgentActor, actor), SupplierQuotaMeasurement(
            windows=[], observed_at=clock.now(), harness="claude-code", **extra))


@pytest.mark.parametrize("report", ["no window", "no window, the ended time", "a newer reading is recorded", "a session window"])
async def test_a_report_without_a_counted_window_does_not_free_the_agent(delivery_store, clock, report):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, second, *_ = await _limited(factory, scenario, clock)
    clock.set(END + H)
    if report.startswith("no window"):
        receipt = await _report_without_window(factory, first, clock, **(
            {"session_limited_until": END} if "ended time" in report else {}))
        reason = None
    elif report == "a newer reading is recorded":
        await _report(factory, second, 41, observed=clock.now())
        receipt = await _report(factory, first, 40, observed=clock.now() - SECOND)
        reason = "newer_reading_recorded"
    else:
        receipt = await _report(factory, first, 10, observed=clock.now(), resets=clock.now() + 5 * H)
        reason = "possible_session_window"
    assert (receipt["quota_recorded"], receipt["reason"]) == (False, reason)
    assert await _seen(factory, first) == AWAITED and await _seen(factory, second) == CURRENT
    # It also leaves no trace that would hide a reading: one that was observed a little earlier and arrives now counts.
    clock.set(END + H + SECOND)
    observed = clock.now() - SECOND if report.startswith("no window") else clock.now()
    receipt = await _report(factory, first, 41, observed=observed)
    assert receipt["quota_recorded"] and await _seen(factory, first) == CURRENT


async def test_a_report_without_a_window_can_still_set_a_new_limit(delivery_store, clock):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, *_ = await _limited(factory, scenario, clock)
    clock.set(END + SECOND)
    assert not (await _report_without_window(factory, first, clock, session_limited_until=END + H))["quota_recorded"]
    observation = (await _agent_capacity(factory, first))["observation"]
    assert (observation["state"], as_utc(datetime.fromisoformat(observation["expires_at"]))) == ("paused", END + H)


@pytest.mark.parametrize("extra", [{}, {"session_limited_until": NOW + H - SECOND}], ids=["no limit", "a time that is over"])
async def test_a_report_without_a_limit_or_a_window_ends_a_limit_that_still_runs(delivery_store, clock, extra):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, *_ = await _limited(factory, scenario, clock)
    clock.set(NOW + H)
    assert (await _seen(factory, first))[0] == "paused"
    assert not (await _report_without_window(factory, first, clock, **extra))["quota_recorded"]
    assert await _seen(factory, first) == CURRENT
    clock.set(END)
    assert await _seen(factory, first) == CURRENT


async def test_a_late_report_sets_no_limit_that_a_newer_one_did_not_show(delivery_store, clock):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, *_ = await _limited(factory, scenario, clock)
    clock.set(NOW + H)
    await _report_without_window(factory, first, clock)  # Ends the limit. The next one shows none either.
    clock.set(NOW + 2 * H)
    await _report_without_window(factory, first, clock)
    await _report(factory, first, 41, observed=NOW + H + SECOND, session_limited_until=(NOW + 5 * H).isoformat())
    assert await _seen(factory, first) == CURRENT


async def test_a_reading_from_before_the_end_that_shows_no_limit_counts_when_it_arrives_late(delivery_store, clock):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, *_ = await _limited(factory, scenario, clock)
    clock.set(END + SECOND)
    assert await _seen(factory, first) == AWAITED
    await _report(factory, first, 41, observed=END - SECOND)
    assert await _seen(factory, first) == CURRENT


@pytest.mark.parametrize("act", ["another account", "merge", "unlink and link", "confirm the same account"])
async def test_a_person_who_changes_the_account_ends_the_hold(delivery_store, clock, act):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, _, account, _ = await _limited(factory, scenario, clock)
    other = await _subscription_account(factory, [], name="Another login")
    clock.set(END + SECOND)
    await _enter(factory, other, 30, clock.now(), RESETS)
    assert await _seen(factory, first) == AWAITED
    async with factory() as db:
        service = SupplierQuotaService(db)
        if act == "merge":
            await service.merge_accounts(other, SupplierAccountMerge(source_account_id=account))
        else:
            if act == "unlink and link":
                await service.unlink_actor(account, first, SupplierActorLink())
            await service.link_actor(other if act == "another account" else account, first, SupplierActorLink())
    # Confirming the link that exists is no change.
    assert await _seen(factory, first) == (AWAITED if act == "confirm the same account" else CURRENT)


async def test_a_limit_is_over_only_when_agent_and_server_clock_have_passed_it(delivery_store, clock):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, *_ = await _limited(factory, scenario, clock)
    # Two minutes before the end by the clock of WorkChord. The clock of the agent is four minutes ahead.
    clock.set(END - timedelta(minutes=2))
    await _report(factory, first, 41, observed=END + timedelta(minutes=2), session_limited_until=END.isoformat())
    assert (await _seen(factory, first))[0] == "paused"
    clock.set(END + timedelta(minutes=2))
    assert await _seen(factory, first) == AWAITED
    # A report from before the end of a limit that arrives after it: the limit was not over when the agent looked.
    again = END + H
    clock.set(again + SECOND)
    await _report(factory, first, 42, observed=again - SECOND, session_limited_until=again.isoformat())
    assert await _seen(factory, first) == AWAITED


async def test_an_entry_of_an_admin_frees_the_agent_for_good(delivery_store, clock):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, second, account, _ = await _limited(factory, scenario, clock)
    clock.set(END + H)
    await _enter(factory, account, 41, END, RESETS)  # Observed exactly at the end.
    assert await _seen(factory, first) == CURRENT
    await _report(factory, second, 43, observed=clock.now())
    assert await _seen(factory, first) == CURRENT


@pytest.mark.parametrize("reading", ["peer", "entry before the end", "window of another model", "another account"])
async def test_a_reading_that_does_not_answer_for_the_agent_frees_nobody(delivery_store, clock, reading):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, second, account, _ = await _limited(factory, scenario, clock)
    if reading == "window of another model":
        await _model(factory, "anthropic.other.high")
        async with factory() as db:
            db.add(SupplierQuotaWindow(account_id=account, key="other-weekly", quota_limit=100, applies_to=["anthropic.other.high"]))
            await db.commit()
    clock.set(END + SECOND)
    if reading == "peer":
        await _report(factory, second, 41, observed=clock.now())
    elif reading == "entry before the end":
        await _enter(factory, account, 41, END - SECOND, RESETS)
    elif reading == "window of another model":
        await _enter_window(factory, account, "other-weekly", clock.now())
    else:
        await _enter(factory, await _subscription_account(factory, [], name="Another login"), 41, clock.now(), RESETS)
    assert await _seen(factory, first) == AWAITED and await _seen(factory, second) == CURRENT


async def test_an_entry_for_a_window_of_one_of_its_models_frees_the_agent(delivery_store, clock):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, _, account, _ = await _limited(factory, scenario, clock)
    other = await _model(factory, "anthropic.other.high")
    async with factory() as db:
        db.add(AgentModelBinding(actor_id=first, model_catalog_id=other, is_default=False, enabled=False))
        db.add(SupplierQuotaWindow(account_id=account, key="other-weekly", quota_limit=100, applies_to=["anthropic.other.high"]))
        await db.commit()
    clock.set(END + SECOND)
    await _enter_window(factory, account, "other-weekly", clock.now())
    assert await _seen(factory, first) == AWAITED  # The binding is switched off.
    async with factory() as db:
        await db.execute(update(AgentModelBinding).where(AgentModelBinding.model_catalog_id == other).values(enabled=True))
        await db.commit()
    clock.set(END + 2 * SECOND)
    await _enter_window(factory, account, "other-weekly", clock.now())
    assert await _seen(factory, first) == CURRENT


async def test_an_entry_stamped_ahead_does_not_end_a_limit_that_still_runs(delivery_store, clock):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, second, account, _ = await _limited(factory, scenario, clock)
    clock.set(END - timedelta(minutes=2))
    await _enter(factory, account, 41, END + timedelta(minutes=2), RESETS)
    assert (await _seen(factory, first))[0] == "paused"
    clock.set(END - SECOND)
    assert (await _seen(factory, first))[0] == "paused"
    clock.set(END + timedelta(minutes=3))
    assert await _seen(factory, first) == AWAITED and await _seen(factory, second) == CURRENT


async def test_other_kinds_of_quota_keep_their_own_rules(delivery_store, clock):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, _, _, (_, _, _, local_entry) = await _limited(factory, scenario, clock, used=100)
    api_entry = await _model(factory, "openai.gpt-test.high", "openai")
    async with factory() as db:
        paid = AgentActor(name="paid", display_name="paid", role="worker", api_key_hash="paid", scopes="[]")
        db.add(paid)
        await db.flush()
        db.add(AgentModelBinding(actor_id=paid.id, model_catalog_id=api_entry, is_default=True))
        # The first agent also runs an approved local model.
        db.add(AgentModelBinding(actor_id=first, model_catalog_id=local_entry, is_default=False))
        (await db.get(AgentActor, first)).quota_free_local = True
        await db.commit()
        paid = paid.id
    await _allocate(factory, await _api_account(factory, [paid]), paid, 100)
    async with factory() as db:
        await db.execute(update(AgentActor).where(AgentActor.id == paid).values(session_limited_until=END))
        await db.commit()
        local_key = await db.scalar(select(AgentModelCatalogEntry.key).where(AgentModelCatalogEntry.id == local_entry))
    clock.set(END)
    assert await _seen(factory, paid) == ("current", None, "none")
    assert await _seen(factory, first, local_key) == ("not_applicable", "free_local", "none")
    assert await _seen(factory, first) == ("exhausted", "supplier_quota_exhausted", "wait_for_reset")


async def test_the_host_check_reports_an_unchanged_figure_once(delivery_store, clock, tmp_path):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, _, account, _ = await _limited(factory, scenario, clock)
    loop, sent = asyncio.get_running_loop(), []

    def call(coroutine):
        return asyncio.run_coroutine_threadsafe(coroutine, loop).result(60)

    async def measure(payload):
        sent.append(payload)
        async with factory() as db:
            return await SupplierQuotaService(db).record_measurement(
                await db.get(AgentActor, first), SupplierQuotaMeasurement(**payload))

    async def check(report):
        clock.set(clock.now() + timedelta(minutes=1))
        gate = _gate(tmp_path, first, account, None, None, clock, read=lambda: snapshot(40, RESETS),
                     measure=lambda payload: call(measure(payload)))
        gate.capacity = lambda: call(_agent_capacity(factory, first))
        try:
            await asyncio.to_thread(gate.check, report=report)
        except Hold as hold:
            return str(hold), len(sent)
        return None, len(sent)

    clock.set(END)
    assert await check(report=False) == ("Refresh usage before dispatch", 0) and await _seen(factory, first) == AWAITED
    assert await check(report=True) == (None, 1) and await _seen(factory, first) == CURRENT
    assert await check(report=True) == (None, 1)
    assert [window["used_percent"] for window in sent[0]["windows"]] == [40]


# ---------------------------------------------------------------- at the same time

async def test_two_entries_at_the_same_time_both_count(delivery_store, clock):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, second, account, _ = await _limited(factory, scenario, clock)
    async with factory() as db:  # Both agents wait, so that each entry has two rows to lock.
        await db.execute(update(AgentActor).where(AgentActor.id == second).values(session_limited_until=END))
        await db.commit()
    clock.set(END + SECOND)
    await asyncio.wait_for(asyncio.gather(*(_enter(factory, account, used, clock.now(), RESETS) for used in (41, 42))), 60)
    assert await _seen(factory, first) == await _seen(factory, second) == CURRENT


async def test_an_entry_and_a_new_limit_at_the_same_time_keep_the_limit(delivery_store, clock):  # noqa: F811
    factory, scenario, _ = delivery_store
    first, _, account, _ = await _limited(factory, scenario, clock)
    clock.set(END + SECOND)
    await asyncio.wait_for(asyncio.gather(
        _enter(factory, account, 41, clock.now(), RESETS),
        _report(factory, first, 41, observed=clock.now(), session_limited_until=(clock.now() + H).isoformat())), 60)
    assert (await _seen(factory, first))[0] == "paused"


async def test_a_limit_reported_before_the_entry_has_the_lock_is_kept(delivery_store, clock, monkeypatch):  # noqa: F811
    """The entry has found the agent waiting. Before it locks the row, the agent reports the next limit."""
    factory, scenario, _ = delivery_store
    first, _, account, _ = await _limited(factory, scenario, clock)
    clock.set(END + SECOND)
    lock, reported = supplier_quota_service.lock_actors, []

    async def lock_after_the_report(db, actor_ids):
        if not reported:
            reported.append(list(actor_ids))
            if db.bind.dialect.name == "postgresql":
                await _report(factory, first, 41, observed=clock.now(), session_limited_until=(clock.now() + H).isoformat())
        return await lock(db, actor_ids)

    monkeypatch.setattr(supplier_quota_service, "lock_actors", lock_after_the_report)
    await asyncio.wait_for(_enter(factory, account, 41, clock.now(), RESETS), 60)
    assert reported == [[first]]
    # SQLite admits one writer at a time, so there the report cannot come in between.
    expected = "paused" if "postgresql" in str(factory.kw["bind"].url) else "current"
    assert (await _seen(factory, first))[0] == expected
    async with factory() as db:
        assert (await db.scalar(select(SupplierQuotaWindowState.last_source).order_by(SupplierQuotaWindowState.id.desc()))) == "person"
