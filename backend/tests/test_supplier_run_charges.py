"""Each agent run changes its supplier account's quota once: estimates, measurements, usage reports and flags."""

import asyncio
import importlib
from datetime import date, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace

import httpx
import pytest
import sqlalchemy as sa
from alembic import command
from sqlalchemy import create_engine, func, inspect, select

from app.commands import command_transaction
from app.main import app
from app.models.agent import AgentActor, AgentRun
from app.models.model_card import ModelCard, ModelCardCatalogLink
from app.models.supplier_quota import (
    SupplierQuotaLedgerEntry,
    SupplierQuotaWindowState,
    SupplierRunCharge,
    SupplierWeightSample,
)
from app.schemas.agent import AgentRunCreate
from app.schemas.execution_usage import ExecutionUsageWrite, UsagePricingBasis
from app.schemas.supplier_quota import (
    SupplierAccountCreate,
    SupplierActorLink,
    SupplierAllocationSet,
    SupplierObservationCreate,
    SupplierQuotaMeasurement,
    SupplierRunAttribution,
)
from app.services import (
    agent_service,
    execution_usage_service,
    supplier_capacity_service,
    supplier_limit_service,
    supplier_quota_service,
    supplier_run_service,
)
from app.services.agent_service import AgentService
from app.services.execution_usage_service import ExecutionUsageService
from app.services.supplier_quota_service import SupplierQuotaService
from app.services.supplier_limit_service import SupplierLimitService
from app.services.supplier_run_service import SupplierRunService, card_estimate, linked_model_card
from app.services.upgrade_service import alembic_config
from app.utils.time import as_utc
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_supplier_quota import OPERATOR, PM, _client, _measurement, _store, _subscription_account, operator_key  # noqa: F401

NOW = datetime.fromisoformat("2026-12-07T09:00:00+00:00")
SCOPES = '["runs:write","tasks:read","tasks:write"]'


@pytest.fixture
def clock(monkeypatch, frozen_clock):
    frozen_clock.current = NOW
    for module in (agent_service, supplier_quota_service, supplier_run_service, execution_usage_service,
                   supplier_capacity_service, supplier_limit_service):
        monkeypatch.setattr(module, "utc_now", frozen_clock.now)

    def move(**delta):
        return frozen_clock.advance(timedelta(**delta))

    move.now = frozen_clock.now
    move.set = lambda value: setattr(frozen_clock, "current", value)
    return move


async def _grant(factory, scenario):
    async with factory() as db:
        for actor_id in scenario.actors:
            (await db.get(AgentActor, actor_id)).scopes = SCOPES
        await db.commit()


async def _start(factory, actor_id, task_id, started_at):
    """A run as begin creates it, followed by the supplier hook begin calls."""
    async with factory() as db:
        async with command_transaction(db):
            run = AgentRun(task_id=task_id, actor_id=actor_id, status="running", started_at=started_at,
                           heartbeat_at=started_at)
            db.add(run)
            await db.flush()
            await SupplierRunService(db).on_run_started(run)
        return run.id


async def _end(factory, run_id, ended_at, status="succeeded"):
    async with factory() as db:
        run = await db.get(AgentRun, run_id)
        run.status, run.ended_at = status, ended_at
        await db.commit()


async def _measure(factory, actor_id, used, observed):
    async with factory() as db:
        actor = await db.get(AgentActor, actor_id)
        return await SupplierQuotaService(db).record_measurement(actor, SupplierQuotaMeasurement(
            **_measurement(used, observed=observed)))


async def _matched_session(factory, run_id):
    """Supply the identity and primary worker session normally captured by a model-bound begin."""
    async with factory() as db:
        run = await db.get(AgentRun, run_id)
        run.model_trust_state = "matched"
        run.model_match_basis = "configured_alias"
        run.configured_model_alias = "claude-opus-5-5"
        run.harness_kind = "claude-code"
        run.harness_session_id = f"session-{run_id}"
        await db.commit()


async def _activity(factory, run_id, **changes):
    charge = await _charge(factory, run_id)
    values = dict(before_entry_id=charge.measured_before_entry_id, after_entry_id=charge.measured_after_entry_id,
                  actor_id=charge.actor_id, observed_model="claude-opus-5-5", coverage="complete",
                  worker_sessions=1, planner_sessions=0, reviewer_sessions=0, other_sessions=0,
                  active_seconds=int((as_utc(charge.run_ended_at) - as_utc(charge.run_started_at)).total_seconds()),
                  waiting_seconds=0)
    return SupplierRunAttribution(**{**values, **changes})


async def _attribute(factory, run_id, **changes):
    charge = await _charge(factory, run_id)
    activity = await _activity(factory, run_id, **changes)
    async with factory() as db:
        return await SupplierRunService(db).record_attribution(charge.account_id, run_id, activity)


async def _weekly(factory, account_id):
    async with factory() as db:
        return (await SupplierQuotaService(db).get_account(account_id))["windows"][0]["state"]


async def _entries(factory, account_id, kinds=None):
    async with factory() as db:
        query = select(SupplierQuotaLedgerEntry).where(SupplierQuotaLedgerEntry.account_id == account_id)
        if kinds:
            query = query.where(SupplierQuotaLedgerEntry.kind.in_(kinds))
        return list((await db.scalars(query.order_by(SupplierQuotaLedgerEntry.id))).all())


async def _charge(factory, run_id):
    async with factory() as db:
        return await db.scalar(select(SupplierRunCharge).where(SupplierRunCharge.run_id == run_id))


def _report(start, end, report_id="attempt-1", **overrides):
    body = {"report_id": report_id, "source": "runtime", "provenance": "provider_reported",
            "reporting_mode": "attempt_total", "interval_start": start, "interval_end": end, "coverage": "complete",
            "quantities": {"input_tokens": Decimal("1000")}}
    body.update(overrides)
    return ExecutionUsageWrite(**body)


async def _report_usage(factory, actor_id, run_id, report):
    async with factory() as db:
        actor = await db.get(AgentActor, actor_id)
        return await ExecutionUsageService(db).write(actor, run_id, report)


async def _api_account(factory, actor_ids, *, charge="10", name="OpenAI team", harness=None):
    async with factory() as db:
        created = await SupplierQuotaService(db).create_account(SupplierAccountCreate(
            name=name, provider="openai", harness=harness, kind="api", currency="USD", month_limit=Decimal("500"),
            default_run_charge=Decimal(charge)))
    for actor_id in actor_ids:
        async with factory() as db:
            await SupplierQuotaService(db).link_actor(created["id"], actor_id, SupplierActorLink())
        async with factory() as db:
            # An API agent gets work only with a share of the total.
            await SupplierLimitService(db).set_allocation(created["id"], actor_id, SupplierAllocationSet(
                amount=Decimal("200"), reason="Share of the team total"))
    return created["id"]


async def _month(factory, account_id):
    async with factory() as db:
        return await db.scalar(select(SupplierQuotaWindowState).join(
            supplier_quota_service.SupplierQuotaWindow,
            supplier_quota_service.SupplierQuotaWindow.id == SupplierQuotaWindowState.window_id).where(
            supplier_quota_service.SupplierQuotaWindow.account_id == account_id))


async def _observed_attempt(factory, scenario, clock, *, status="succeeded", matched=True, after=23):
    await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    account = await _subscription_account(factory, [worker])
    await _measure(factory, worker, 22, NOW)
    run_id = await _start(factory, worker, scenario.tasks["planned"], NOW)
    if matched:
        await _matched_session(factory, run_id)
    clock(hours=1)
    await _end(factory, run_id, clock.now(), status)
    await _measure(factory, worker, after, clock.now())
    return account, run_id


@pytest.mark.parametrize(("status", "matched", "evidence", "reason"), [
    ("succeeded", True, {"worker_sessions": 6, "planner_sessions": 3, "reviewer_sessions": 4}, "mixed_sessions"),
    ("succeeded", True, {"reviewer_sessions": 1}, "mixed_sessions"),
    ("succeeded", True, {"other_sessions": 1}, "mixed_sessions"),
    ("canceled", True, {"active_seconds": 900, "waiting_seconds": 2700}, "incomplete_run"),
    ("succeeded", False, {}, "missing_session_coverage"),
    ("succeeded", True, {"coverage": "partial"}, "missing_session_coverage"),
    ("succeeded", True, {"worker_sessions": 2}, "session_count_mismatch"),
    ("succeeded", True, {"observed_model": "different"}, "model_unverified"),
    ("succeeded", True, {"active_seconds": 600}, "unaccounted_time"),
    ("succeeded", True, {"active_seconds": 180, "waiting_seconds": 3420}, "insufficient_active_time"),
])
async def test_an_unattributable_reading_still_settles_the_account(delivery_store, clock, status, matched,
                                                                   evidence, reason):
    factory, scenario, _ = delivery_store
    account, run_id = await _observed_attempt(factory, scenario, clock, status=status, matched=matched)
    report = await _attribute(factory, run_id, **evidence)
    assert not report["eligible"] and report["reason"] == reason
    assert await _attribute(factory, run_id, **evidence) == report
    charge = await _charge(factory, run_id)
    assert charge.estimate and not charge.estimate_open and charge.state == "settled"
    assert charge.details["session_evidence"]["worker_sessions"] == evidence.get("worker_sessions", 1)
    assert charge.details["weight_sample_skipped"] == reason
    async with factory() as db:
        assert not await db.scalar(select(SupplierWeightSample.id))
    assert sum(entry.amount for entry in await _entries(factory, account)) == 23
    state = await _weekly(factory, account)
    assert Decimal(state["used"]) == 23 and Decimal(state["estimated"]) == 0


async def test_attribution_requires_admin_and_a_matching_pair_and_is_idempotent(delivery_store, clock, operator_key):
    factory, scenario, _ = delivery_store
    account, run_id = await _observed_attempt(factory, scenario, clock, after=26)
    activity = await _activity(factory, run_id, active_seconds=1800, waiting_seconds=1800)
    body = activity.model_dump(mode="json")
    endpoint = f"/api/supplier-accounts/{account}/runs/{run_id}/attribution"
    async with _client() as client:
        for headers in [PM, {"X-Agent-API-Key": scenario.actor_keys[0]}]:
            assert (await client.put(endpoint, json=body, headers=headers)).status_code == 403
        assert (await client.put(endpoint, json={**body, "resolution_percent": 0}, headers=OPERATOR)).status_code == 422
        wrong = {**body, "before_entry_id": body["after_entry_id"]}
        assert (await client.put(endpoint, json=wrong, headers=OPERATOR)).status_code == 409
        first = await client.put(endpoint, json=body, headers=OPERATOR)
        assert first.status_code == 200, first.text
        assert first.json()["eligible"] and Decimal(first.json()["active_hours"]) == Decimal("0.5")
        assert (await client.put(endpoint, json=body, headers=OPERATOR)).json() == first.json()
        changed = {**body, "reviewer_sessions": 1}
        assert (await client.put(endpoint, json=changed, headers=OPERATOR)).status_code == 409
    assert len([e for e in await _entries(factory, account) if e.details.get("action") == "run_attribution"]) == 1
    async with factory() as db:
        sample, = (await db.scalars(select(SupplierWeightSample))).all()
        assert sample.run_hours == Decimal("0.5") and sample.sample == 8
    assert sum(entry.amount for entry in await _entries(factory, account)) == 26


async def test_a_review_session_without_a_run_conflicts_with_an_isolated_claim(delivery_store, clock):
    from app.models.agent import AgentHarnessSession, AgentTaskAssignment

    factory, scenario, _ = delivery_store
    account, run_id = await _observed_attempt(factory, scenario, clock)
    async with factory() as db:
        reviewer = scenario.actors[1]
        (await db.get(AgentActor, reviewer)).supplier_account_id = account
        review = AgentTaskAssignment(task_id=scenario.tasks["planned"], actor_id=reviewer, task_version=1,
                                     purpose="verification", state="fulfilled")
        db.add(review)
        await db.flush()
        db.add(AgentHarnessSession(task_id=review.task_id, assignment_id=review.id, actor_id=reviewer, position=1,
                                   harness_kind="claude-code", harness_session_id="other-review",
                                   created_at=NOW + timedelta(minutes=10)))
        await db.commit()
    assert (await _attribute(factory, run_id))["reason"] == "other_account_activity"
    assert Decimal((await _weekly(factory, account))["used"]) == 23


async def test_flat_display_gives_an_interval_and_no_zero_weight_sample(delivery_store, clock):
    from app.services.supplier_capacity_service import SupplierCapacityService

    factory, scenario, _ = delivery_store
    account, run_id = await _observed_attempt(factory, scenario, clock, after=22)
    assert (await _attribute(factory, run_id))["eligible"]
    async with factory() as db:
        assert not await db.scalar(select(SupplierWeightSample.id))
        model = (await SupplierCapacityService(db).read(account_id=account))["models"][0]
    assert model["status"] == "learning" and model["available_hours"] is None
    learning = model["weight"]["subscription_learning"]
    assert learning["censored_count"] == 1 and learning["lower_per_hour"] == 0 < learning["upper_per_hour"]


async def test_whole_percentage_history_does_not_determine_a_rate_or_waive_exhaustion(delivery_store, clock):
    from app.services.supplier_capacity_service import SupplierCapacityService

    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    account = await _subscription_account(factory, [worker])
    # Recorded durations in hours and the display immediately before and after each run.
    spans = [("0.108199", 15, 15), ("0.173143", 16, 16), ("0.884806", 16, 18),
             ("0.345469", 19, 19), ("0.477639", 19, 20), ("2.037421", 20, 22), ("0.888968", 22, 23)]
    for count, (duration, before, after) in enumerate(spans, 1):
        clock(minutes=1)
        await _measure(factory, worker, before, clock.now())
        run = await _start(factory, worker, scenario.tasks["planned"], clock.now())
        await _matched_session(factory, run)
        clock(hours=float(duration))
        await _end(factory, run, clock.now())
        await _measure(factory, worker, after, clock.now())
        assert (await _attribute(factory, run))["eligible"]
        if count >= 6:
            async with factory() as db:
                model, = (await SupplierCapacityService(db).read(account_id=account))["models"]
                assert model["status"] == "learning" and model["available_hours"] is None
                assert model["available_units"] == 100 - after
                assert model["weight"]["sample_count"] == count
                assert model["weight"]["suggested_weight_per_hour"] is None
                evidence = model["weight"]["subscription_learning"]
                assert evidence["confidence"] == "coarse" and evidence["censored_count"] == 3
                assert evidence["lower_per_hour"] == 0 < evidence["upper_per_hour"]
    clock(minutes=1)
    await _measure(factory, worker, 100, clock.now())
    async with factory() as db:
        model, = (await SupplierCapacityService(db).read(account_id=account))["models"]
        assert model["available_units"] == 0
        assert (await SupplierQuotaService(db).get_account(account))["dispatch_holds"]


async def test_legacy_sample_and_cached_median_are_audit_only_without_a_review(delivery_store, clock):
    from app.models.supplier_quota import SupplierModelSetting
    from app.services.supplier_capacity_service import SupplierCapacityService

    factory, scenario, _ = delivery_store
    account, run_id = await _observed_attempt(factory, scenario, clock)
    charge = await _charge(factory, run_id)
    entry = charge.catalog_entry_id
    async with factory() as db:
        db.add(SupplierWeightSample(account_id=account, catalog_entry_id=entry, run_charge_id=charge.id,
                                    run_id=run_id, window_key="weekly", used_before=22, used_after=23,
                                    run_hours=1, sample=1))
        db.add(SupplierModelSetting(account_id=account, catalog_entry_id=entry, revision=1, sample_count=7,
                                    measured_weight=Decimal("0.981633"), weight_per_hour=Decimal("0.981633"),
                                    weight_source="measured"))
        await db.commit()
    async with factory() as db:
        service = SupplierCapacityService(db)
        model, = (await service.read(account_id=account))["models"]
        assert model["status"] == "learning"
        assert model["weight"]["sample_count"] == 0 and model["weight"]["weight_per_hour"] is None
        assert await service.weight(account, entry) is None
        row, = (await SupplierRunService(db).list_runs(account))["items"]
        assert row["weight_sample"]["sample"] == 1
        assert row["details"]["weight_sample_skipped"] == "historical_attribution_missing"
    assert Decimal((await _weekly(factory, account))["used"]) == 23
    clock(minutes=1)
    current = await _start(factory, scenario.actors[0], scenario.tasks["planned"], clock.now())
    assert (await _charge(factory, current)).details["expected_reason"] == "weight_learning"


async def test_reset_between_observations_cannot_yield_a_rate(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    actor = scenario.actors[0]
    account = await _subscription_account(factory, [actor])
    await _measure(factory, actor, 22, NOW)
    run_id = await _start(factory, actor, scenario.tasks["planned"], NOW)
    await _matched_session(factory, run_id)
    clock(hours=1)
    await _end(factory, run_id, clock.now())
    async with factory() as db:
        reading = _measurement(3, observed=clock.now(), resets=NOW + timedelta(days=12))
        await SupplierQuotaService(db).record_measurement(
            await db.get(AgentActor, actor), SupplierQuotaMeasurement(**reading))
    assert (await _attribute(factory, run_id))["reason"] == "window_reset_between"
    assert Decimal((await _weekly(factory, account))["used"]) == 3


async def test_a_subscription_run_is_estimated_then_measured_and_writes_a_weight_sample(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    base = clock.now()
    resets = base + timedelta(days=3)
    clock.set(base - timedelta(minutes=1))
    account_id = await _subscription_account(factory, [worker])

    async def measure(used, observed):
        async with factory() as db:
            actor = await db.get(AgentActor, worker)
            return await SupplierQuotaService(db).record_measurement(actor, SupplierQuotaMeasurement(
                **_measurement(used, observed=observed, resets=resets)))

    await measure("40", base - timedelta(minutes=1))
    clock(minutes=1)

    # Starting a run counts the account's default estimate (2%) on the weekly window.
    async with factory() as db:
        async with command_transaction(db):
            run = await AgentService(db).start_run(await db.get(AgentActor, worker),
                                                   AgentRunCreate(task_id=scenario.tasks["planned"]))
            run_id, started_at = run.id, as_utc(run.started_at)
    state = await _weekly(factory, account_id)
    assert (Decimal(state["used"]), Decimal(state["estimated"]), state["source"]) == (40, 2, "estimated")
    charge = await _charge(factory, run_id)
    assert (charge.state, charge.estimate_open, charge.expected_amount) == ("open", True, Decimal("2.000000"))
    before_id = charge.measured_before_entry_id
    assert before_id is not None

    await _matched_session(factory, run_id)
    # The account settles before the independently checked session receives credit.
    ended_at = started_at + timedelta(hours=3)
    await _end(factory, run_id, ended_at)
    clock.set(ended_at)
    await measure("46", ended_at)
    state = await _weekly(factory, account_id)
    assert (Decimal(state["used"]), Decimal(state["estimated"]), state["source"]) == (46, 0, "measured")
    charge = await _charge(factory, run_id)
    assert (charge.state, charge.basis, charge.flag, charge.estimate_open) == ("settled", "measured", "none", False)
    assert charge.measured_before_entry_id == before_id and charge.measured_after_entry_id is not None
    assert charge.estimate and charge.details["weight_sample_skipped"] == "attribution_required"
    assert (await _attribute(factory, run_id, waiting_seconds=60))["eligible"]
    charge = await _charge(factory, run_id)
    assert charge.booked_total == Decimal("6.000000") and charge.estimate is False
    async with factory() as db:
        sample = await db.scalar(select(SupplierWeightSample))
    assert (sample.used_before, sample.used_after, sample.run_hours, sample.sample) == (
        Decimal("40.000000"), Decimal("46.000000"), Decimal("3.000000"), Decimal("2.000000"))
    assert sample.run_id == run_id and sample.window_key == "weekly"
    # The observation booked the drift against the estimate: 46 - 40 - 2.
    observation = (await _entries(factory, account_id, ["observation"]))[-1]
    assert observation.amount == Decimal("4.000000") and observation.used_after == Decimal("46.000000")

    # Resending the measurement changes nothing.
    count = len(await _entries(factory, account_id))
    await measure("46", ended_at)
    assert len(await _entries(factory, account_id)) == count
    async with factory() as db:
        page = await SupplierRunService(db).list_runs(account_id)
    item = page["items"][0]
    assert item["measured_before"]["used_percent"] == Decimal("40.000000")
    assert item["measured_after"]["used_percent"] == Decimal("46.000000")
    assert item["weight_sample"]["sample"] == Decimal("2.000000")


async def test_an_unmeasured_run_is_flagged_and_keeps_its_estimate_until_the_next_measurement(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    account_id = await _subscription_account(factory, scenario.actors)
    await _measure(factory, worker, "10", NOW)
    run_id = await _start(factory, worker, scenario.tasks["planned"], NOW + timedelta(minutes=1))
    await _end(factory, run_id, NOW + timedelta(hours=1))
    clock(hours=1, minutes=29)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        page = (await client.get(f"/api/supplier-accounts/{account_id}/runs", headers=PM)).json()
        assert page["items"][0]["state"] == "open" and page["items"][0]["flag"] == "none"
        clock(minutes=2)
        page = await client.get(f"/api/supplier-accounts/{account_id}/runs", headers=PM)
        assert page.status_code == 200, page.text
        item = page.json()["items"][0]
        assert (item["state"], item["flag"], item["basis"], item["estimate_open"]) == (
            "provisional", "unmeasured", "provisional", True)
        assert item["measured_before"]["used_percent"] == "10.000000" and item["measured_after"] is None
        account = (await client.get(f"/api/supplier-accounts/{account_id}", headers=PM)).json()
        assert account["flagged_runs"] == {"unmeasured": 1}
        assert Decimal(account["windows"][0]["state"]["estimated"]) == 2
        flagged = (await client.get(f"/api/supplier-accounts/{account_id}/runs?flag=unmeasured", headers=PM)).json()
        assert [row["run_id"] for row in flagged["items"]] == [run_id]
        # Workers do not read run charges.
        worker_read = await client.get(f"/api/supplier-accounts/{account_id}/runs",
                                       headers={"X-Agent-API-Key": scenario.actor_keys[0]})
        assert worker_read.status_code == 403

    # The next measurement, however late, replaces the estimate; the run stays flagged.
    await _measure(factory, scenario.actors[1], "15", NOW + timedelta(hours=1, minutes=31))
    charge = await _charge(factory, run_id)
    assert (charge.state, charge.flag, charge.estimate_open, charge.measured_after_entry_id) == (
        "settled", "unmeasured", False, None)
    state = await _weekly(factory, account_id)
    assert (Decimal(state["used"]), Decimal(state["estimated"])) == (15, 0)


async def test_a_measurement_during_a_run_keeps_the_run_estimated(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    # The assigned agent can start a run before its account has a measurement.
    clock.set(NOW - timedelta(minutes=2))
    account_id = await _subscription_account(factory, scenario.actors)
    run_id = await _start(factory, worker, scenario.tasks["planned"], NOW - timedelta(minutes=2))
    clock(minutes=2)
    await _measure(factory, worker, "30", NOW)
    charge = await _charge(factory, run_id)
    assert charge is not None and charge.measured_before_entry_id is not None and charge.estimate_open
    state = await _weekly(factory, account_id)
    assert (Decimal(state["used"]), Decimal(state["estimated"])) == (30, 2)
    # Another agent measures mid-run: its measurement is taken, the running run is estimated again.
    clock(hours=1)
    await _measure(factory, scenario.actors[1], "33", NOW + timedelta(hours=1))
    state = await _weekly(factory, account_id)
    assert (Decimal(state["used"]), Decimal(state["estimated"]), state["source"]) == (33, 2, "measured")
    kinds = [(entry.kind, entry.amount) for entry in await _entries(factory, account_id, ["observation", "estimate"])]
    assert kinds[-2:] == [("observation", Decimal("1.000000")), ("estimate", Decimal("2.000000"))]
    # Ledger amounts sum to used + estimated.
    async with factory() as db:
        total = await db.scalar(select(func.sum(SupplierQuotaLedgerEntry.amount)).where(
            SupplierQuotaLedgerEntry.account_id == account_id))
    assert Decimal(str(total)) == Decimal("35")
    # The account reading is real, but another actor measured during this worker's run.
    clock(hours=1)
    await _end(factory, run_id, NOW + timedelta(hours=2))
    await _measure(factory, worker, "38", NOW + timedelta(hours=2))
    charge = await _charge(factory, run_id)
    assert (charge.basis, charge.estimate, charge.details["weight_sample"]) == ("measured", True, None)
    assert charge.details["weight_sample_skipped"] == "other_account_activity"
    assert (await _attribute(factory, run_id))["reason"] == "other_account_activity"
    assert Decimal((await _weekly(factory, account_id))["used"]) == 38


async def test_an_api_usage_report_changes_the_quota_exactly_once(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    account_id = await _api_account(factory, [worker])
    run_id = await _start(factory, worker, scenario.tasks["planned"], NOW)
    month = await _month(factory, account_id)
    assert (month.used, month.reserved) == (0, Decimal("10.000000"))
    clock(hours=2)
    await _end(factory, run_id, NOW + timedelta(hours=2))
    report = _report(NOW, NOW + timedelta(hours=2), reported_cost=Decimal("46.10"), currency="USD")
    first = await _report_usage(factory, worker, run_id, report)
    month = await _month(factory, account_id)
    assert (month.used, month.reserved) == (Decimal("46.100000"), 0)

    # Resending the report, sweeping and reading the run change nothing more.
    count = len(await _entries(factory, account_id))
    await _report_usage(factory, worker, run_id, report)
    clock(hours=1)
    async with factory() as db:
        async with command_transaction(db):
            await SupplierRunService(db).sweep(account_id)
        page = await SupplierRunService(db).list_runs(account_id)
    assert len(await _entries(factory, account_id)) == count
    assert (await _month(factory, account_id)).used == Decimal("46.100000")
    item = page["items"][0]
    assert (item["state"], item["basis"], item["flag"], item["booked_total"]) == (
        "settled", "reported_cost", "none", Decimal("46.100000"))

    # A correction books the difference; both entries stay visible.
    corrected = report.model_copy(update={"report_id": "attempt-2", "expected_previous_digest": first.digest,
                                          "reported_cost": Decimal("45.50")})
    await _report_usage(factory, worker, run_id, corrected)
    usage = await _entries(factory, account_id, ["run_usage", "report_correction"])
    assert [(entry.kind, entry.amount, entry.used_after) for entry in usage] == [
        ("run_usage", Decimal("46.100000"), Decimal("46.100000")),
        ("report_correction", Decimal("-0.600000"), Decimal("45.500000"))]
    assert usage[1].details["previous_total"] == "46.100000" and usage[1].details["sequence"] == 2
    assert all(entry.run_id == run_id for entry in usage)
    assert (await _month(factory, account_id)).used == Decimal("45.500000")
    assert (await _charge(factory, run_id)).last_sequence == 2


async def test_same_provider_api_accounts_keep_their_run_charges_after_a_move(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    first, second = scenario.actors
    # An unassigned run has no supplier reservation.
    unassigned_start = NOW - timedelta(minutes=10)
    unassigned_run = await _start(factory, first, scenario.tasks["parent"], unassigned_start)
    await _end(factory, unassigned_run, NOW)

    work = await _api_account(factory, [first], name="Work", harness="codex")
    personal = await _api_account(factory, [second], name="Personal", harness="codex")
    work_run = await _start(factory, first, scenario.tasks["planned"], NOW)
    personal_run = await _start(factory, second, scenario.tasks["active"], NOW)
    clock(minutes=5)
    async with factory() as db:
        await SupplierQuotaService(db).link_actor(personal, first, SupplierActorLink(expected_account_id=work))

    end = clock(minutes=5)
    for actor, run, amount in ((first, work_run, "8.20"), (second, personal_run, "3.10")):
        await _end(factory, run, end)
        report = _report(NOW, end, reported_cost=Decimal(amount), currency="USD")
        await _report_usage(factory, actor, run, report)
    await _report_usage(factory, first, unassigned_run, _report(
        unassigned_start, NOW, reported_cost=Decimal("19"), currency="USD",
    ))

    assert (await _month(factory, work)).used == Decimal("8.20")
    assert (await _month(factory, personal)).used == Decimal("3.10")
    assert (await _charge(factory, work_run)).account_id == work
    assert (await _charge(factory, personal_run)).account_id == personal
    assert await _charge(factory, unassigned_run) is None


async def test_moving_a_subscription_agent_keeps_running_estimates_on_the_original_account(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    first, second = scenario.actors
    work = await _subscription_account(factory, [first], name="Work")
    personal = await _subscription_account(factory, [second], name="Personal")
    await _measure(factory, first, "20", NOW)
    await _measure(factory, second, "73", NOW)
    run_id = await _start(factory, first, scenario.tasks["planned"], NOW)
    moved_at = clock(minutes=5)
    async with factory() as db:
        await SupplierQuotaService(db).link_actor(personal, first, SupplierActorLink(expected_account_id=work))
    await _measure(factory, first, "75", moved_at)
    work_state = await _weekly(factory, work)
    personal_state = await _weekly(factory, personal)
    assert (work_state["used"], work_state["estimated"]) == (20, 2)
    assert (personal_state["used"], personal_state["estimated"]) == (75, 0)
    async with factory() as db:
        charge_accounts = (await db.scalars(select(SupplierRunCharge.account_id).where(
            SupplierRunCharge.run_id == run_id))).all()
    assert charge_accounts == [work]


async def test_unreported_unconvertible_partial_and_simulated_api_runs(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    account_id = await _api_account(factory, [worker])
    tasks = [scenario.tasks[key] for key in ("planned", "active", "resolved", "parent", "nested")]
    runs = []
    for task_id in tasks:
        run_id = await _start(factory, worker, task_id, NOW)
        await _end(factory, run_id, NOW + timedelta(hours=1))
        runs.append(run_id)
    clock(hours=1)
    unreported, unconvertible, partial, simulated, priced = runs
    assert (await _month(factory, account_id)).reserved == Decimal("50.000000")

    # No report 30 minutes after the end: the expected charge is booked as provisional.
    clock(minutes=31)
    async with factory() as db:
        async with command_transaction(db):
            await SupplierRunService(db).sweep(account_id)
    charge = await _charge(factory, unreported)
    assert (charge.state, charge.flag, charge.basis, charge.booked_total) == (
        "provisional", "unreported", "provisional", Decimal("10.000000"))
    # A late report replaces the provisional charge by the difference and clears the flag.
    late = _report(NOW, NOW + timedelta(hours=1), reported_cost=Decimal("12"), currency="USD")
    await _report_usage(factory, worker, unreported, late)
    charge = await _charge(factory, unreported)
    assert (charge.state, charge.flag, charge.booked_total) == ("settled", "none", Decimal("12.000000"))
    adjustments = await _entries(factory, account_id, ["unreported_provisional", "late_report_adjustment"])
    assert [(entry.kind, entry.amount, entry.run_id) for entry in adjustments if entry.run_id == unreported] == [
        ("unreported_provisional", Decimal("10.000000"), unreported),
        ("late_report_adjustment", Decimal("2.000000"), unreported)]

    # Every other run was swept too; a report in another currency stays provisional and is flagged.
    euro = _report(NOW, NOW + timedelta(hours=1), reported_cost=Decimal("3"), currency="EUR")
    await _report_usage(factory, worker, unconvertible, euro)
    charge = await _charge(factory, unconvertible)
    assert (charge.state, charge.flag, charge.booked_total) == ("provisional", "unconvertible", Decimal("10.000000"))
    assert "reported_cost_currency_mismatch" in (await _entries(factory, account_id, ["report_correction"]))[-1] \
        .details["conversion_reasons"]

    # Partial coverage books the larger of the converted amount and the expected charge.
    partial_report = _report(NOW, NOW + timedelta(hours=1), coverage="partial", reported_cost=Decimal("3"),
                             currency="USD")
    await _report_usage(factory, worker, partial, partial_report)
    charge = await _charge(factory, partial)
    assert (charge.flag, charge.basis, charge.booked_total, charge.estimate) == (
        "partial", "reported_cost", Decimal("10.000000"), True)

    # A simulated run is never charged: the provisional charge is reversed.
    fake = _report(NOW, NOW + timedelta(hours=1), provenance="simulated", reported_cost=Decimal("30"), currency="USD")
    await _report_usage(factory, worker, simulated, fake)
    charge = await _charge(factory, simulated)
    assert (charge.basis, charge.booked_total, charge.state) == ("simulated", Decimal("0.000000"), "settled")

    # The report's own pricing basis prices tokens when no model card applies.
    basis = UsagePricingBasis(currency="USD", unit="input_tokens", price_amount=Decimal("2"),
                              price_quantity=Decimal("1000"), version="v1", source="declared", quoted_at=NOW)
    await _report_usage(factory, worker, priced, _report(NOW, NOW + timedelta(hours=1), pricing_basis=basis))
    charge = await _charge(factory, priced)
    assert (charge.basis, charge.booked_total, charge.estimate, charge.flag) == (
        "pricing_basis", Decimal("2.000000"), True, "none")
    entry = (await _entries(factory, account_id, ["late_report_adjustment"]))[-1]
    assert entry.price_snapshot["source"] == "pricing_basis" and entry.estimate is True

    month = await _month(factory, account_id)
    assert month.reserved == 0
    assert month.used == Decimal("12") + Decimal("10") + Decimal("10") + Decimal("0") + Decimal("2")
    async with factory() as db:
        flags = await SupplierRunService(db).flag_counts(account_id, clock.now())
    assert flags == {"unconvertible": 1, "partial": 1}


async def test_card_estimates_use_the_single_active_card_and_snapshot_its_prices(delivery_store, clock, monkeypatch):
    factory, scenario, _ = delivery_store
    _, _, entry_id, _ = await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    async with factory() as db:
        # Without the model card table every card estimate is unconvertible.
        assert await linked_model_card(db, entry_id) in {(None, "model_cards_unavailable"), (None, "model_card_missing")}
    card = SimpleNamespace(id=7, key="claude-opus-5-5", revision=3, price_currency="USD",
                           price_input_per_million=Decimal("2"), price_output_per_million=Decimal("10"),
                           price_cached_input_per_million=Decimal("0.10"), price_effective_date=None)
    seen = []

    async def single_card(_db, catalog_entry_id):
        seen.append(catalog_entry_id)
        return card, None

    monkeypatch.setattr(supplier_run_service, "linked_model_card", single_card)
    account_id = await _api_account(factory, [worker])
    run_id = await _start(factory, worker, scenario.tasks["planned"], NOW)
    clock(hours=1)
    report = _report(NOW, NOW + timedelta(hours=1), quantities={
        "input_tokens": Decimal("3000000"), "cached_input_tokens": Decimal("10000000"),
        "output_tokens": Decimal("500000"), "cache_write_tokens": Decimal("0")})
    await _report_usage(factory, worker, run_id, report)
    assert seen == [entry_id]
    charge = await _charge(factory, run_id)
    assert (charge.basis, charge.booked_total, charge.estimate) == ("card_estimate", Decimal("12.000000"), True)
    entry = (await _entries(factory, account_id, ["run_usage"]))[-1]
    assert entry.estimate is True and entry.catalog_entry_id == entry_id
    assert entry.price_snapshot["card_id"] == 7 and entry.price_snapshot["per_million"]["input_tokens"] == "2.000000"
    assert entry.price_snapshot["cache_write_price"] == "input_price_x1.25"
    # A later price edit never reprices what was booked.
    card.price_input_per_million = Decimal("20")
    assert (await _charge(factory, run_id)).booked_total == Decimal("12.000000")


async def test_card_estimates_read_the_linked_model_card_row(delivery_store, clock):
    factory, scenario, _ = delivery_store
    _, _, entry_id, _ = await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    async with factory() as db:
        assert await linked_model_card(db, entry_id) == (None, "model_card_missing")
        card = ModelCard(key="card-estimate-model", name="Card estimate model", provider="openai",
                         price_currency="USD", price_input_per_million=Decimal("2"),
                         price_output_per_million=Decimal("10"), price_cached_input_per_million=Decimal("0.10"))
        db.add(card)
        await db.flush()
        db.add(ModelCardCatalogLink(card_id=card.id, catalog_entry_id=entry_id))
        retired = ModelCard(key="retired-card", name="Retired card", provider="openai", state="retired",
                            price_currency="USD", price_input_per_million=Decimal("99"))
        db.add(retired)
        await db.flush()
        db.add(ModelCardCatalogLink(card_id=retired.id, catalog_entry_id=entry_id, active=False))
        await db.commit()
        card_id = card.id
    async with factory() as db:
        found, reason = await linked_model_card(db, entry_id)
        assert reason is None and found.id == card_id
    account_id = await _api_account(factory, [worker])
    run_id = await _start(factory, worker, scenario.tasks["planned"], NOW)
    clock(hours=1)
    report = _report(NOW, NOW + timedelta(hours=1), quantities={
        "input_tokens": Decimal("3000000"), "cached_input_tokens": Decimal("10000000"),
        "output_tokens": Decimal("500000"), "cache_write_tokens": Decimal("0")})
    await _report_usage(factory, worker, run_id, report)
    charge = await _charge(factory, run_id)
    assert (charge.basis, charge.booked_total, charge.estimate) == ("card_estimate", Decimal("12.000000"), True)
    entry = (await _entries(factory, account_id, ["run_usage"]))[-1]
    assert entry.estimate is True and entry.price_snapshot["card_id"] == card_id
    assert entry.price_snapshot["card_key"] == "card-estimate-model"


def test_card_estimate_rules():
    card = SimpleNamespace(id=1, key="card", revision=1, price_currency="USD", price_input_per_million=Decimal("4"),
                           price_output_per_million=Decimal("8"), price_cached_input_per_million=None,
                           price_effective_date=None)
    amount, snapshot, reason = card_estimate(card, {"cache_write_tokens": Decimal("1000000")}, "USD")
    assert (amount, reason) == (Decimal("5.00"), None) and snapshot["cache_write_price"] == "input_price_x1.25"
    assert card_estimate(card, {"input_tokens": Decimal("1")}, "EUR")[2] == "card_currency_mismatch"
    assert card_estimate(card, {"runtime_seconds": Decimal("1")}, "USD")[2] == "token_quantities_missing"
    assert card_estimate(card, {"input_tokens": None}, "USD")[2] == "token_quantity_unknown"
    assert card_estimate(card, {"cached_input_tokens": Decimal("5")}, "USD")[2] == "card_price_missing"
    assert card_estimate(card, {"cached_input_tokens": Decimal("0")}, "USD")[0] == 0
    # A price without an end date applies on any start date.
    assert card_estimate(card, {"input_tokens": Decimal("1000000")}, "USD", date(2030, 1, 1))[0] == Decimal("4")


def test_card_estimate_honours_the_price_end_date():
    card = SimpleNamespace(id=1, key="card", revision=1, price_currency="USD", price_input_per_million=Decimal("4"),
                           price_output_per_million=None, price_cached_input_per_million=None,
                           price_effective_date=date(2026, 11, 1), price_effective_until=date(2026, 12, 6))
    tokens = {"input_tokens": Decimal("1000000")}
    assert card_estimate(card, tokens, "USD", date(2026, 12, 7)) == (None, None, "card_price_expired")
    amount, snapshot, reason = card_estimate(card, tokens, "USD", date(2026, 12, 6))
    assert (amount, reason) == (Decimal("4"), None)
    assert snapshot["price_effective_until"] == "2026-12-06" and snapshot["price_effective_date"] == "2026-11-01"
    # An unknown start date keeps the card's price.
    assert card_estimate(card, tokens, "USD")[0] == Decimal("4")


@pytest.mark.parametrize("until, with_basis, expected", [
    # The price ended the day before the run started: never the card price.
    (NOW.date() - timedelta(days=1), False, ("provisional", "unconvertible", Decimal("10.000000"))),
    (NOW.date() - timedelta(days=1), True, ("pricing_basis", "none", Decimal("2.000000"))),
    # A run on the price's last day is charged at it.
    (NOW.date(), False, ("card_estimate", "none", Decimal("4.000000"))),
])
async def test_a_run_after_the_card_price_ends_is_not_charged_at_it(
        delivery_store, clock, monkeypatch, until, with_basis, expected):
    factory, scenario, _ = delivery_store
    _, _, entry_id, _ = await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    card = SimpleNamespace(id=7, key="promotion-card", revision=1, price_currency="USD",
                           price_input_per_million=Decimal("2"), price_output_per_million=Decimal("10"),
                           price_cached_input_per_million=None, price_effective_date=None,
                           price_effective_until=until)

    async def single_card(_db, catalog_entry_id):
        return card, None

    monkeypatch.setattr(supplier_run_service, "linked_model_card", single_card)
    account_id = await _api_account(factory, [worker])
    run_id = await _start(factory, worker, scenario.tasks["planned"], NOW)
    clock(hours=1)
    basis = UsagePricingBasis(currency="USD", unit="input_tokens", price_amount=Decimal("2"),
                              price_quantity=Decimal("1000000"), version="v1", source="declared", quoted_at=NOW)
    report = _report(NOW, NOW + timedelta(hours=1), quantities={"input_tokens": Decimal("1000000"),
                                                                "output_tokens": Decimal("200000")},
                     **({"pricing_basis": basis} if with_basis else {}))
    await _report_usage(factory, worker, run_id, report)
    charge = await _charge(factory, run_id)
    assert (charge.basis, charge.flag, charge.booked_total) == expected
    entry = (await _entries(factory, account_id, ["run_usage", "unreported_provisional"]))[-1]
    assert entry.run_id == run_id
    reasons = entry.details["conversion_reasons"]
    if expected[0] == "card_estimate":
        assert entry.price_snapshot["price_effective_until"] == until.isoformat() and reasons == []
    else:
        assert "card_price_expired" in reasons


async def test_parallel_reports_from_several_agents_of_one_supplier(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    account_id = await _api_account(factory, scenario.actors, charge="5")
    keys = ("planned", "active", "resolved", "parent")
    plan = [(scenario.actors[index % 2], scenario.tasks[key]) for index, key in enumerate(keys)]
    # Runs of both agents start at once; every expected charge is counted.
    run_ids = await asyncio.gather(*(_start(factory, actor, task, NOW) for actor, task in plan))
    assert (await _month(factory, account_id)).reserved == Decimal("20.000000")
    for run_id in run_ids:
        await _end(factory, run_id, NOW + timedelta(minutes=30))
    clock(minutes=30)
    costs = [Decimal("1.25"), Decimal("2.5"), Decimal("3.75"), Decimal("4")]

    async def report(index):
        actor, _ = plan[index]
        body = _report(NOW, NOW + timedelta(minutes=30), reported_cost=costs[index], currency="USD")
        return await _report_usage(factory, actor, run_ids[index], body)

    receipts = await asyncio.gather(*(report(index) for index in range(4)))
    # The same reports again, in parallel, change nothing.
    await asyncio.gather(*(report(index) for index in range(4)))
    month = await _month(factory, account_id)
    assert (month.used, month.reserved) == (Decimal("11.500000"), 0)
    usage = await _entries(factory, account_id, ["run_usage"])
    assert sorted(entry.run_id for entry in usage) == sorted(run_ids)
    # Every booking saw the previous one.
    assert sorted(entry.used_after for entry in usage)[-1] == Decimal("11.500000")
    assert len({entry.used_after for entry in usage}) == 4

    # Corrections from both agents at once each book only their difference.
    async def correct(index):
        actor, _ = plan[index]
        body = _report(NOW, NOW + timedelta(minutes=30), report_id="attempt-2", reported_cost=costs[index] + 1,
                       currency="USD", expected_previous_digest=receipts[index].digest)
        return await _report_usage(factory, actor, run_ids[index], body)

    await asyncio.gather(*(correct(index) for index in range(4)))
    month = await _month(factory, account_id)
    assert month.used == Decimal("15.500000")
    assert len(await _entries(factory, account_id, ["report_correction"])) == 4
    async with factory() as db:
        assert await db.scalar(select(func.count()).select_from(SupplierRunCharge)) == 4


async def test_parallel_subscription_runs_and_measurements_count_each_run_once(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    first, second = scenario.actors
    account_id = await _subscription_account(factory, scenario.actors)
    await _measure(factory, first, "20", NOW)
    await _measure(factory, second, "20", NOW)
    run_ids = await asyncio.gather(_start(factory, first, scenario.tasks["planned"], NOW),
                                   _start(factory, second, scenario.tasks["active"], NOW))
    state = await _weekly(factory, account_id)
    assert Decimal(state["estimated"]) == 4
    for run_id in run_ids:
        await _end(factory, run_id, NOW + timedelta(hours=1))
    clock(hours=1)
    await asyncio.gather(_measure(factory, first, "26", NOW + timedelta(hours=1)),
                         _measure(factory, second, "26", NOW + timedelta(hours=1, seconds=1)))
    state = await _weekly(factory, account_id)
    assert (Decimal(state["used"]), Decimal(state["estimated"])) == (26, 0)
    for run_id in run_ids:
        charge = await _charge(factory, run_id)
        assert (charge.state, charge.estimate_open, charge.basis) == ("settled", False, "measured")
        # Two runs between the same measurements share the difference: no weight sample from either.
        assert charge.details["weight_sample_skipped"] == "overlapping_runs"
    async with factory() as db:
        assert await db.scalar(select(func.count()).select_from(SupplierWeightSample)) == 0
        assert await db.scalar(select(func.count()).select_from(SupplierRunCharge)) == 2


async def test_a_person_observation_overrides_the_calculated_api_total(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    account_id = await _api_account(factory, [worker])
    done = await _start(factory, worker, scenario.tasks["planned"], NOW)
    await _end(factory, done, NOW + timedelta(minutes=10))
    clock(minutes=10)
    await _report_usage(factory, worker, done, _report(NOW, NOW + timedelta(minutes=10), reported_cost=Decimal("7"),
                                                       currency="USD"))
    running = await _start(factory, worker, scenario.tasks["active"], NOW + timedelta(minutes=10))
    async with factory() as db:
        view = await SupplierQuotaService(db).record_observation(account_id, SupplierObservationCreate(
            window_key="month", used=Decimal("9"), reason="Provider console"))
    state = view["windows"][0]["state"]
    # The supplier's value replaces the calculated 7; the run still in flight keeps its reservation.
    assert (Decimal(state["used"]), Decimal(state["estimated"]), Decimal(state["reserved"]), state["source"]) == (
        9, 0, 10, "person")
    entries = await _entries(factory, account_id, ["person_entry", "reservation", "reservation_release"])
    assert [(entry.kind, entry.amount) for entry in entries[-2:]] == [
        ("reservation", Decimal("10.000000")), ("person_entry", Decimal("2.000000"))]
    assert running


async def test_a_reset_with_an_open_estimate_keeps_the_ledger_equal_to_used_plus_estimated(delivery_store, clock):
    from app.schemas.supplier_quota import SupplierCorrectionCreate

    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    account_id = await _subscription_account(factory, [worker])
    await _measure(factory, worker, "40", NOW)
    await _start(factory, worker, scenario.tasks["planned"], NOW + timedelta(minutes=1))

    async def ledger_total():
        async with factory() as db:
            return Decimal(str(await db.scalar(select(func.sum(SupplierQuotaLedgerEntry.amount)).where(
                SupplierQuotaLedgerEntry.account_id == account_id))))

    assert await ledger_total() == Decimal("42")
    # The run is still running when the window resets; an admin correction materializes the reset.
    clock(days=4)
    async with factory() as db:
        view = await SupplierQuotaService(db).record_correction(account_id, SupplierCorrectionCreate(
            window_key="weekly", amount=Decimal("3"), reason="Work before the reset"))
    state = view["windows"][0]["state"]
    # The run's estimate moves to the new instance exactly once.
    assert (Decimal(state["used"]), Decimal(state["estimated"])) == (3, 2)
    reset = (await _entries(factory, account_id, ["window_reset"]))[-1]
    assert reset.amount == Decimal("-42.000000") and reset.details["closed_estimated"] == "2.000000"
    assert await ledger_total() == Decimal("5")
    estimates = await _entries(factory, account_id, ["estimate"])
    assert [entry.amount for entry in estimates] == [Decimal("2.000000"), Decimal("2.000000")]


async def test_a_measurement_and_a_usage_report_from_the_same_agent_at_once(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    account_id = await _subscription_account(factory, [worker])
    await _measure(factory, worker, "10", NOW)
    run_ids = []
    for key in ("planned", "active", "resolved", "parent"):
        run_id = await _start(factory, worker, scenario.tasks[key], NOW)
        await _end(factory, run_id, NOW + timedelta(minutes=20))
        run_ids.append(run_id)
    clock(minutes=20)
    # Each round sends the agent's measurement and its usage report concurrently; both always succeed.
    for index, run_id in enumerate(run_ids):
        observed = NOW + timedelta(minutes=20, seconds=index)
        report = _report(NOW, NOW + timedelta(minutes=20), report_id=f"attempt-{index}",
                         reported_cost=Decimal("1"), currency="USD")
        measured, receipt = await asyncio.wait_for(asyncio.gather(
            _measure(factory, worker, str(11 + index), observed),
            _report_usage(factory, worker, run_id, report)), timeout=60)
        assert measured["quota_recorded"] is True and receipt.sequence == 1
    state = await _weekly(factory, account_id)
    assert (Decimal(state["used"]), Decimal(state["estimated"])) == (14, 0)
    async with factory() as db:
        charges = (await db.scalars(select(SupplierRunCharge).order_by(SupplierRunCharge.id))).all()
    assert [charge.estimate_open for charge in charges] == [False] * 4


MIGRATION = importlib.import_module("app.migrations.versions.20261206_0053_supplier_run_charges")


@pytest.mark.parametrize(
    "dialect",
    [
        pytest.param("sqlite", marks=pytest.mark.sqlite),
        pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network]),
    ],
)
def test_run_charge_migration_applies_and_downgrades(dialect, request, tmp_path, configure_database):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_supplier_runs.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    tables = {"supplier_run_charges", "supplier_weight_samples"}
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, MIGRATION.revision)
            assert tables <= set(inspect(db).get_table_names())
            command.downgrade(config, MIGRATION.down_revision)
            assert not tables & set(inspect(db).get_table_names())
            command.upgrade(config, MIGRATION.revision)
            accounts = sa.table("supplier_accounts", sa.column("id"), sa.column("key"), sa.column("name"),
                                sa.column("provider"), sa.column("kind"), sa.column("quota_unit"),
                                sa.column("created_by"), sa.column("revision"), sa.column("created_at"),
                                sa.column("updated_at"))
            db.execute(accounts.insert().values(key="anthropic-claude-code-subscription", name="Claude",
                                                provider="anthropic", kind="subscription", quota_unit="percent",
                                                created_by="auto", revision=1, created_at=NOW, updated_at=NOW))
            account = db.scalar(select(accounts.c.id))
            db.execute(SupplierRunCharge.__table__.insert().values(
                account_id=account, run_identity="0" * 64, run_started_at=NOW, expected_amount=Decimal("2"),
                estimate_open=True, booked_total=Decimal("0"), details={}, revision=1, created_at=NOW,
                updated_at=NOW))
            db.commit()
            with pytest.raises(RuntimeError, match="discard supplier run charges"):
                command.downgrade(config, MIGRATION.down_revision)
            db.rollback()
    finally:
        engine.dispose()
