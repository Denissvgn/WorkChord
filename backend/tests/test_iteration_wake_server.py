"""What a wait sees of reviews, approvals, dependencies and quota on the real application, on both databases."""

import asyncio
from datetime import timedelta
from decimal import Decimal
import json

import httpx
import pytest
from sqlalchemy import select, update

from app.cli.iteration_ci import Hold
from app.cli.iteration_coordinator import Connection, Pause, activate, tick
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry
from app.models.supplier_quota import SupplierQuotaWindow
from app.models.task import Task, TaskDependency
from app.schemas.supplier_quota import (
    SupplierAllocationSet, SupplierObservationCreate, SupplierQuotaMeasurement, SupplierWindowUpdate,
)
from app.services.pm_harness_service import INSTALLATION_PREFIX
from app.services.supplier_limit_service import SupplierLimitService
from app.services.supplier_quota_service import SupplierQuotaService
from tests.support.app_reads import call, read_application
from tests.support.wait_world import World, changes
from tests.test_delivery_evidence import (  # noqa: F401
    PM_KEY, SHA_A, command, delivery_store, github, managed_store, pull, submission_body, team, webhook,
)
from tests.test_iteration_coordinator import workspace
from tests.test_iteration_limits import snapshot
from tests.test_managed_authority import client as session_client
from tests.test_quota_observation import (  # noqa: F401
    CATALOG_KEY, H, NOW, OPERATOR, RESETS, SECOND, _agent_capacity, _gate, _report, _store, _subscription_account, clock,
    operator_key, run_clock, supplier_clock,
)
from tests.test_schedule_follows_actual_dates import _begin_next, _client
from tests.test_supplier_cost_limits import _api_account
from tests.test_task_approvals import PM_KEY as APPROVAL_PM_KEY, _approval, gated  # noqa: F401


@pytest.fixture
def world(tmp_path, monkeypatch):
    return World(tmp_path / "wait", monkeypatch)


def seen_task(result, iteration_id, task_id):
    """The change of one task, which the task watch and the iteration watch must report alike."""
    found = changes(result)
    assert found.pop(f"task:{task_id}") == found.pop(f"iteration:{iteration_id}/task:{task_id}")
    return {**changes(result)[f"task:{task_id}"]}


async def test_each_step_of_a_review_ends_the_wait(delivery_store, github, world, capsys):  # noqa: F811
    factory, scenario, _ = delivery_store
    ids, _ = await team(factory, scenario)
    task_id, iteration_id = ids["work"], scenario.iterations[0]
    worker_key, reviewer_key = scenario.actor_keys
    argv = ["--task", task_id, "--iteration", iteration_id]

    async def version():
        async with factory() as db:
            return (await db.get(Task, task_id)).version

    async def assign(http, receipt):
        return (await command(http, PM_KEY, "POST", "/api/agent/assignments", {
            "task_id": task_id, "actor_id": scenario.actors[1], "purpose": "verification",
            "expected_task_version": await version()}, receipt))["id"]

    async def cancel(http, assignment, receipt):
        async with factory() as db:
            revision = (await db.get(AgentActor, scenario.actors[1])).queue_revision
        await command(http, PM_KEY, "PATCH", f"/api/agent/assignments/{assignment}",
                      {"state": "cancelled", "expected_queue_revision": revision}, receipt)

    async def verdict(http, assignment, value, receipt, **extra):
        await command(http, reviewer_key, "POST", "/api/agent/me/reviews/verdict", {
            "assignment_id": assignment, "expected_task_version": await version(), "verdict": value,
            "evidence": {"reviewed_head": SHA_A}, **extra}, receipt)

    async with _client() as http:
        read_application(world, http, {"X-Agent-API-Key": PM_KEY})

        async def news():
            """What changed since the last step. The claim is judged by the server's time, which is not simulated."""
            return seen_task(await call(world, capsys, *argv, timeout=1), iteration_id, task_id)

        assert not (await call(world, capsys, *argv, timeout=1))["changed"]
        receipt = await _begin_next(http, scenario, "begin")
        begun = await news()
        assert begun["status"] == "active" and begun["claim"] and "claim" not in begun.get("blockers", [])
        await command(http, worker_key, "POST", "/api/agent/me/work/submit", submission_body(receipt, SHA_A), "submit")
        submitted = await news()
        assert (submitted["status"], submitted["review"], submitted["claim"]) == (
            "resolved", {"state": "unassigned", "assignment_id": None}, None)
        first = await assign(http, "assign-first")
        assert await news() == {"review": {"state": "assigned", "assignment_id": first}}

        # An edited title moves the task on, and the review no longer covers it.
        async with factory() as db:
            current = await db.get(Task, task_id)
            await db.execute(update(Task).where(Task.id == task_id).values(title="Another title", version=current.version + 1))
            await db.commit()
        assert await news() == {"review": {"state": "stale", "assignment_id": first}}
        await cancel(http, first, "cancel-first")
        assert await news() == {"review": {"state": "unassigned", "assignment_id": None}}
        second = await assign(http, "assign-second")
        assert await news() == {"review": {"state": "assigned", "assignment_id": second}}

        await webhook(factory, "opened", pull(SHA_A), "opened")
        assert await news() == {"merge": "open", "review": {"state": "stale", "assignment_id": second}}
        await cancel(http, second, "cancel-second")
        third = await assign(http, "assign-third")
        assert (await news())["review"] == {"state": "assigned", "assignment_id": third}
        await verdict(http, third, "pass", "pass")
        passed = await news()
        assert (passed["review"]["state"], passed["awaiting_merge"]) == ("approved", True)
        await verdict(http, third, "reject", "reject", reason="The header row is missing", rework_actor_id=scenario.actors[0])
        failed = await news()
        assert (failed["status"], failed["review"], failed["awaiting_merge"]) == ("active", None, False)


async def test_an_edit_without_a_live_review_is_no_news(delivery_store, github, world, capsys):  # noqa: F811
    factory, scenario, _ = delivery_store
    ids, _ = await team(factory, scenario)
    async with _client() as http:
        read_application(world, http, {"X-Agent-API-Key": PM_KEY})
        await call(world, capsys, "--task", ids["work"], timeout=1)
        async with factory() as db:
            current = await db.get(Task, ids["work"])
            await db.execute(update(Task).where(Task.id == current.id).values(title="Another title", version=current.version + 1))
            await db.commit()
        assert not (await call(world, capsys, "--task", ids["work"], timeout=1))["changed"]


async def test_approvals_and_dependencies_end_the_wait(gated, world, capsys):  # noqa: F811
    factory, scenario, _, _ = gated
    task_id, design_id, iteration_id = scenario.tasks["planned"], scenario.tasks["resolved"], scenario.iterations[0]
    argv = ["--task", task_id, "--iteration", iteration_id]
    async with session_client(**{"X-Agent-API-Key": APPROVAL_PM_KEY, "X-Command-Reason": "The owner approved it"}) as http:
        read_application(world, http, {})

        async def news():
            return seen_task(await call(world, capsys, *argv, timeout=1), iteration_id, task_id)

        await call(world, capsys, *argv, timeout=1)
        assert world.stored()["sample"][f"task:{task_id}"]["approval"] == {"missing": 1, "tasks": [design_id]}
        async with factory() as db:
            design = await db.get(Task, design_id)
        approved = await http.post(f"/api/tasks/{design_id}/approvals", json=_approval(design))
        assert approved.status_code == 201, approved.text
        assert await news() == {"approval": None}

        async with factory() as db:  # A second prerequisite with a gate of its own.
            source = await db.get(Task, task_id)
            gate = Task(iteration_id=source.iteration_id, project_id=source.project_id, title="Second design", status="resolved",
                        brief=design.brief, brief_revision=1)
            db.add(gate)
            await db.flush()
            db.add(TaskDependency(task_id=task_id, depends_on_id=gate.id))
            await db.commit()
        # The new task joined the iteration as well, so the iteration watch names both.
        found = changes(await call(world, capsys, *argv, timeout=1))
        assert found[f"task:{task_id}"]["approval"] == {"missing": 1, "tasks": [gate.id]}
        assert f"iteration:{iteration_id}/task:{gate.id}" in found

        for status, expected in (("active", True), ("resolved", False)):  # The prerequisite is reopened, then done again.
            async with factory() as db:
                await db.execute(update(Task).where(Task.id == design_id).values(status=status))
                await db.commit()
            found = changes(await call(world, capsys, *argv, timeout=1))
            assert ("dependencies" in found[f"task:{task_id}"]["blockers"]) is expected
        async with factory() as db:  # An open prerequisite is added.
            source = await db.get(Task, task_id)
            work = Task(iteration_id=source.iteration_id, project_id=source.project_id, title="Open work", status="planned")
            db.add(work)
            await db.flush()
            db.add(TaskDependency(task_id=task_id, depends_on_id=work.id))
            await db.commit()
        found = changes(await call(world, capsys, *argv, timeout=1))
        assert "dependencies" in found[f"task:{task_id}"]["blockers"]


# ---------------------------------------------------------------- quota

USED_UP = {"state": "exhausted", "reason": "supplier_quota_exhausted", "next_action": "wait_for_reset"}
AFTER_RESET = {"state": "reset", "reason": "quota_window_reset", "next_action": "report_reading"}
CURRENT = {"state": "current", "reason": "newer_reading_unknown", "next_action": "none"}
PAUSED = {"state": "paused", "reason": "session_limited", "next_action": "wait_for_session"}


async def _more_agents(factory, *names):
    async with factory() as db:
        entry = await db.scalar(select(AgentModelCatalogEntry.id).where(AgentModelCatalogEntry.key == CATALOG_KEY))
        agents = [AgentActor(name=name, display_name=name, role="worker", api_key_hash=name,
                             scopes='["runs:write","tasks:read","tasks:write"]') for name in names]
        db.add_all(agents)
        await db.flush()
        db.add_all(AgentModelBinding(actor_id=agent.id, model_catalog_id=entry, is_default=True) for agent in agents)
        await db.commit()
        return [agent.id for agent in agents]


async def _model(factory, key, provider="anthropic"):
    async with factory() as db:
        entry = AgentModelCatalogEntry(key=key, provider=provider, configured_model_alias=key, reasoning_tier=3,
                                       effort="high", context_tier="large", cost_tier="high", latency_tier="balanced")
        db.add(entry)
        await db.commit()
        return entry.id


def quota_states(result, account=None):
    """The quota events of a result by watch: state, reason and next action. Each names its account and model as well."""
    found = {}
    for watch, after in changes(result).items():
        assert set(after) == {"account_id", "account_kind", "model", "state", "reason", "next_action"}
        assert account in (None, after["account_id"]) and after["model"]
        found[watch] = {key: after[key] for key in ("state", "reason", "next_action")}
    return found


def quotas(*items):
    return [part for item in items for part in ("--quota", item)]


async def test_agents_of_one_account_wake_together_and_others_do_not(
        delivery_store, clock, operator_key, world, capsys):  # noqa: F811
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    first, second = scenario.actors
    third, = await _more_agents(factory, "elsewhere")
    account = await _subscription_account(factory, [first, second])
    await _subscription_account(factory, [third], name="Another login")
    for actor in (first, third):
        await _report(factory, actor, 40, observed=NOW)
    async with _client() as http:
        read_application(world, http, OPERATOR)

        async def news():
            pair = quota_states(await call(world, capsys, *quotas(first, second), timeout=1), account)
            alone = await call(world, capsys, *quotas(third), state=world.folder / "alone.json", timeout=1)
            assert not alone["changed"] and alone["waited_s"] == 1
            return pair

        assert await news() == {}
        assert world.stored()["sample"][f"quota:{first}"] == {
            "account_id": account, "account_kind": "subscription", "model": CATALOG_KEY, **CURRENT}
        clock.set(NOW + H)
        await _report(factory, first, 41, observed=clock.now())
        assert await news() == {}  # A figure alone wakes nobody.
        await _report(factory, first, 100, observed=clock.now() + SECOND)
        assert await news() == {f"quota:{actor}": USED_UP for actor in (first, second)}
        # A fresh week for the third agent, so that only the shared account passes its reset.
        clock.set(RESETS - SECOND)
        await _report(factory, third, 41, observed=clock.now(), resets=RESETS + timedelta(days=2))
        assert await news() == {}
        clock.set(RESETS)
        assert await news() == {f"quota:{actor}": AFTER_RESET for actor in (first, second)}
        clock.set(RESETS + H)
        await _report(factory, second, 2, observed=clock.now(), resets=RESETS + timedelta(days=7))
        assert await news() == {f"quota:{actor}": CURRENT for actor in (first, second)}


async def test_a_limit_of_one_agent_or_of_another_model_wakes_only_whom_it_holds(
        delivery_store, clock, operator_key, world, capsys):  # noqa: F811
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    first, second = scenario.actors
    account = await _subscription_account(factory, [first, second])
    other = await _model(factory, "anthropic.other.high")
    async with factory() as db:
        db.add(AgentModelBinding(actor_id=first, model_catalog_id=other, is_default=False))
        db.add(SupplierQuotaWindow(account_id=account, key="other-weekly", quota_limit=100, applies_to=["anthropic.other.high"]))
        await db.commit()

    async def enter(window, used):
        async with factory() as db:
            await SupplierQuotaService(db).record_observation(account, SupplierObservationCreate(
                window_key=window, used=Decimal(used), observed_at=clock.now(), resets_at=RESETS))

    await _report(factory, first, 40, observed=NOW)
    await enter("other-weekly", 10)
    argv = quotas(first, f"{first}:anthropic.other.high", second)
    async with _client() as http:
        read_application(world, http, OPERATOR)
        await call(world, capsys, *argv, timeout=1)
        await enter("other-weekly", 100)
        assert quota_states(await call(world, capsys, *argv, timeout=1)) == {f"quota:{first}:anthropic.other.high": USED_UP}
        clock.set(NOW + H)
        await _report(factory, first, 40, observed=clock.now(), session_limited_until=(NOW + 3 * H).isoformat())
        assert quota_states(await call(world, capsys, *argv, timeout=1)) == {f"quota:{first}": PAUSED}


async def test_an_api_budget_and_local_work_follow_their_own_rules(
        delivery_store, clock, operator_key, world, capsys):  # noqa: F811
    factory, scenario, _ = delivery_store
    _, _, _, local_entry = await _store(factory, scenario)
    subscriber = scenario.actors[0]
    await _subscription_account(factory, [subscriber])
    await _report(factory, subscriber, 40, observed=NOW)
    api_entry = await _model(factory, "openai.gpt-test.high", "openai")
    async with factory() as db:
        paid = AgentActor(name="paid", display_name="paid", role="worker", api_key_hash="paid", scopes="[]")
        local = AgentActor(name="local", display_name="local", role="worker", api_key_hash="local", scopes="[]",
                           quota_free_local=True)
        db.add_all([paid, local])
        await db.flush()
        db.add_all([AgentModelBinding(actor_id=paid.id, model_catalog_id=api_entry, is_default=True),
                    AgentModelBinding(actor_id=local.id, model_catalog_id=local_entry, is_default=True)])
        await db.commit()
        paid, local = paid.id, local.id
    account = await _api_account(factory, [paid])
    async with factory() as db:
        await SupplierLimitService(db).set_allocation(account, paid, SupplierAllocationSet(amount=Decimal(100), reason="Whole total"))

    async def spend(used):
        async with factory() as db:
            await SupplierQuotaService(db).record_observation(account, SupplierObservationCreate(
                window_key="month", used=Decimal(used), observed_at=clock.now()))

    argv = quotas(paid, local)
    async with _client() as http:
        read_application(world, http, OPERATOR)

        async def news():
            return quota_states(await call(world, capsys, *argv, timeout=1))

        assert await news() == {}
        sample = world.stored()["sample"]
        assert (sample[f"quota:{paid}"]["state"], sample[f"quota:{local}"]["state"], sample[f"quota:{local}"]["reason"]) == (
            "current", "not_applicable", "free_local")
        clock.set(NOW + H)
        await _report(factory, subscriber, 100, observed=clock.now())
        assert await news() == {}  # The subscription of somebody else is used up.
        await spend(100)
        spent = {"state": "exhausted", "reason": "supplier_cost_limit_reached", "next_action": "review_cost_limit"}
        assert await news() == {f"quota:{paid}": spent}
        clock.set(NOW + 30 * H)  # No provider reading is asked for, however old everything is.
        assert await news() == {}
        async with factory() as db:
            await SupplierQuotaService(db).update_window(account, "month", SupplierWindowUpdate(limit=Decimal(200), reason="Raised"))
        assert await news() == {f"quota:{paid}": {"state": "current", "reason": None, "next_action": "none"}}
        async with factory() as db:
            await db.execute(update(AgentActor).where(AgentActor.id == local).values(quota_free_local=False))
            await db.commit()
        assert await news() == {f"quota:{local}": {
            "state": "unavailable", "reason": "quota_local_approval_required", "next_action": "link_account"}}


async def test_the_clock_wakes_and_permits_nothing(delivery_store, clock, operator_key, world, capsys):  # noqa: F811
    """Past a session limit, the age of a reading and the reset of a used-up week. Each time a new reading is missing."""
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    old, used_up = scenario.actors
    limited, = await _more_agents(factory, "limited")
    await _subscription_account(factory, [old])
    await _subscription_account(factory, [used_up], name="Used-up login")
    await _subscription_account(factory, [limited], name="Login with a session limit")
    await _report(factory, old, 40, observed=NOW, resets=RESETS + timedelta(days=3))
    await _report(factory, used_up, 100, observed=NOW)
    await _report(factory, limited, 40, observed=NOW, resets=RESETS + timedelta(days=3),
                  session_limited_until=(NOW + 2 * H).isoformat())
    world.on_read = lambda name: clock.set(NOW + timedelta(seconds=world.now))
    argv = quotas(old, used_up, limited)
    async with _client() as http:
        read_application(world, http, OPERATOR)

        async def news_after(moment):
            """What the wait reports when only the clock moves past this time."""
            world.now = (moment - NOW).total_seconds() - 50.0
            return quota_states(await call(world, capsys, *argv))

        await call(world, capsys, *argv, timeout=1)
        assert await news_after(NOW + 2 * H) == {f"quota:{limited}": {
            "state": "reset", "reason": "session_limited", "next_action": "report_reading"}}
        assert await _poll_with(factory, limited) == (("refresh_capacity", "worker"), [])
        expired = {"state": "expired", "reason": "quota_reading_expired", "next_action": "report_reading"}
        assert await news_after(NOW + 24 * H) == {f"quota:{actor}": expired for actor in (old, limited)}
        assert await news_after(RESETS) == {f"quota:{used_up}": AFTER_RESET}
    for actor in (old, used_up, limited):
        assert await _poll_with(factory, actor) == (("refresh_capacity", "worker"), [])


async def _poll_with(factory, actor):
    """One coordinator poll in which the planned worker has the capacity that the server shows for this actor."""
    scope, _, rows, dispatched, respond = workspace()
    shown = await _agent_capacity(factory, actor)
    identity = {key: rows[16][key] for key in ("actor_id", "catalog_key", "catalog_entry_id")}
    # Its windows stay those of the workspace, valid by the clock of the poll. The observation alone can hold it.
    rows[16] = {**rows[16], "observation": shown["observation"], "status": "available", "available_units": "10", **identity}
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        try:
            return (await tick(writer))["action"], dispatched
        except Pause as hold:
            return (str(hold), hold.owner), dispatched


async def test_from_a_used_up_week_to_one_assignment(delivery_store, clock, operator_key, world, tmp_path, capsys):  # noqa: F811
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    worker = scenario.actors[0]
    other, = await _more_agents(factory, "elsewhere")
    account = await _subscription_account(factory, [worker])
    await _subscription_account(factory, [other], name="Another login")
    await _report(factory, worker, 100, observed=NOW)
    clock.set(RESETS - 2 * H)
    await _report(factory, other, 40, observed=clock.now(), resets=RESETS + timedelta(days=2))
    loop, next_week = asyncio.get_running_loop(), RESETS + timedelta(days=7)

    async def measure(payload):
        async with factory() as db:
            return await SupplierQuotaService(db).record_measurement(
                await db.get(AgentActor, worker), SupplierQuotaMeasurement(**payload))

    def wait_for(coroutine):
        return asyncio.run_coroutine_threadsafe(coroutine, loop).result(60)

    async with _client() as http:
        read_application(world, http, OPERATOR)
        clock.set(RESETS - H)
        await call(world, capsys, *quotas(worker, other), timeout=1)
        clock.set(RESETS + H)
        assert quota_states(await call(world, capsys, *quotas(worker, other), timeout=1)) == {f"quota:{worker}": AFTER_RESET}
        assert await _poll_with(factory, worker) == (("refresh_capacity", "worker"), [])

        # The live meter is read twice in one check, because the week is new.
        gate = _gate(tmp_path, worker, account, None, None, clock, read=lambda: snapshot(3, next_week),
                     measure=lambda payload: wait_for(measure(payload)))
        gate.capacity = lambda: wait_for(_agent_capacity(factory, worker))
        with pytest.raises(Hold, match="Refresh usage before dispatch"):
            await asyncio.to_thread(gate.check, report=False)
        assert not (await call(world, capsys, *quotas(worker, other), timeout=1))["changed"]
        await asyncio.to_thread(gate.check, report=True)
        assert quota_states(await call(world, capsys, *quotas(worker, other), timeout=1)) == {f"quota:{worker}": CURRENT}
        action, dispatched = await _poll_with(factory, worker)
        assert action == "assigned" and [item["actor_id"] for item in dispatched] == [16]
