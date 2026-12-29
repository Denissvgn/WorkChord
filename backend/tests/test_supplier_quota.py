"""Supplier accounts: agent measurements, admin commands, lazy window resets, resolution and concurrency."""

import asyncio
import importlib
import json
from datetime import datetime, timedelta
from decimal import Decimal

import httpx
import pytest
import sqlalchemy as sa
from alembic import command
from sqlalchemy import create_engine, func, inspect, select, update

from app.config import get_settings
from app.main import app
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry
from app.models.identity import Principal, WorkspaceAuthorityState
from app.models.supplier_quota import (
    SupplierAccount,
    SupplierQuotaLedgerEntry,
    SupplierQuotaWindow,
    SupplierQuotaWindowState,
)
from app.schemas.supplier_quota import (
    SupplierAccountCreate,
    SupplierActorLink,
    SupplierCorrectionCreate,
    SupplierQuotaMeasurement,
)
from app.services import supplier_quota_service, supplier_run_service
from app.services.agent_service import hash_api_key
from app.services.supplier_quota_service import SupplierQuotaError, SupplierQuotaService, month_bounds
from app.services.upgrade_service import alembic_config
from tests.test_admin_step_up import LOCAL_TOKEN, elevate, key_client, local_store, mint, provider, set_role  # noqa: F401
from tests.test_admin_step_up import client as session_client, step_up_refused
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_managed_authority import managed_store  # noqa: F401

NOW = datetime.fromisoformat("2026-12-07T09:00:00+00:00")
RESETS = datetime.fromisoformat("2026-12-10T18:00:00+00:00")
OPERATOR_KEY = "supplier-quota-operator-fixture"
PM_KEY = "supplier-quota-pm-fixture"
OPERATOR = {"X-Admin-API-Key": OPERATOR_KEY}
PM = {"X-Agent-API-Key": PM_KEY}
CATALOG_KEY = "anthropic.claude-opus-5-5.high"


@pytest.fixture
def clock(monkeypatch):
    state = {"now": NOW}
    for service in (supplier_quota_service, supplier_run_service):
        monkeypatch.setattr(service, "utc_now", lambda: state["now"])

    def move(**delta):
        state["now"] = state["now"] + timedelta(**delta)
        return state["now"]

    return move


@pytest.fixture
def operator_key(monkeypatch):
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", OPERATOR_KEY)
    get_settings.cache_clear()
    yield
    monkeypatch.delenv("WORKCHORD_ADMIN_API_KEY")
    get_settings.cache_clear()


def _client():
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")


async def _store(factory, scenario):
    """An operator identity, a PM reader, and both scenario actors bound to one Claude catalog model."""
    async with factory() as db:
        operator = Principal(kind="system", display_name="Operator API")
        db.add(operator)
        await db.flush()
        db.add(WorkspaceAuthorityState(id=1, operator_principal_id=operator.id))
        pm = AgentActor(name="supplier-pm", display_name="Supplier PM", role="pm",
                        api_key_hash=hash_api_key(PM_KEY), scopes='["planning:read"]')
        entry = AgentModelCatalogEntry(key=CATALOG_KEY, provider="Anthropic", configured_model_alias="claude-opus-5-5",
                                       reasoning_tier=3, effort="high", context_tier="large", cost_tier="high",
                                       latency_tier="balanced")
        local = AgentModelCatalogEntry(key="local.qwen.medium", provider="local", configured_model_alias="qwen",
                                       reasoning_tier=1, effort="medium", context_tier="small", cost_tier="low",
                                       latency_tier="fast", local_first=True)
        db.add_all([pm, entry, local])
        await db.flush()
        for actor_id in scenario.actors:
            db.add(AgentModelBinding(actor_id=actor_id, model_catalog_id=entry.id, is_default=True))
        # The scenario's workers hold only tasks:read; the usage report needs a write scope, so give them work:execute.
        await db.execute(update(AgentActor).where(AgentActor.id.in_(scenario.actors))
                         .values(scopes=json.dumps(["tasks:read", "work:execute"])))
        await db.commit()
        return operator.id, pm.id, entry.id, local.id


def _measurement(used, *, observed=NOW, resets=RESETS, **extra):
    return {"windows": [{"key": "weekly", "used_percent": str(used), "resets_at": resets.isoformat()}],
            "observed_at": observed.isoformat(), "harness": "claude-code", **extra}


def _worker(scenario, index=0):
    return {"X-Agent-API-Key": scenario.actor_keys[index]}


async def _subscription_account(factory, actor_ids, *, name="Claude subscription"):
    async with factory() as db:
        account = await SupplierQuotaService(db).create_account(SupplierAccountCreate(
            name=name, provider="anthropic", harness="claude-code", kind="subscription"))
        for actor_id in actor_ids:
            await SupplierQuotaService(db).link_actor(account["id"], actor_id, SupplierActorLink())
    return account["id"]


async def test_a_tasks_read_worker_is_refused_the_usage_report_over_rest_with_the_next_step(delivery_store, clock,
                                                                                            operator_key):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    async with factory() as db:
        await db.execute(update(AgentActor).where(AgentActor.id == scenario.actors[0]).values(scopes='["tasks:read"]'))
        await db.commit()
    async with _client() as client:
        refused = await client.post("/api/agent/supplier-quota/measurements", headers=_worker(scenario),
                                    json=_measurement("40"))
    assert refused.status_code == 403
    detail = refused.json()["detail"]
    assert detail["code"] == "agent_permission_denied"
    assert "work:execute" in detail["message"] and "planning:write" in detail["message"]
    assert detail["next_step"]["kind"] == "grant_quota_report_scope"
    assert detail["next_step"]["authority"] == "workspace_operator"
    async with factory() as db:
        assert await db.scalar(select(func.count()).select_from(SupplierAccount)) == 0


async def _ledger(factory, account_id):
    async with factory() as db:
        return list((await db.scalars(select(SupplierQuotaLedgerEntry).where(
            SupplierQuotaLedgerEntry.account_id == account_id).order_by(SupplierQuotaLedgerEntry.id))).all())


@pytest.mark.parametrize("auth_mode", ["trusted_local", "managed"])
async def test_agent_measurement_sets_the_weekly_window_on_the_assigned_account(
        delivery_store, clock, operator_key, auth_mode, monkeypatch):
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", auth_mode)
    get_settings.cache_clear()
    factory, scenario, _ = delivery_store
    operator_id, pm_id, entry_id, _ = await _store(factory, scenario)
    async with _client() as client:
        created = await client.post("/api/supplier-accounts", headers=OPERATOR, json={
            "name": "Claude subscription", "provider": "anthropic", "harness": "claude-code", "kind": "subscription",
        })
        assert created.status_code == 201, created.text
        account_id = created.json()["id"]
        for actor_id in scenario.actors:
            linked = await client.put(f"/api/supplier-accounts/{account_id}/actors/{actor_id}", headers=OPERATOR)
            assert linked.status_code == 200, linked.text
        first = await client.post("/api/agent/supplier-quota/measurements", headers=_worker(scenario),
                                  json=_measurement("40", session_limited_until=(NOW + timedelta(hours=2)).isoformat()))
        assert first.status_code == 200, first.text
        body = first.json()
        assert body["quota_recorded"] is True and body["account_created"] is False
        account = body["account"]
        assert account["id"] == account_id and account["key"].startswith("anthropic-claude-code-subscription-")
        assert (account["kind"], account["quota_unit"], account["created_by"]) == ("subscription", "percent", "person")
        weekly = account["windows"][0]
        assert weekly["key"] == "weekly" and Decimal(weekly["limit"]) == 100
        state = weekly["state"]
        assert Decimal(state["used"]) == 40 and Decimal(state["remaining"]) == 60
        assert state["source"] == "measured" and state["age_seconds"] == 0 and state["stale"] is False
        assert datetime.fromisoformat(state["resets_at"]) == RESETS
        assert body["session_limited_until"] is not None
        assert account["actors"][0]["id"] == scenario.actors[0]
        assert account["actors"][0]["assignment_source"] == "admin"

        # Resending the same measurement changes nothing.
        again = await client.post("/api/agent/supplier-quota/measurements", headers=_worker(scenario),
                                  json=_measurement("40", session_limited_until=(NOW + timedelta(hours=2)).isoformat()))
        assert again.status_code == 200 and again.json()["account_created"] is False
        entries = await _ledger(factory, account_id)
        assert [entry.kind for entry in entries] == ["configuration"] * 4 + ["observation"]
        assert all(entry.principal_id is not None for entry in entries)

        # A later measurement sets the state and books the drift; it clears the session limit.
        clock(hours=3)
        later = await client.post("/api/agent/supplier-quota/measurements", headers=_worker(scenario),
                                  json=_measurement("46", observed=NOW + timedelta(hours=3)))
        assert later.status_code == 200, later.text
        assert later.json()["session_limited_until"] is None
        assert Decimal(later.json()["account"]["windows"][0]["state"]["used"]) == 46
        # An older measurement arriving late is recorded and changes nothing.
        late = await client.post("/api/agent/supplier-quota/measurements", headers=_worker(scenario),
                                 json=_measurement("44", observed=NOW + timedelta(hours=1)))
        assert Decimal(late.json()["account"]["windows"][0]["state"]["used"]) == 46
        entries = await _ledger(factory, account_id)
        assert [(entry.kind, entry.amount, entry.used_after) for entry in entries[-2:]] == [
            ("observation", Decimal("6.000000"), Decimal("46.000000")),
            ("observation", Decimal("0.000000"), Decimal("46.000000")),
        ]
        assert entries[-1].details["superseded"] is True

        # Appropriately assigned agents share the account's window.
        second = await client.post("/api/agent/supplier-quota/measurements", headers=_worker(scenario, 1),
                                   json=_measurement("47", observed=NOW + timedelta(hours=3, minutes=1)))
        assert second.json()["account"]["id"] == account_id and second.json()["account_created"] is False

        # A worker key cannot read accounts; a PM reader sees amounts and a ledger without principals.
        assert (await client.get("/api/supplier-accounts", headers=_worker(scenario))).status_code == 403
        listed = await client.get("/api/supplier-accounts", headers=PM)
        assert listed.status_code == 200, listed.text
        assert [row["id"] for row in listed.json()] == [account_id]
        assert len(listed.json()[0]["actors"]) == 2
        pm_ledger = (await client.get(f"/api/supplier-accounts/{account_id}/ledger?limit=2", headers=PM)).json()
        assert pm_ledger["has_more"] is True and len(pm_ledger["items"]) == 2
        assert all(item["principal_id"] is None for item in pm_ledger["items"])
        rest = (await client.get(f"/api/supplier-accounts/{account_id}/ledger?before_id={pm_ledger['next_before_id']}",
                                 headers=OPERATOR)).json()
        assert all(item["principal_id"] is not None for item in rest["items"])

        # Both actors and the catalog model resolve to exactly this account.
        for query in (f"actor_id={scenario.actors[0]}", f"catalog_key={CATALOG_KEY}"):
            resolved = (await client.get(f"/api/supplier-accounts/resolve?{query}", headers=PM)).json()
            assert (resolved["status"], resolved["account_id"]) == ("set", account_id)
        none = (await client.get(f"/api/supplier-accounts/resolve?actor_id={pm_id}", headers=PM)).json()
        assert (none["status"], none["reason"]) == ("none", "supplier_account_not_set")
        local = (await client.get("/api/supplier-accounts/resolve?catalog_key=local.qwen.medium", headers=PM)).json()
        assert (local["status"], local["reason"]) == ("none", "local_model")


async def test_same_provider_and_harness_accounts_keep_separate_usage(delivery_store, clock, operator_key):
    factory, scenario, _ = delivery_store
    _, unassigned_actor_id, catalog_id, _ = await _store(factory, scenario)
    work_actor, personal_actor = scenario.actors
    # This agent uses the very same catalog model and harness, but has no assignment.
    async with factory() as db:
        actor = await db.get(AgentActor, unassigned_actor_id)
        actor.scopes = '["planning:write", "planning:read"]'
        db.add(AgentModelBinding(actor_id=actor.id, model_catalog_id=catalog_id, is_default=True))
        await db.commit()

    async with _client() as client:
        accounts_url = "/api/supplier-accounts"
        report_url = "/api/agent/supplier-quota/measurements"
        account_fields = {"provider": "anthropic", "harness": "claude-code", "kind": "subscription"}
        work = await client.post(accounts_url, headers=OPERATOR, json={**account_fields, "name": "Work"})
        assert work.status_code == 201, work.text
        work = work.json()
        work_url = f"{accounts_url}/{work['id']}"

        # Even a single matching account must be chosen by an admin.
        skipped = await client.post(report_url, headers=PM, json=_measurement("90"))
        assert skipped.status_code == 200, skipped.text
        assert (skipped.json()["reason"], skipped.json()["account"]) == ("supplier_account_not_set", None)
        assert skipped.json()["next_step"]["kind"] == "assign_supplier_account"
        assert skipped.json()["quota_recorded"] is False
        assert [entry.details["action"] for entry in await _ledger(factory, work["id"])] == ["created", "window_created"]

        personal = await client.post(accounts_url, headers=OPERATOR, json={**account_fields, "name": "Personal"})
        assert personal.status_code == 201, personal.text
        personal = personal.json()
        assert personal["id"] != work["id"] and personal["key"] != work["key"]
        duplicate = await client.post(accounts_url, headers=OPERATOR, json={
            **account_fields, "name": "Duplicate", "key": work["key"],
        })
        assert duplicate.status_code == 409 and duplicate.json()["detail"]["code"] == "supplier_account_key_taken"
        personal_url = f"{accounts_url}/{personal['id']}"

        async def link(url, actor_id, expected_account_id, headers=OPERATOR):
            return await client.put(f"{url}/actors/{actor_id}", headers=headers,
                                    json={"expected_account_id": expected_account_id})

        assert (await link(work_url, work_actor, None, _worker(scenario))).status_code == 403
        assert (await link(work_url, work_actor, None)).status_code == 200
        assert (await link(personal_url, personal_actor, None)).status_code == 200
        assert (await client.post(report_url, headers=_worker(scenario),
                                  json={**_measurement("99"), "account_id": personal["id"]})).status_code == 422
        for index, (account_id, used) in enumerate(((work["id"], "17"), (personal["id"], "73"))):
            report = await client.post(report_url, headers=_worker(scenario, index), json=_measurement(used))
            assert report.status_code == 200, report.text
            assert report.json()["quota_recorded"] is True and report.json()["account"]["id"] == account_id
        assert (await client.post(report_url, headers=PM, json=_measurement("99"))).json()["quota_recorded"] is False

        for url, actor_id, used in ((work_url, work_actor, 17), (personal_url, personal_actor, 73)):
            view = (await client.get(url, headers=OPERATOR)).json()
            assert Decimal(view["windows"][0]["state"]["used"]) == used
            assert [(actor["id"], actor["assignment_source"]) for actor in view["actors"]] == [(actor_id, "admin")]
            entries = await _ledger(factory, view["id"])
            assert [(entry.actor_id, entry.used_after) for entry in entries if entry.kind == "observation"] == [
                (actor_id, used)]

        moved_at = clock(hours=1)
        stale = await link(personal_url, work_actor, None)
        assert stale.status_code == 409 and stale.json()["detail"]["code"] == "supplier_actor_changed"
        assert (await link(personal_url, work_actor, work["id"])).status_code == 200
        delayed = await client.post(report_url, headers=_worker(scenario),
                                    json=_measurement("98", observed=moved_at - timedelta(seconds=1)))
        assert delayed.status_code == 200
        assert delayed.json()["reason"] == "supplier_measurement_before_assignment"
        assert delayed.json()["quota_recorded"] is False
        fresh = await client.post(report_url, headers=_worker(scenario), json=_measurement("80", observed=moved_at))
        assert fresh.json()["quota_recorded"] is True
        assert Decimal(fresh.json()["account"]["windows"][0]["state"]["used"]) == 80
        assert Decimal((await client.get(work_url, headers=OPERATOR)).json()["windows"][0]["state"]["used"]) == 17
        assert [(entry.actor_id, entry.used_after) for entry in await _ledger(factory, personal["id"])
                if entry.kind == "observation"] == [(personal_actor, 73), (work_actor, 80)]


async def test_admin_creates_an_api_account_sets_limits_and_enters_observations(delivery_store, clock, operator_key):
    factory, scenario, _ = delivery_store
    operator_id, *_ = await _store(factory, scenario)
    async with _client() as client:
        body = {"name": "OpenAI team", "provider": "openai", "kind": "api", "currency": "USD", "month_limit": "500",
                "default_run_charge": "10"}
        assert (await client.post("/api/supplier-accounts", headers=PM, json=body)).status_code == 403
        created = await client.post("/api/supplier-accounts", headers=OPERATOR, json=body)
        assert created.status_code == 201, created.text
        account = created.json()
        assert account["key"].startswith("openai-api-")
        assert (account["quota_unit"], account["revision"]) == ("cost", 1)
        month = account["windows"][0]
        assert month["key"] == "month" and Decimal(month["limit"]) == 500
        assert month["state"]["source"] == "person" and month["state"]["stale"] is True
        start, reset = month_bounds(NOW, None)
        assert datetime.fromisoformat(month["state"]["resets_at"]) == reset
        account_id = account["id"]

        stale = await client.patch(f"/api/supplier-accounts/{account_id}", headers=OPERATOR,
                                   json={"expected_revision": 7, "name": "Renamed"})
        assert stale.status_code == 409 and stale.json()["detail"]["code"] == "supplier_account_revision_conflict"
        renamed = await client.patch(f"/api/supplier-accounts/{account_id}", headers=OPERATOR,
                                     json={"expected_revision": 1, "name": "OpenAI platform", "billing_cycle_day": 15})
        assert renamed.status_code == 200, renamed.text
        assert renamed.json()["name"] == "OpenAI platform" and renamed.json()["revision"] == 2

        raised = await client.patch(f"/api/supplier-accounts/{account_id}/windows/month", headers=OPERATOR,
                                    json={"limit": "600", "reason": "Owner raised the monthly total"})
        assert Decimal(raised.json()["windows"][0]["limit"]) == 600

        observed = await client.post(f"/api/supplier-accounts/{account_id}/observations", headers=OPERATOR,
                                     json={"window_key": "month", "remaining": "450.25", "reason": "Provider console"})
        assert observed.status_code == 200, observed.text
        state = observed.json()["windows"][0]["state"]
        assert Decimal(state["used"]) == Decimal("149.75") and state["source"] == "person" and state["stale"] is False
        corrected = await client.post(f"/api/supplier-accounts/{account_id}/corrections", headers=OPERATOR,
                                      json={"window_key": "month", "amount": "-0.75", "reason": "Disputed charge"})
        assert Decimal(corrected.json()["windows"][0]["state"]["used"]) == 149
        refused = await client.post(f"/api/supplier-accounts/{account_id}/corrections", headers=OPERATOR,
                                    json={"window_key": "month", "amount": "-500", "reason": "Too much"})
        assert refused.status_code == 422

        # A planning reader without operator rights sees percentages only, never money.
        async with factory() as db:
            percent = await SupplierQuotaService(db).get_account(account_id, access="percent")
        assert percent["windows"][0]["limit"] is None and percent["windows"][0]["state"]["used"] is None
        assert percent["windows"][0]["state"]["used_percent"] == Decimal("24.833333")

    entries = await _ledger(factory, account_id)
    assert [entry.kind for entry in entries] == [
        "configuration", "configuration", "configuration", "configuration", "person_entry", "correction"]
    assert {entry.principal_id for entry in entries} == {operator_id}
    assert entries[1].details == {"action": "window_created", "window_key": "month", "limit": "500.000000"}
    assert entries[3].details["changes"]["limit"] == ["500.000000", "600.000000"]
    assert entries[3].reason == "Owner raised the monthly total"


async def test_a_passed_reset_reads_as_reset_and_the_next_write_materializes_it(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    account_id = await _subscription_account(factory, scenario.actors[:1])
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[0])
        await SupplierQuotaService(db).record_measurement(actor, SupplierQuotaMeasurement(
            **_measurement("70")))
    clock(days=4)  # past Thursday 18:00
    async with factory() as db:
        view = await SupplierQuotaService(db).get_account(account_id)
        state = view["windows"][0]["state"]
        assert state["reset_pending"] is True and state["source"] == "window_reset"
        assert Decimal(state["used"]) == 0 and Decimal(state["remaining"]) == 100
        assert datetime.fromisoformat(str(state["starts_at"])) == RESETS
        assert state["resets_at"] == RESETS + timedelta(days=7)
        # Reading wrote nothing.
        assert await db.scalar(select(func.count()).select_from(SupplierQuotaWindowState)) == 1
        corrected = await SupplierQuotaService(db).record_correction(account_id, SupplierCorrectionCreate(
            window_key="weekly", amount=Decimal("3"), reason="Run before the measurement"))
    assert Decimal(corrected["windows"][0]["state"]["used"]) == 3
    entries = await _ledger(factory, account_id)
    assert [entry.kind for entry in entries[-2:]] == ["window_reset", "correction"]
    assert entries[-2].amount == Decimal("-70.000000") and entries[-2].used_after == 0
    async with factory() as db:
        states = (await db.scalars(select(SupplierQuotaWindowState).order_by(SupplierQuotaWindowState.id))).all()
        assert [(state.used, state.resets_at) for state in states] == [
            (Decimal("70.000000"), RESETS), (Decimal("3.000000"), RESETS + timedelta(days=7))]

    # A measurement after the reset opens the next instance from the measured reset time.
    clock(days=1)
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[0])
        later = await SupplierQuotaService(db).record_measurement(actor, SupplierQuotaMeasurement(
            **_measurement("5", observed=NOW + timedelta(days=5), resets=RESETS + timedelta(days=7, hours=1))))
    state = later["account"]["windows"][0]["state"]
    assert Decimal(state["used"]) == 5 and state["resets_at"] == RESETS + timedelta(days=7, hours=1)


async def test_concurrent_updates_never_lose_a_change(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    account_id = await _subscription_account(factory, scenario.actors)

    async def measure(index, used):
        async with factory() as db:
            actor = await db.get(AgentActor, scenario.actors[index])
            return await SupplierQuotaService(db).record_measurement(actor, SupplierQuotaMeasurement(
                **_measurement(used)))

    # Two agents assigned to one account measure it at once.
    first, second = await asyncio.gather(measure(0, "20"), measure(1, "20"))
    assert first["account"]["id"] == second["account"]["id"] == account_id
    assert first["quota_recorded"] and second["quota_recorded"]

    async def correct(amount):
        async with factory() as db:
            return await SupplierQuotaService(db).record_correction(account_id, SupplierCorrectionCreate(
                window_key="weekly", amount=Decimal(amount), reason=f"Parallel correction {amount}"))

    await asyncio.gather(*(correct(amount) for amount in ("1.5", "2.25", "3", "4")))
    async with factory() as db:
        assert await db.scalar(select(func.count()).select_from(SupplierAccount)) == 1
        account = await db.get(SupplierAccount, account_id)
        state = await db.scalar(select(SupplierQuotaWindowState))
        assert state.used == Decimal("30.750000")
        corrections = (await db.scalars(select(SupplierQuotaLedgerEntry.used_after).where(
            SupplierQuotaLedgerEntry.kind == "correction").order_by(SupplierQuotaLedgerEntry.id))).all()
        # Every correction saw the previous one: the running totals are distinct and end at the sum.
        assert len(set(corrections)) == 4 and max(corrections) == Decimal("30.750000")
        linked = (await db.scalars(select(AgentActor.supplier_account_id).where(
            AgentActor.id.in_(scenario.actors)))).all()
        assert set(linked) == {account_id}
        # Two links, two measurements and four corrections after creation.
        assert account.revision == 9


async def test_unlink_merge_and_ambiguous_resolution(delivery_store, clock, operator_key):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    account_id = await _subscription_account(factory, scenario.actors[:1])
    async with _client() as client:
        measured = await client.post("/api/agent/supplier-quota/measurements", headers=_worker(scenario),
                                     json=_measurement("10"))
        assert measured.json()["account"]["id"] == account_id
        other = await client.post("/api/supplier-accounts", headers=OPERATOR, json={
            "key": "anthropic-claude-code-second", "name": "Second seat", "provider": "anthropic",
            "harness": "claude-code", "kind": "subscription"})
        assert other.status_code == 201, other.text
        other_id = other.json()["id"]
        linked = await client.put(f"/api/supplier-accounts/{other_id}/actors/{scenario.actors[1]}", headers=OPERATOR)
        assert linked.status_code == 200, linked.text
        ambiguous = (await client.get(f"/api/supplier-accounts/resolve?catalog_key={CATALOG_KEY}", headers=PM)).json()
        assert ambiguous["status"] == "ambiguous" and len(ambiguous["candidates"]) == 2

        merged = await client.post(f"/api/supplier-accounts/{account_id}/merge", headers=OPERATOR,
                                   json={"source_account_id": other_id, "reason": "One subscription"})
        assert merged.status_code == 200, merged.text
        assert sorted(actor["id"] for actor in merged.json()["actors"]) == sorted(scenario.actors)
        assert (await client.get(f"/api/supplier-accounts/{other_id}", headers=PM)).json()["state"] == "disabled"

        unlinked = await client.delete(f"/api/supplier-accounts/{account_id}/actors/{scenario.actors[0]}",
                                       headers=OPERATOR)
        assert unlinked.status_code == 200, unlinked.text
        again = await client.post("/api/agent/supplier-quota/measurements", headers=_worker(scenario),
                                  json=_measurement("12", observed=NOW + timedelta(minutes=1),
                                                    session_limited_until=(NOW + timedelta(hours=1)).isoformat()))
        assert again.status_code == 200, again.text
        assert again.json()["quota_recorded"] is False and again.json()["reason"] == "supplier_account_unlinked"
        assert again.json()["session_limited_until"] is not None
        resolved = (await client.get(f"/api/supplier-accounts/resolve?actor_id={scenario.actors[0]}",
                                     headers=PM)).json()
        assert (resolved["status"], resolved["reason"]) == ("none", "supplier_account_unlinked")
        assert resolved["session_limited_until"] is not None


async def test_an_admin_confirms_an_automatic_assignment_in_place(delivery_store, clock, operator_key):
    factory, scenario, _ = delivery_store
    principal_id, *_ = await _store(factory, scenario)
    actor_id = scenario.actors[0]
    account_id = await _subscription_account(factory, [actor_id])
    async with factory() as db:
        actor = await db.get(AgentActor, actor_id)
        actor.supplier_account_assignment_source = "automatic"
        actor.supplier_account_assigned_at = None
        await db.commit()
        await SupplierQuotaService(db).record_measurement(actor, SupplierQuotaMeasurement(**_measurement("31")))
    before = [entry.id for entry in await _ledger(factory, account_id)]
    async with _client() as client:
        response = await client.put(f"/api/supplier-accounts/{account_id}/actors/{actor_id}",
                                    headers=OPERATOR, json={"expected_account_id": account_id})
        assert response.status_code == 200, response.text
        account = response.json()
        assert account["actors"][0]["assignment_source"] == "admin"
        assert Decimal(account["windows"][0]["state"]["used"]) == 31
    after = await _ledger(factory, account_id)
    assert [entry.id for entry in after[:-1]] == before
    assert after[-1].principal_id == principal_id
    assert after[-1].details == {
        "action": "actor_link_confirmed", "actor_id": actor_id, "previous_assignment_source": "automatic",
    }


async def test_measurement_validation_and_refusals(delivery_store, clock):
    factory, scenario, _ = delivery_store
    _, _, entry_id, local_id = await _store(factory, scenario)
    no_harness = _measurement("1")
    no_harness.pop("harness")
    for body, code in ((_measurement("1", resets=NOW), "supplier_window_reset_invalid"),
                       (_measurement("1", observed=NOW + timedelta(hours=1)), "supplier_measurement_in_future"),
                       (no_harness, "supplier_harness_unknown")):
        async with factory() as db:
            actor = await db.get(AgentActor, scenario.actors[0])
            with pytest.raises(SupplierQuotaError) as refused:
                await SupplierQuotaService(db).record_measurement(actor, SupplierQuotaMeasurement(**body))
            assert refused.value.code == code
    with pytest.raises(ValueError, match="once per measurement"):
        SupplierQuotaMeasurement(windows=[_measurement("1")["windows"][0]] * 2, observed_at=NOW)
    with pytest.raises(ValueError):
        SupplierQuotaMeasurement(**_measurement("101"))
    with pytest.raises(ValueError, match="API account needs"):
        SupplierAccountCreate(name="API", provider="openai", kind="api")

    # A local model gets no account and stays day-based.
    async with factory() as db:
        binding = await db.scalar(select(AgentModelBinding).where(AgentModelBinding.actor_id == scenario.actors[0]))
        binding.model_catalog_id = local_id
        await db.commit()
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[0])
        result = await SupplierQuotaService(db).record_measurement(actor, SupplierQuotaMeasurement(**_measurement("1")))
        assert (result["quota_recorded"], result["reason"], result["account"]) == (False, "local_model", None)
        assert await db.scalar(select(func.count()).select_from(SupplierAccount)) == 0

    # Ledger entries are append-only.
    await _subscription_account(factory, scenario.actors[1:])
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[1])
        await SupplierQuotaService(db).record_measurement(actor, SupplierQuotaMeasurement(**_measurement("9")))
    async with factory() as db:
        entry = await db.scalar(select(SupplierQuotaLedgerEntry).limit(1))
        entry.reason = "rewritten"
        with pytest.raises(ValueError, match="append-only"):
            await db.flush()


def test_month_bounds_follow_the_billing_day():
    at = datetime.fromisoformat("2026-01-10T00:00:00+00:00")
    assert month_bounds(at, None) == (datetime.fromisoformat("2026-01-01T00:00:00+00:00"),
                                      datetime.fromisoformat("2026-02-01T00:00:00+00:00"))
    assert month_bounds(at, 15) == (datetime.fromisoformat("2025-12-15T00:00:00+00:00"),
                                    datetime.fromisoformat("2026-01-15T00:00:00+00:00"))


MIGRATION = importlib.import_module("app.migrations.versions.20261206_0052_supplier_accounts")


@pytest.mark.parametrize(
    "dialect",
    [
        pytest.param("sqlite", marks=pytest.mark.sqlite),
        pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network]),
    ],
)
def test_supplier_account_migration_applies_and_downgrades(dialect, request, tmp_path, configure_database):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_supplier_accounts.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    tables = {"supplier_accounts", "supplier_quota_windows", "supplier_quota_window_states", "supplier_quota_ledger"}
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, MIGRATION.down_revision)
            previous_actors = sa.table("agent_actors", sa.column("id"), sa.column("name"), sa.column("display_name"),
                                       sa.column("role"), sa.column("api_key_hash"), sa.column("scopes"),
                                       sa.column("enabled"), sa.column("lifecycle_state"), sa.column("work_policy"),
                                       sa.column("max_parallel_work"), sa.column("queue_revision"),
                                       sa.column("created_at"))
            db.execute(previous_actors.insert().values(
                name="existing-worker", display_name="Worker", role="worker", api_key_hash="0" * 64, scopes="[]",
                enabled=True, lifecycle_state="active", work_policy="assigned_only", max_parallel_work=1,
                queue_revision=1, created_at=NOW))
            actor = db.scalar(select(previous_actors.c.id).where(previous_actors.c.name == "existing-worker"))
            db.commit()
            command.upgrade(config, MIGRATION.revision)
            schema = inspect(db)
            assert tables <= set(schema.get_table_names())
            columns = {column["name"] for column in schema.get_columns("agent_actors")}
            assert {"supplier_account_id", "supplier_account_opt_out", "session_limited_until"} <= columns
            actors = AgentActor.__table__
            assert db.execute(select(actors.c.supplier_account_id, actors.c.supplier_account_opt_out,
                                     actors.c.session_limited_until).where(actors.c.id == actor)).one() == (
                None, False, None)
            command.downgrade(config, MIGRATION.down_revision)
            assert not tables & set(inspect(db).get_table_names())
            command.upgrade(config, MIGRATION.revision)
            db.execute(SupplierAccount.__table__.insert().values(
                key="anthropic-claude-code-subscription", name="Claude", provider="anthropic", harness="claude-code",
                kind="subscription", quota_unit="percent", created_by="auto", revision=1,
                created_at=NOW, updated_at=NOW))
            db.commit()
            with pytest.raises(RuntimeError, match="discard supplier accounts"):
                command.downgrade(config, MIGRATION.down_revision)
            db.rollback()
    finally:
        engine.dispose()


@pytest.mark.parametrize("dialect", [
    pytest.param("sqlite", marks=pytest.mark.sqlite),
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.allow_network]),
])
def test_assignment_migration_recovers_current_link_origin(dialect, request, tmp_path, configure_database):
    revision = "20261211_0065"
    previous_revision = "20261210_0064"
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_supplier_assignment.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, previous_revision)
            actors = sa.Table("agent_actors", sa.MetaData(), autoload_with=db)
            accounts = SupplierAccount.__table__
            for account_id in (1, 2):
                db.execute(accounts.insert().values(id=account_id, key=f"subscription-{account_id}",
                    name=f"Claude {account_id}", provider="anthropic", harness="claude-code",
                    kind="subscription", quota_unit="percent", created_by="auto"))
            for actor_id in range(1, 5):
                db.execute(actors.insert().values(
                    id=actor_id, name=f"worker-{actor_id}", display_name=f"Worker {actor_id}",
                    role="worker", api_key_hash=str(actor_id) * 64, scopes="[]", enabled=True,
                    lifecycle_state="active", work_policy="assigned_only", max_parallel_work=1,
                    queue_revision=1, created_at=NOW, supplier_account_id=2 if actor_id == 3 else 1))
            ledger = SupplierQuotaLedgerEntry.__table__
            events = (
                (1, 1, {"action": "actor_linked", "automatic": True}),
                (1, 2, {"action": "actor_linked", "automatic": True}),
                (1, 2, {"action": "actor_linked"}),
                (1, 3, {"action": "actor_linked", "automatic": True}),
                (2, None, {"action": "merged_from", "actor_ids": [3]}),
            )
            for index, (account_id, actor_id, details) in enumerate(events):
                db.execute(ledger.insert().values(account_id=account_id, actor_id=actor_id, kind="configuration",
                                                  amount=Decimal("0"), source_ref=f"account-assignment:{index}",
                                                  details=details))
            db.commit()

            command.upgrade(config, revision)
            updated = AgentActor.__table__.c
            assert db.execute(select(updated.id, updated.supplier_account_id, updated.supplier_account_assignment_source,
                                     updated.supplier_account_assigned_at).order_by(updated.id)).all() == [
                (1, 1, "automatic", None), (2, 1, "admin", None), (3, 2, "admin", None), (4, 1, None, None),
            ]
            assert db.scalar(select(func.count()).select_from(ledger)) == 5
            db.rollback()
            command.downgrade(config, previous_revision)
            assert db.execute(select(actors.c.supplier_account_id).order_by(actors.c.id)).scalars().all() == [1, 1, 2, 1]
            assert db.scalar(select(func.count()).select_from(ledger)) == 5
    finally:
        engine.dispose()


async def test_planning_readers_see_percentages_only(delivery_store, clock):
    from app.authority import Authority, AuthorityError
    from app.services.supplier_quota_service import read_access

    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    async with factory() as db:
        created = await SupplierQuotaService(db).create_account(SupplierAccountCreate(
            name="OpenAI team", provider="openai", kind="api", currency="USD", month_limit=Decimal("500"),
            default_run_charge=Decimal("10")))
    member = Authority(41, "human", workspace_role="member")
    project_reader = Authority(42, "human", projects={scenario.projects[0]: "viewer"})
    for authority in (member, project_reader):
        access = read_access(authority)
        assert access == "percent"
        async with factory() as db:
            view = await SupplierQuotaService(db).get_account(created["id"], access=access)
            listed = await SupplierQuotaService(db).list_accounts(access=access)
            month = view["windows"][0]
            assert view["amounts_visible"] is False and view["default_run_charge"] is None
            assert month["limit"] is None
            assert {month["state"][key] for key in ("used", "estimated", "reserved", "remaining")} == {None}
            assert month["state"]["used_percent"] == 0 and month["state"]["remaining_percent"] == 100
            assert listed[0]["windows"][0]["limit"] is None
            with pytest.raises(AuthorityError) as refused:
                await SupplierQuotaService(db).ledger(created["id"], access=access)
            assert refused.value.code == "ledger_read_not_permitted"
    for outsider in (Authority(43, "human"), Authority(44, "human", projects={scenario.projects[0]: None})):
        with pytest.raises(AuthorityError):
            read_access(outsider)
    with pytest.raises(AuthorityError) as worker:
        read_access(Authority(45, "agent", actor_id=scenario.actors[0], scopes=frozenset({"work:execute"})))
    assert worker.value.code == "agent_scope_required"


async def test_a_measurement_in_flight_rechecks_the_link_and_state_under_the_lock(delivery_store, clock):
    from app.schemas.supplier_quota import SupplierAccountUpdate, SupplierActorLink

    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    account_id = await _subscription_account(factory, scenario.actors)
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[0])
        await SupplierQuotaService(db).record_measurement(actor, SupplierQuotaMeasurement(**_measurement("10")))
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[1])
        await SupplierQuotaService(db).record_measurement(actor, SupplierQuotaMeasurement(**_measurement("10")))

    async def measure_with_stale_actor(index, change):
        async with factory() as db:
            # The actor was read before the change commits, as an in-flight request would have it.
            stale = await db.get(AgentActor, scenario.actors[index])
            assert stale.supplier_account_id == account_id
            await db.commit()
            async with factory() as other:
                await change(SupplierQuotaService(other))
            return await SupplierQuotaService(db).record_measurement(stale, SupplierQuotaMeasurement(
                **_measurement("30", observed=NOW + timedelta(minutes=5))))

    unlinked = await measure_with_stale_actor(
        0, lambda service: service.unlink_actor(account_id, scenario.actors[0], SupplierActorLink()))
    assert (unlinked["quota_recorded"], unlinked["reason"]) == (False, "supplier_account_unlinked")

    async def disable(service):
        current = await service.get_account(account_id)
        await service.update_account(account_id, SupplierAccountUpdate(expected_revision=current["revision"],
                                                                       state="disabled"))

    disabled = await measure_with_stale_actor(1, disable)
    assert (disabled["quota_recorded"], disabled["reason"]) == (False, "supplier_account_disabled")
    async with factory() as db:
        state = await db.scalar(select(SupplierQuotaWindowState))
        assert state.used == Decimal("10.000000")


async def test_window_keys_and_session_limits_are_bounded(delivery_store, clock):
    from app.schemas.supplier_quota import SupplierWindowUpdate

    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    account_id = await _subscription_account(factory, scenario.actors[:1])
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[0])
        with pytest.raises(SupplierQuotaError) as refused:
            await SupplierQuotaService(db).record_measurement(actor, SupplierQuotaMeasurement(**_measurement(
                "1", session_limited_until=(NOW + timedelta(days=7, minutes=1)).isoformat())))
        assert refused.value.code == "supplier_session_limit_invalid"
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[0])
        await SupplierQuotaService(db).record_measurement(actor, SupplierQuotaMeasurement(**_measurement(
            "1", session_limited_until=(NOW + timedelta(days=7)).isoformat())))
    async with factory() as db:
        for index in range(9):
            await SupplierQuotaService(db).update_window(account_id, f"weekly-{index}", SupplierWindowUpdate())
        with pytest.raises(SupplierQuotaError) as full:
            await SupplierQuotaService(db).update_window(account_id, "weekly-extra", SupplierWindowUpdate())
        assert full.value.code == "supplier_window_limit_reached"
    body = _measurement("2", observed=NOW + timedelta(minutes=1))
    body["windows"].append({"key": "weekly-new", "used_percent": "1", "resets_at": RESETS.isoformat()})
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[0])
        with pytest.raises(SupplierQuotaError) as measured:
            await SupplierQuotaService(db).record_measurement(actor, SupplierQuotaMeasurement(**body))
        assert measured.value.code == "supplier_window_limit_reached"
    async with factory() as db:
        assert await db.scalar(select(func.count()).select_from(SupplierQuotaWindow)) == 10


# ---------------------------------------------------------------- who may write supplier accounts

def _supplier_writes(account_id, actor_id):
    """Every supplier account write, with a body the route accepts; the refusals come before the body matters."""
    url = f"/api/supplier-accounts/{account_id}"
    return [
        ("POST", "/api/supplier-accounts", {"json": {"name": "Second", "key": "openai-second", "provider": "openai",
                                                     "kind": "api", "currency": "USD", "month_limit": "50",
                                                     "default_run_charge": "5"}}),
        ("PATCH", url, {"json": {"expected_revision": 1, "name": "Renamed"}}),
        ("PATCH", f"{url}/windows/month", {"json": {"limit": "600", "reason": "Budget approved"}}),
        ("POST", f"{url}/observations", {"json": {"window_key": "month", "remaining": "450", "reason": "Console"}}),
        ("POST", f"{url}/corrections", {"json": {"window_key": "month", "amount": "1", "reason": "Late charge"}}),
        ("PUT", f"{url}/actors/{actor_id}", {"json": {}}),
        ("DELETE", f"{url}/actors/{actor_id}", {}),
        ("PUT", f"{url}/allocations/{actor_id}", {"json": {"amount": "10", "reason": "Build share"}}),
        ("DELETE", f"{url}/allocations/{actor_id}", {"params": {"reason": "Moved"}}),
        ("POST", f"{url}/merge", {"json": {"source_account_id": account_id + 1000}}),
        ("PUT", f"{url}/models/{CATALOG_KEY}", {"json": {"person_weight": "2"}}),
    ]


def _confirmed_write(method, path):
    """Cost limit, quota window and allocation writes ask a session for a fresh confirmation."""
    return method in {"PATCH", "PUT", "DELETE"} and ("/windows/" in path or "/allocations/" in path)


async def _linked_api_account(factory, actor_id):
    """An API account with a month total and one linked agent, made by an internal call."""
    async with factory() as db:
        created = await SupplierQuotaService(db).create_account(SupplierAccountCreate(
            name="OpenAI team", provider="openai", kind="api", currency="USD", month_limit=Decimal("500"),
            default_run_charge=Decimal("10")))
    async with factory() as db:
        await SupplierQuotaService(db).link_actor(created["id"], actor_id, SupplierActorLink())
    return created["id"]


def _code(response):
    return response.status_code, response.json()["detail"]["code"] if response.status_code >= 400 else None


async def test_a_trusted_local_browser_writes_supplier_accounts_only_after_a_local_admin_code(local_store, monkeypatch):
    from app.services import admin_elevation

    factory, scenario, _ = local_store
    actor_id = scenario.actors[0]
    account_id = await _linked_api_account(factory, actor_id)
    elevation_now = {"now": datetime.now(NOW.tzinfo)}
    # real clock: admin elevation expires by the real time
    monkeypatch.setattr(admin_elevation, "utc_now", lambda: elevation_now["now"])
    url = f"/api/supplier-accounts/{account_id}"
    async with session_client(LOCAL_TOKEN) as browser:
        # Reading stays as it was.
        assert (await browser.get(url)).status_code == 200
        for method, path, kwargs in _supplier_writes(account_id, actor_id):
            result = await browser.request(method, path, **kwargs)
            if _confirmed_write(method, path):
                assert step_up_refused(result), (method, path, result.text)
                assert result.json()["detail"]["local_confirm_url"] == "/api/auth/local-admin/confirm"
            else:
                assert _code(result) == (403, "operator_required"), (method, path, result.text)
        monkeypatch.setenv("WORKCHORD_ADMIN_STEP_UP_ENABLED", "false")
        get_settings.cache_clear()
        for method, path, kwargs in _supplier_writes(account_id, actor_id):
            result = await browser.request(method, path, **kwargs)
            assert _code(result) == (403, "operator_required"), (method, path, result.text)
        monkeypatch.delenv("WORKCHORD_ADMIN_STEP_UP_ENABLED")
        get_settings.cache_clear()

        confirmed = await browser.post("/api/auth/local-admin/confirm", json={"code": await mint(factory)})
        assert confirmed.status_code == 200, confirmed.text
        signed = {"X-CSRF-Token": confirmed.json()["csrf_token"], "Origin": "https://test"}
        # A confirmed session still sends its CSRF token with an admin write.
        revision = (await browser.get(url)).json()["revision"]
        unsigned = await browser.patch(url, json={"expected_revision": revision, "name": "Renamed"})
        assert _code(unsigned) == (403, "request_integrity_required")
        assert unsigned.json()["detail"]["reason"] == "csrf_missing"
        unsigned = await browser.put(f"{url}/allocations/{actor_id}", json={"amount": "10", "reason": "Build share"})
        assert _code(unsigned) == (403, "request_integrity_required")
        assert unsigned.json()["detail"]["reason"] == "csrf_missing"
        # With its token but from an origin the server does not allow, the refusal names that origin.
        foreign = {**signed, "Origin": "https://elsewhere.example"}
        for refused in (await browser.patch(url, headers=foreign, json={"expected_revision": revision, "name": "Renamed"}),
                        await browser.put(f"{url}/allocations/{actor_id}", headers=foreign,
                                          json={"amount": "10", "reason": "Build share"})):
            assert _code(refused) == (403, "request_integrity_required")
            detail = refused.json()["detail"]
            assert (detail["reason"], detail["origin"]) == ("origin_not_allowed", "https://elsewhere.example")
            assert signed["X-CSRF-Token"] not in refused.text

        renamed = await browser.patch(url, headers=signed, json={"expected_revision": revision, "name": "Renamed"})
        assert renamed.status_code == 200, renamed.text
        raised = await browser.patch(f"{url}/windows/month", headers=signed,
                                     json={"limit": "600", "reason": "Budget approved"})
        assert raised.status_code == 200, raised.text
        shared = await browser.put(f"{url}/allocations/{actor_id}", headers=signed,
                                   json={"amount": "60", "reason": "Build share"})
        assert shared.status_code == 200, shared.text
        observed = await browser.post(f"{url}/observations", headers=signed,
                                      json={"window_key": "month", "remaining": "450", "reason": "Console"})
        assert observed.status_code == 200, observed.text

        # After the confirmation lifetime the session stays admin, but limits and allocations need a new code.
        elevation_now["now"] += timedelta(seconds=get_settings().auth_step_up_seconds + 1)
        revision = (await browser.get(url)).json()["revision"]
        assert (await browser.patch(url, headers=signed,
                                    json={"expected_revision": revision, "name": "Renamed again"})).status_code == 200
        for method, path, kwargs in ((m, p, k) for m, p, k in _supplier_writes(account_id, actor_id)
                                     if _confirmed_write(m, p)):
            assert step_up_refused(await browser.request(method, path, headers=signed, **kwargs)), (method, path)

    async with key_client() as key:
        # The admin key is not a session and is never asked to confirm.
        assert (await key.put(f"{url}/allocations/{actor_id}", json={"amount": "40"})).status_code == 200
        assert (await key.patch(f"{url}/windows/month", json={"limit": "700", "reason": "Budget approved"})).status_code == 200
        assert (await key.delete(f"{url}/allocations/{actor_id}", params={"reason": "Moved"})).status_code == 200
        created = await key.post("/api/supplier-accounts", json=_supplier_writes(account_id, actor_id)[0][2]["json"])
        assert created.status_code == 201, created.text


async def test_a_signed_in_admin_confirms_supplier_limit_and_allocation_changes(managed_store, provider, monkeypatch):
    from app.services import admin_elevation

    factory, scenario, tokens, ids = managed_store
    actor_id = scenario.actors[0]
    account_id = await _linked_api_account(factory, actor_id)
    elevation_now = {"now": datetime.now(NOW.tzinfo)}
    # real clock: admin elevation expires by the real time
    monkeypatch.setattr(admin_elevation, "utc_now", lambda: elevation_now["now"])
    await set_role(factory, ids[0], "operator")
    await set_role(factory, ids[1], "member")
    url = f"/api/supplier-accounts/{account_id}"
    confirmed_writes = [(m, p, k) for m, p, k in _supplier_writes(account_id, actor_id) if _confirmed_write(m, p)]
    async with session_client(tokens[1], csrf="csrf-1") as member:
        # A person without admin authority is refused as before, never asked to confirm.
        for method, path, kwargs in _supplier_writes(account_id, actor_id):
            result = await member.request(method, path, **kwargs)
            assert _code(result) == (403, "operator_required"), (method, path, result.text)
    async with session_client(tokens[0], csrf="csrf-0") as admin:
        revision = (await admin.get(url)).json()["revision"]
        # Account work that sets no limit needs no confirmation.
        assert (await admin.patch(url, json={"expected_revision": revision, "name": "Renamed"})).status_code == 200
        for method, path, kwargs in confirmed_writes:
            result = await admin.request(method, path, **kwargs)
            assert step_up_refused(result) and "elevate_url" in result.json()["detail"], (method, path, result.text)
        assert (await elevate(admin, provider)).status_code == 303
        raised = await admin.patch(f"{url}/windows/month", json={"limit": "600", "reason": "Budget approved"})
        assert raised.status_code == 200, raised.text
        assert (await admin.put(f"{url}/allocations/{actor_id}", json={"amount": "60", "reason": "Build share"})).status_code == 200
        assert (await admin.delete(f"{url}/allocations/{actor_id}", params={"reason": "Moved"})).status_code == 200
        elevation_now["now"] += timedelta(seconds=get_settings().auth_step_up_seconds + 1)
        for method, path, kwargs in confirmed_writes:
            assert step_up_refused(await admin.request(method, path, **kwargs)), (method, path)
    async with key_client() as key:
        assert (await key.put(f"{url}/allocations/{actor_id}", json={"amount": "40", "reason": "Build share"})).status_code == 200


async def test_session_limit_ordering_is_per_actor_and_includes_session_only_reports(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    await _subscription_account(factory, scenario.actors[:2])
    clock(hours=2)
    async with factory() as db:
        service = SupplierQuotaService(db)
        actor = await db.get(AgentActor, scenario.actors[0])
        other = await db.get(AgentActor, scenario.actors[1])

        async def send(who, stamp, *, used=None, until=None):
            data = _measurement(used, observed=stamp) if used is not None else {"observed_at": stamp}
            data["session_limited_until"] = until
            result = await service.record_measurement(who, SupplierQuotaMeasurement(**data))
            return result["session_limited_until"]

        first = NOW + timedelta(minutes=10)
        stop = NOW + timedelta(hours=4)
        assert await send(actor, NOW, used=22) is None
        assert await send(actor, first, used=24, until=stop) == stop
        assert await send(actor, NOW, used=22) == stop
        assert await send(actor, first, used=24) == stop
        assert await send(actor, NOW + timedelta(minutes=2)) == stop
        # The account already has a newer meter reading. This other actor's session is independent.
        assert await send(other, NOW + timedelta(minutes=7), used=23, until=stop) == stop
        assert await send(actor, NOW + timedelta(hours=1)) is None
        assert await send(actor, first, used=24, until=stop) is None
