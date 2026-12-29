"""Supplier limits: API cost totals and per-agent allocations, reservations at run start, weekly dispatch holds."""

import asyncio
import importlib
from datetime import timedelta
from decimal import Decimal

import pytest
import sqlalchemy as sa
from alembic import command
from sqlalchemy import create_engine, func, inspect, select

from app.authority import Authority, AuthorityError
from app.cli.iteration_dispatch import SUPPLIER_LIMIT_HOLDS, _begin_refused
from app.commands import command_transaction
from app.config import get_settings
from app.models.agent import AgentActor, AgentRun, AgentTaskAssignment
from app.models.identity import WorkspaceAuthorityState
from app.models.task import Task
from app.models.supplier_quota import (
    SupplierCostAllocation,
    SupplierDispatchHold,
    SupplierLimitNotice,
    SupplierQuotaLedgerEntry,
    SupplierQuotaWindow,
    SupplierQuotaWindowState,
    SupplierRunCharge,
)
from app.schemas.execution_usage import ExecutionUsageWrite, UsagePricingBasis
from app.schemas.supplier_quota import (
    SupplierAccountCreate,
    SupplierActorLink,
    SupplierAllocationSet,
    SupplierCorrectionCreate,
    SupplierQuotaMeasurement,
    SupplierWindowUpdate,
)
from app.services import (
    agent_work_service,
    backlog_snapshot_service,
    execution_usage_service,
    supplier_limit_service,
    supplier_quota_service,
    supplier_run_service,
    work_metrics,
)
from app.services.agent_routing_service import AgentRoutingConflictError
from app.services.agent_service import hash_api_key
from app.services.execution_usage_service import ExecutionUsageService
from app.services.supplier_limit_service import SupplierLimitService, allocation_remaining
from app.services.supplier_quota_service import SupplierQuotaService
from app.services.supplier_run_service import SupplierRunService
from app.services.upgrade_service import alembic_config
from app.utils.time import as_utc
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_maintenance_window import _begin_work
from tests.test_maintenance_window import _store as _work_store
from tests.test_schedule_follows_actual_dates import NOW, _begin_next, _client, _seed, _submit
from tests.test_supplier_quota import NOW as WEEK_NOW, RESETS, _measurement, _subscription_account
from tests.test_supplier_quota import _store as _quota_store

OPERATOR_KEY = "maintenance-window-operator-fixture"
OPERATOR = {"X-Admin-API-Key": OPERATOR_KEY}
PM = {"X-Agent-API-Key": "maintenance-window-pm-fixture"}
SUPPLIER_MODULES = (supplier_quota_service, supplier_run_service, supplier_limit_service, execution_usage_service)


@pytest.fixture
def clock(monkeypatch):
    """One clock for work, supplier quota and usage reports; it moves only when the test moves it."""
    from app.utils import time

    state = {"now": NOW}
    # real clock: backlog snapshot files are named by the running clock
    monkeypatch.setattr(backlog_snapshot_service, "utc_now", time.utc_now)
    for module in (agent_work_service, work_metrics, time, *SUPPLIER_MODULES):
        monkeypatch.setattr(module, "utc_now", lambda: state["now"])

    def move(**delta):
        state["now"] = state["now"] + timedelta(**delta)
        return state["now"]

    move.set = lambda value: state.update(now=value)
    return move


@pytest.fixture
def operator_key(monkeypatch):
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", OPERATOR_KEY)
    get_settings.cache_clear()
    yield
    monkeypatch.delenv("WORKCHORD_ADMIN_API_KEY")
    get_settings.cache_clear()


async def _api_account(factory, actor_ids, *, limit="100", charge="30", **extra):
    async with factory() as db:
        created = await SupplierQuotaService(db).create_account(SupplierAccountCreate(
            name="OpenAI team", provider="openai", kind="api", currency="USD", month_limit=Decimal(limit),
            default_run_charge=Decimal(charge), **extra))
    for actor_id in actor_ids:
        async with factory() as db:
            await SupplierQuotaService(db).link_actor(created["id"], actor_id, SupplierActorLink())
    return created["id"]


async def _allocate(factory, account_id, actor_id, amount, reason="Share of the team total"):
    async with factory() as db:
        return await SupplierLimitService(db).set_allocation(account_id, actor_id, SupplierAllocationSet(
            amount=Decimal(amount), reason=reason))


async def _report(factory, actor_id, run_id, start, end, report_id="attempt-1", **values):
    body = {"report_id": report_id, "source": "runtime", "provenance": "provider_reported",
            "reporting_mode": "attempt_total", "interval_start": start, "interval_end": end, "coverage": "complete",
            "quantities": {"input_tokens": Decimal("1000")}, **values}
    async with factory() as db:
        actor = await db.get(AgentActor, actor_id)
        return await ExecutionUsageService(db).write(actor, run_id, ExecutionUsageWrite(**body))


async def _report_run(factory, actor_id, run_id, report_id="attempt-1", **values):
    """Report a finished run's usage over its own interval."""
    async with factory() as db:
        run = await db.get(AgentRun, run_id)
        start, end = as_utc(run.started_at), as_utc(run.ended_at)
    return await _report(factory, actor_id, run_id, start, end, report_id, **values)


async def _month(factory, account_id):
    async with factory() as db:
        return await db.scalar(select(SupplierQuotaWindowState).join(
            SupplierQuotaWindow, SupplierQuotaWindow.id == SupplierQuotaWindowState.window_id).where(
            SupplierQuotaWindow.account_id == account_id).order_by(SupplierQuotaWindowState.starts_at.desc()).limit(1))


async def _charge(factory, run_id):
    async with factory() as db:
        return await db.scalar(select(SupplierRunCharge).where(SupplierRunCharge.run_id == run_id))


async def _notices(factory, account_id):
    async with factory() as db:
        return list((await db.scalars(select(SupplierLimitNotice).where(
            SupplierLimitNotice.account_id == account_id).order_by(SupplierLimitNotice.id))).all())


async def _start(factory, actor_id, task_id, started_at):
    """A run as begin creates it, followed by the supplier hook begin calls, in one transaction."""
    async with factory() as db:
        async with command_transaction(db):
            run = AgentRun(task_id=task_id, actor_id=actor_id, status="running", started_at=started_at,
                           heartbeat_at=started_at)
            db.add(run)
            await db.flush()
            await SupplierRunService(db).on_run_started(run)
        return run.id


def _refused(response, code):
    assert response.status_code == 409, response.text
    detail = response.json()["detail"]
    assert detail["code"] == code, detail
    return detail


async def test_api_work_stops_at_the_allocation_and_the_total_and_names_the_amounts(delivery_store, clock,
                                                                                    operator_key):
    factory, scenario, _ = delivery_store
    ids, assignments, pm_id = await _work_store(factory, scenario, tasks=("first", "second", "third"))
    worker, legacy = scenario.actors
    account_id = await _api_account(factory, [worker, legacy])
    claim = {"X-Agent-API-Key": scenario.actor_keys[1], "Idempotency-Key": "legacy-claim"}
    async with _client() as client:
        # An API agent without an allocation gets no work: not in its queue, not at begin, not as a lease.
        waiting = (await client.get("/api/agent/me/work", headers={"X-Agent-API-Key": scenario.actor_keys[0]})).json()
        assert waiting["state"] == "wait"
        assert "agent_cost_allocation_missing" in waiting["next"]["blocker_codes"]
        missing = _refused(await _begin_work(client, scenario, waiting["next"]["assignment"]["id"], "begin-0", 600),
                           "agent_cost_allocation_missing")
        assert (missing["actor_id"], missing["total"], missing["currency"]) == (worker, "100.000000", "USD")
        _refused(await client.post(f"/api/agent/tasks/{scenario.tasks['planned']}/claim", headers=claim,
                                   json={"lease_seconds": 600}), "agent_cost_allocation_missing")

        # A person with admin authority sets the shares; raising one needs a reason; they never exceed the total.
        url = f"/api/supplier-accounts/{account_id}/allocations"
        no_reason = await client.put(f"{url}/{worker}", headers=OPERATOR, json={"amount": "50"})
        assert no_reason.status_code == 422 and no_reason.json()["detail"]["code"] == "supplier_reason_required"
        assert (await client.put(f"{url}/{worker}", headers=OPERATOR,
                                 json={"amount": "50", "reason": "Build agent share"})).status_code == 200
        over = _refused(await client.put(f"{url}/{legacy}", headers=OPERATOR,
                                         json={"amount": "60", "reason": "Too much"}), "cost_allocation_exceeds_total")
        assert (over["total"], over["allocated"], over["requested"]) == ("100.000000", "50.000000", "60.000000")
        assert (await client.put(f"{url}/{legacy}", headers=OPERATOR,
                                 json={"amount": "40", "reason": "Legacy agent share"})).status_code == 200

        # Run start reserves min(expected 30, allocation left 50, total left 100).
        first = await _begin_next(client, scenario, "begin-first")
        assert first["task"]["id"] == ids["first"]
        async with factory() as db:
            assert as_utc((await db.get(AgentRun, first["run"]["id"])).started_at) == NOW
        month = await _month(factory, account_id)
        assert (month.used, month.reserved) == (0, Decimal("30.000000"))
        await _submit(client, scenario, first, "submit-first")
        clock(minutes=10)
        await _report_run(factory, worker, first["run"]["id"], reported_cost=Decimal("45"), currency="USD")
        month = await _month(factory, account_id)
        assert (month.used, month.reserved) == (Decimal("45.000000"), 0)
        async with factory() as db:
            assert await allocation_remaining(db, account_id, worker) == Decimal("5.000000")

        # Only 5 of the allocation is left: the next run reserves just that.
        second = await _begin_next(client, scenario, "begin-second")
        charge = await _charge(factory, second["run"]["id"])
        assert charge.expected_amount == Decimal("5.000000")
        assert charge.details["reservation"]["expected_charge"] == "30.000000"
        await _submit(client, scenario, second, "submit-second")
        clock(minutes=10)
        # An estimate from token prices is marked as one, then replaced by the reported cost.
        basis = UsagePricingBasis(currency="USD", unit="input_tokens", price_amount=Decimal("18"),
                                  price_quantity=Decimal("1000"), version="v1", source="declared", quoted_at=NOW)
        estimated = await _report_run(factory, worker, second["run"]["id"], pricing_basis=basis)
        charge = await _charge(factory, second["run"]["id"])
        assert (charge.basis, charge.estimate, charge.booked_total) == ("pricing_basis", True, Decimal("18.000000"))
        await _report_run(factory, worker, second["run"]["id"], report_id="attempt-2",
                          expected_previous_digest=estimated.digest, reported_cost=Decimal("20"), currency="USD")
        charge = await _charge(factory, second["run"]["id"])
        assert (charge.basis, charge.estimate, charge.booked_total) == ("reported_cost", False, Decimal("20.000000"))
        async with factory() as db:
            usage = (await db.scalars(select(SupplierQuotaLedgerEntry).where(
                SupplierQuotaLedgerEntry.run_id == second["run"]["id"],
                SupplierQuotaLedgerEntry.kind.in_(("run_usage", "report_correction"))).order_by(
                SupplierQuotaLedgerEntry.id))).all()
        assert [(entry.kind, entry.amount, entry.estimate) for entry in usage] == [
            ("run_usage", Decimal("18.000000"), True), ("report_correction", Decimal("2.000000"), False)]

        # The run's actual cost overran its reservation: booked in full, the agent's limit is reached.
        notices = await _notices(factory, account_id)
        assert [(notice.limit_kind, notice.limit_ref, notice.actor_id) for notice in notices] == [
            ("allocation", f"allocation:{worker}", worker)]
        assert notices[0].details["recipients"]["pm_actor_ids"] == [pm_id]
        # Noticed once, when the estimate first passed the allocation; the correction sends nothing more.
        assert (notices[0].details["agent_spent"], notices[0].details["allocation"]) == ("63.000000", "50.000000")
        waiting = (await client.get("/api/agent/me/work", headers={"X-Agent-API-Key": scenario.actor_keys[0]})).json()
        assert waiting["state"] == "wait" and "agent_cost_allocation_reached" in waiting["next"]["blocker_codes"]
        reached = _refused(await _begin_work(client, scenario, assignments["third"], "begin-third", 600),
                           "agent_cost_allocation_reached")
        assert {key: reached[key] for key in ("limit", "allocation", "agent_spent", "agent_reserved",
                                              "agent_remaining", "requested", "currency")} == {
            "limit": "allocation", "allocation": "50.000000", "agent_spent": "65.000000",
            "agent_reserved": "0.000000", "agent_remaining": "-15.000000", "requested": "30.000000",
            "currency": "USD"}

        # The account shows the limit reached to operators and PM agents; planning readers would see percentages.
        view = (await client.get(f"/api/supplier-accounts/{account_id}", headers=OPERATOR)).json()
        shares = {item["actor_id"]: item for item in view["cost_limits"]["allocations"]}
        assert shares[worker]["limit_reached"] is True and shares[legacy]["limit_reached"] is False
        assert view["cost_limits"]["spent"] == "65.000000" and view["cost_limits"]["allocated"] == "90.000000"
        assert view["limit_notices"][0]["details"]["recipients"]["pm_actor_ids"] == [pm_id]
        as_pm = (await client.get(f"/api/supplier-accounts/{account_id}", headers=PM)).json()
        assert as_pm["limit_notices"][0]["limit_ref"] == f"allocation:{worker}"
        assert "recipients" not in as_pm["limit_notices"][0]["details"]

        # A correction spends the rest of the total: the other agent is refused too, naming the total.
        async with factory() as db:
            await SupplierQuotaService(db).record_correction(account_id, SupplierCorrectionCreate(
                window_key="month", amount=Decimal("35"), reason="Provider console shows more"))
        total = _refused(await client.post(f"/api/agent/tasks/{scenario.tasks['planned']}/claim", headers=claim,
                                           json={"lease_seconds": 600}), "supplier_cost_limit_reached")
        assert (total["limit"], total["total"], total["spent"], total["remaining"]) == (
            "total", "100.000000", "100.000000", "0.000000")
        # A run start (the hook every start path calls) is refused the same way and rolls back.
        with pytest.raises(AgentRoutingConflictError) as start:
            await _start(factory, legacy, scenario.tasks["planned"], clock(minutes=1))
        assert (start.value.code, start.value.context["limit"]) == ("supplier_cost_limit_reached", "total")
        assert [notice.limit_ref for notice in await _notices(factory, account_id)] == [
            f"allocation:{worker}", "total"]
    async with factory() as db:
        # Refused starts left no run and no charge behind.
        assert await db.scalar(select(func.count()).select_from(AgentRun).where(AgentRun.actor_id == legacy)) == 0
        assert await db.scalar(select(func.count()).select_from(SupplierRunCharge)) == 2


async def test_only_a_person_with_admin_authority_sets_totals_and_allocations_and_each_change_is_audited(
        delivery_store, clock, operator_key):
    factory, scenario, _ = delivery_store
    _, _, pm_id = await _work_store(factory, scenario)
    worker, other = scenario.actors
    account_id = await _api_account(factory, [worker, other])
    url = f"/api/supplier-accounts/{account_id}"
    async with _client() as client:
        # An agent key cannot: a PM key has no admin scope at all.
        assert (await client.put(f"{url}/allocations/{worker}", headers=PM,
                                 json={"amount": "10", "reason": "Agent tries"})).status_code == 403
        assert (await client.patch(f"{url}/windows/month", headers=PM,
                                   json={"limit": "1000", "reason": "Agent tries"})).status_code == 403
        assert (await client.put(f"{url}/allocations/{worker}", headers=OPERATOR,
                                 json={"amount": "60", "reason": "Build share"})).status_code == 200
        assert (await client.put(f"{url}/allocations/{other}", headers=OPERATOR,
                                 json={"amount": "40", "reason": "Review share"})).status_code == 200
        # Raising the total needs a reason; lowering it below the shares is refused.
        raised = await client.patch(f"{url}/windows/month", headers=OPERATOR, json={"limit": "150"})
        assert raised.status_code == 422 and raised.json()["detail"]["code"] == "supplier_reason_required"
        lowered = _refused(await client.patch(f"{url}/windows/month", headers=OPERATOR, json={"limit": "90"}),
                           "cost_allocation_exceeds_total")
        assert (lowered["total"], lowered["allocated"]) == ("90.000000", "100.000000")
        assert (await client.patch(f"{url}/windows/month", headers=OPERATOR,
                                   json={"limit": "150", "reason": "Budget approved"})).status_code == 200
        # Lowering a share needs no reason; removing it stops the agent's work.
        assert (await client.put(f"{url}/allocations/{worker}", headers=OPERATOR, json={"amount": "55"})).status_code == 200
        assert (await client.delete(f"{url}/allocations/{other}", headers=OPERATOR,
                                    params={"reason": "Reviewer moved"})).status_code == 200
        listed = (await client.get(f"{url}/allocations", headers=PM)).json()
        assert [(item["actor_id"], item["amount"]) for item in listed["allocations"]] == [(worker, "55.000000")]
        assert (listed["total"], listed["unallocated"]) == ("150.000000", "95.000000")
    # A trusted local agent with admin scope is an operator, but still not a person.
    async with factory() as db:
        db.info["authority"] = Authority(principal_id=None, kind="agent", local=True, actor_id=pm_id,
                                         scopes=frozenset({"admin"}))
        with pytest.raises(AuthorityError) as refused:
            await SupplierLimitService(db).set_allocation(account_id, worker, SupplierAllocationSet(
                amount=Decimal("60"), reason="Agent raises itself"))
        assert refused.value.code == "person_admin_required"
        with pytest.raises(AuthorityError):
            await SupplierQuotaService(db).update_window(account_id, "month", SupplierWindowUpdate(
                limit=Decimal("500"), reason="Agent raises the total"))
    async with factory() as db:
        entries = (await db.scalars(select(SupplierQuotaLedgerEntry).where(
            SupplierQuotaLedgerEntry.account_id == account_id, SupplierQuotaLedgerEntry.kind == "configuration")
            .order_by(SupplierQuotaLedgerEntry.id))).all()
        operator_id = (await db.get(WorkspaceAuthorityState, 1)).operator_principal_id
        changes = [(entry.details.get("action"), entry.details.get("previous"), entry.details.get("amount"),
                    entry.reason, entry.principal_id) for entry in entries
                   if entry.details.get("action", "").startswith("allocation")]
        assert changes == [
            ("allocation_set", None, "60.000000", "Build share", operator_id),
            ("allocation_set", None, "40.000000", "Review share", operator_id),
            ("allocation_set", "60.000000", "55.000000", None, operator_id),
            ("allocation_removed", "40.000000", None, "Reviewer moved", operator_id)]
        total = [entry for entry in entries if entry.details.get("action") == "window_changed"]
        assert [(entry.details["changes"]["limit"], entry.reason, entry.principal_id) for entry in total] == [
            (["100.000000", "150.000000"], "Budget approved", operator_id)]
        assert await db.scalar(select(func.count()).select_from(SupplierCostAllocation)) == 1


async def test_parallel_run_starts_of_several_agents_cannot_reserve_beyond_the_total(delivery_store, clock):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        extra = [AgentActor(name=f"api-agent-{index}", display_name=f"API agent {index}", role="worker",
                            api_key_hash=hash_api_key(f"api-agent-{index}"), scopes='["runs:write","tasks:read"]')
                 for index in range(2)]
        db.add_all(extra)
        for actor_id in scenario.actors:
            (await db.get(AgentActor, actor_id)).scopes = '["runs:write","tasks:read","tasks:write"]'
        await db.commit()
        actors = [*scenario.actors, *(actor.id for actor in extra)]
    account_id = await _api_account(factory, actors, charge="25")
    for actor_id in actors:
        await _allocate(factory, account_id, actor_id, "25")
    # Spending the account's provider console shows takes 40 of the 100 total: 60 are left for four agents.
    async with factory() as db:
        await SupplierQuotaService(db).record_correction(account_id, SupplierCorrectionCreate(
            window_key="month", amount=Decimal("40"), reason="Spent outside WorkChord"))
    tasks = [scenario.tasks[key] for key in ("planned", "active", "resolved", "parent")]
    results = await asyncio.gather(*(_start(factory, actor_id, task_id, NOW)
                                     for actor_id, task_id in zip(actors, tasks, strict=True)),
                                   return_exceptions=True)
    started = [result for result in results if isinstance(result, int)]
    refused = [result for result in results if not isinstance(result, int)]
    # Every start serialized on the account: three fit (25, 25 and the last 10), the fourth names the total.
    assert len(started) == 3 and len(refused) == 1, results
    assert isinstance(refused[0], AgentRoutingConflictError) and refused[0].code == "supplier_cost_limit_reached"
    assert refused[0].context["remaining"] == "0.000000"
    reservations = sorted([(await _charge(factory, run_id)).expected_amount for run_id in started])
    assert reservations == [Decimal("10.000000"), Decimal("25.000000"), Decimal("25.000000")]
    month = await _month(factory, account_id)
    assert (month.used, month.reserved) == (Decimal("40.000000"), Decimal("60.000000"))
    assert month.used + month.reserved == Decimal("100.000000")
    async with factory() as db:
        kinds = (await db.scalars(select(SupplierQuotaLedgerEntry.kind).where(
            SupplierQuotaLedgerEntry.account_id == account_id,
            SupplierQuotaLedgerEntry.kind.in_(("reservation", "reservation_release"))))).all()
        assert kinds == ["reservation"] * 3
        # The refused start rolled back: no run, no charge.
        assert await db.scalar(select(func.count()).select_from(AgentRun)) == 3

    # A reservation is released when the report books the actual cost; an overrun beyond it is the only overshoot.
    for index, run_id in enumerate(started):
        async with factory() as db:
            run = await db.get(AgentRun, run_id)
            run.status, run.ended_at = "succeeded", NOW + timedelta(minutes=20)
            await db.commit()
        actor_id = (await _charge(factory, run_id)).actor_id
        clock.set(NOW + timedelta(minutes=21 + index))
        await _report(factory, actor_id, run_id, NOW, NOW + timedelta(minutes=20), reported_cost=Decimal("21"),
                      currency="USD")
    month = await _month(factory, account_id)
    assert (month.used, month.reserved) == (Decimal("103.000000"), 0)
    assert [notice.limit_ref for notice in await _notices(factory, account_id)] == ["total"]


async def test_a_used_up_weekly_window_holds_dispatch_until_its_measured_reset(delivery_store, clock):
    factory, scenario, _ = delivery_store
    _, pm_id, _, _ = await _quota_store(factory, scenario)
    async with factory() as db:
        for actor_id in scenario.actors:
            (await db.get(AgentActor, actor_id)).scopes = '["runs:write","tasks:read","tasks:write"]'
        await db.commit()
    worker, other = scenario.actors
    observed = WEEK_NOW
    clock.set(observed)
    account_id = await _subscription_account(factory, scenario.actors)

    async def measure(actor_id, used, at, windows=None):
        body = _measurement(used, observed=at)
        if windows:
            body["windows"] += windows
        async with factory() as db:
            actor = await db.get(AgentActor, actor_id)
            return await SupplierQuotaService(db).record_measurement(actor, SupplierQuotaMeasurement(**body))

    async def refusal(actor_id):
        async with factory() as db:
            return await SupplierLimitService(db).refusal_for(await db.get(AgentActor, actor_id))

    await measure(worker, 60, observed)
    await measure(other, 60, observed)
    assert await refusal(worker) is None
    # A sub-limit for another model, used up, holds nobody bound to this model.
    other_model = [{"key": "weekly-sonnet", "used_percent": "100", "resets_at": RESETS.isoformat(),
                    "applies_to": ["anthropic.claude-sonnet-5-5.high"]}]
    clock(minutes=5)
    await measure(worker, 70, WEEK_NOW + timedelta(minutes=5), other_model)
    assert await refusal(worker) is None

    # The weekly window at 100%: no new work for any agent of the account until the measured reset.
    clock(minutes=5)
    view = await measure(worker, 100, WEEK_NOW + timedelta(minutes=10))
    held = await refusal(other)
    assert held.code == "supplier_quota_exhausted"
    assert (held.context["window_key"], held.context["resets_at"]) == ("weekly", RESETS.isoformat())
    with pytest.raises(AgentRoutingConflictError) as start:
        await _start(factory, other, scenario.tasks["planned"], WEEK_NOW + timedelta(minutes=10))
    assert start.value.code == "supplier_quota_exhausted"
    async with factory() as db:
        account = (await SupplierQuotaService(db).get_account(account_id))
    assert [(hold["window_key"], hold["resets_at"]) for hold in account["dispatch_holds"]] == [
        ("weekly-sonnet", RESETS), ("weekly", RESETS)]
    assert {hold["window_key"] for hold in view["account"]["dispatch_holds"]} == {"weekly", "weekly-sonnet"}

    # Measured again at 100%: still one notice for this instance, sent to the PM.
    clock(minutes=5)
    await measure(other, 100, WEEK_NOW + timedelta(minutes=15))
    notices = await _notices(factory, account_id)
    assert [(notice.limit_ref, notice.details["recipients"]["pm_actor_ids"]) for notice in notices] == [
        ("weekly:weekly-sonnet", [pm_id]), ("weekly:weekly", [pm_id])]

    # A later measurement below the limit in the same week lifts the hold; at 100% again it returns, no new notice.
    clock(minutes=5)
    await measure(worker, 95, WEEK_NOW + timedelta(minutes=20))
    assert await refusal(worker) is None
    clock(minutes=5)
    await measure(worker, 100, WEEK_NOW + timedelta(minutes=25))
    assert (await refusal(worker)).code == "supplier_quota_exhausted"
    assert len(await _notices(factory, account_id)) == 2
    async with factory() as db:
        assert await db.scalar(select(func.count()).select_from(SupplierDispatchHold)) == 2

    # The hold ends by itself at the measured reset.
    clock.set(RESETS + timedelta(minutes=1))
    assert await refusal(worker) is None and await refusal(other) is None
    run_id = await _start(factory, other, scenario.tasks["planned"], RESETS + timedelta(minutes=1))
    assert (await _charge(factory, run_id)).expected_amount == Decimal("2.000000")


async def test_the_queue_reads_supplier_limits_once_however_many_rows_it_has(delivery_store, clock):
    factory, scenario, _ = delivery_store
    day = NOW.date()
    ids = await _seed(factory, scenario, {key: (day, day, (), 1, key == "a") for key in ("a", "b", "c", "d", "e")})
    worker = scenario.actors[0]
    account_id = await _api_account(factory, [worker])
    await _allocate(factory, account_id, worker, "10")
    engine = factory.kw["bind"].sync_engine
    statements: list[str] = []

    def count(_conn, _cursor, statement, *_args):
        if "FROM supplier_" in statement or "JOIN supplier_" in statement:
            statements.append(statement)

    async def supplier_reads():
        statements.clear()
        sa.event.listen(engine, "before_cursor_execute", count)
        try:
            async with _client() as client:
                work = await client.get("/api/agent/me/work", headers={"X-Agent-API-Key": scenario.actor_keys[0]})
        finally:
            sa.event.remove(engine, "before_cursor_execute", count)
        assert work.status_code == 200, work.text
        return len(statements), work.json()

    few, decision = await supplier_reads()
    assert decision["state"] == "start_assigned" and len(decision["queue"]) == 1
    async with factory() as db:
        for key in ("b", "c", "d", "e"):
            task = await db.get(Task, ids[key])
            db.add(AgentTaskAssignment(task_id=task.id, actor_id=worker, purpose="execution", state="queued",
                                       task_version=task.version))
        await db.commit()
    many, decision = await supplier_reads()
    assert len(decision["queue"]) == 5
    assert many == few > 0

    # The batched read gives the same answers as the single check.
    await _allocate(factory, account_id, worker, "0.5")
    few, decision = await supplier_reads()
    assert decision["state"] == "wait"
    assert all("agent_cost_allocation_reached" in item["blocker_codes"] for item in decision["blocked_assigned"])
    async with factory() as db:
        single = await SupplierLimitService(db).refusal_for(await db.get(AgentActor, worker))
        batch = await SupplierLimitService(db).blockers([worker, scenario.actors[1]])
    assert batch == {worker: single.code, scenario.actors[1]: None} and single.code == "agent_cost_allocation_reached"


async def test_an_agent_leaving_an_account_gives_its_allocation_back(delivery_store, clock):
    factory, scenario, _ = delivery_store
    worker, other = scenario.actors
    account_id = await _api_account(factory, [worker, other])
    await _allocate(factory, account_id, worker, "60")
    await _allocate(factory, account_id, other, "40")
    with pytest.raises(supplier_quota_service.SupplierQuotaError) as full:
        await _allocate(factory, account_id, other, "50")
    assert full.value.code == "cost_allocation_exceeds_total"

    # Unlinking removes the share: the total is free for the others, and the ledger says why.
    async with factory() as db:
        await SupplierQuotaService(db).unlink_actor(account_id, worker, SupplierActorLink(reason="Agent retired"))
    await _allocate(factory, account_id, other, "100")
    # Moving an agent to another account removes its share of the first account too.
    second_id = None
    async with factory() as db:
        second_id = (await SupplierQuotaService(db).create_account(SupplierAccountCreate(
            key="openai-api-2", name="OpenAI second", provider="openai", kind="api", currency="USD",
            month_limit=Decimal("50"))))["id"]
    async with factory() as db:
        await SupplierQuotaService(db).link_actor(second_id, other, SupplierActorLink(reason="Moved team"))
    async with factory() as db:
        assert await db.scalar(select(func.count()).select_from(SupplierCostAllocation).where(
            SupplierCostAllocation.account_id == account_id)) == 0
        removed = (await db.scalars(select(SupplierQuotaLedgerEntry).where(
            SupplierQuotaLedgerEntry.account_id == account_id, SupplierQuotaLedgerEntry.kind == "configuration")
            .order_by(SupplierQuotaLedgerEntry.id))).all()
    assert [(entry.details["actor_id"], entry.details["previous"], entry.details["cause"], entry.reason)
            for entry in removed if entry.details.get("action") == "allocation_removed"] == [
        (worker, "60.000000", "actor_unlinked", "Agent retired"), (other, "100.000000", "actor_moved", "Moved team")]
    async with factory() as db:
        moved = await SupplierLimitService(db).refusal_for(await db.get(AgentActor, other))
    assert moved.code == "agent_cost_allocation_missing" and moved.context["account_id"] == second_id


def test_the_dispatcher_holds_lanes_on_supplier_refusals_and_records_them_as_noncommit():
    for code in SUPPLIER_LIMIT_HOLDS:
        assert _begin_refused(409, {"code": code, "message": "Refused."})
    assert set(SUPPLIER_LIMIT_HOLDS) == {
        supplier_limit_service.SUPPLIER_QUOTA_EXHAUSTED, supplier_limit_service.SUPPLIER_COST_LIMIT_REACHED,
        supplier_limit_service.AGENT_COST_ALLOCATION_REACHED, supplier_limit_service.AGENT_COST_ALLOCATION_MISSING}


MIGRATION = importlib.import_module("app.migrations.versions.20261206_0055_supplier_cost_limits")


@pytest.mark.parametrize(
    "dialect",
    [
        pytest.param("sqlite", marks=pytest.mark.sqlite),
        pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network]),
    ],
)
def test_cost_limit_migration_applies_and_downgrades(dialect, request, tmp_path, configure_database):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_supplier_limits.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    tables = {"supplier_cost_allocations", "supplier_dispatch_holds", "supplier_limit_notices"}
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, MIGRATION.revision)
            assert tables <= set(inspect(db).get_table_names())
            assert "min_reservation" in {column["name"] for column in inspect(db).get_columns("supplier_accounts")}
            command.downgrade(config, MIGRATION.down_revision)
            assert not tables & set(inspect(db).get_table_names())
            assert "min_reservation" not in {column["name"] for column in inspect(db).get_columns("supplier_accounts")}
            command.upgrade(config, MIGRATION.revision)
            accounts = sa.table("supplier_accounts", sa.column("id"), sa.column("key"), sa.column("name"),
                                sa.column("provider"), sa.column("kind"), sa.column("quota_unit"),
                                sa.column("currency"), sa.column("created_by"), sa.column("revision"),
                                sa.column("created_at"), sa.column("updated_at"))
            actors = sa.table("agent_actors", sa.column("id"), sa.column("name"), sa.column("display_name"),
                              sa.column("api_key_hash"), sa.column("scopes"), sa.column("enabled"),
                              sa.column("created_at"))
            db.execute(accounts.insert().values(key="openai-api", name="OpenAI", provider="openai", kind="api",
                                                quota_unit="cost", currency="USD", created_by="person", revision=1,
                                                created_at=NOW, updated_at=NOW))
            db.execute(actors.insert().values(name="api-agent", display_name="API agent", api_key_hash="0" * 64,
                                              scopes="[]", enabled=True, created_at=NOW))
            db.execute(SupplierCostAllocation.__table__.insert().values(
                account_id=db.scalar(select(accounts.c.id)), actor_id=db.scalar(select(actors.c.id)),
                amount=Decimal("10"), currency="USD", revision=1, created_at=NOW, updated_at=NOW))
            db.commit()
            with pytest.raises(RuntimeError, match="discard supplier cost allocations"):
                command.downgrade(config, MIGRATION.down_revision)
            db.rollback()
    finally:
        engine.dispose()
