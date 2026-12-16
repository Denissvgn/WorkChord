"""Reviewed quota coverage and source stability across activation, dispatch and settlement."""

import asyncio
from datetime import timedelta
from decimal import Decimal

import pytest
import sqlalchemy as sa
from alembic import command
from sqlalchemy import select

from app.commands import PlanningConflict, command_transaction
from app.models.agent import AgentActor, AgentModelBinding, AgentRun, TaskEvent
from app.models.supplier_quota import SupplierAccount, SupplierRunCharge
from app.schemas.agent import AgentActorCreate, AgentActorUpdate
from app.schemas.supplier_quota import AgentQuotaRepair, SupplierAccountUpdate, SupplierActorLink
from app.services.agent_service import AgentService
from app.services.agent_work_service import AgentWorkService
from app.services.quota_coverage import QuotaCoverageService, require_coverage, resolve_coverage
from app.services.supplier_limit_service import SupplierLimitService
from app.services.supplier_quota_service import SupplierQuotaService
from app.services.supplier_run_service import SupplierRunService
from app.services.upgrade_service import alembic_config
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_supplier_quota import (
    OPERATOR, PM, _client, _store, _subscription_account, operator_key,  # noqa: F401
)
from tests.test_supplier_run_charges import (
    NOW, _api_account, _grant, _report, _report_usage, clock,  # noqa: F401
)


async def test_dispatch_quota_refresh_keeps_the_selected_catalog_loaded(delivery_store):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    worker = scenario.actors[0]
    await _subscription_account(factory, [worker])
    async with factory() as db:
        binding = await db.scalar(select(AgentModelBinding).where(AgentModelBinding.actor_id == worker))
        await db.refresh(binding, ["model_catalog"])
        catalog_id = binding.model_catalog.id
        await SupplierLimitService(db).require_dispatchable(await db.get(AgentActor, worker), binding_id=binding.id)
        assert "model_catalog" not in sa.inspect(binding).unloaded
        assert binding.model_catalog.id == catalog_id


async def test_report_and_versioned_admin_repair(delivery_store, operator_key):
    factory, scenario, _ = delivery_store
    _, pm, _, local = await _store(factory, scenario)
    worker = scenario.actors[0]
    async with factory() as db:
        db.add(AgentModelBinding(actor_id=worker, model_catalog_id=local))
        await db.commit()
        actors = set(await db.scalars(select(AgentActor.id)))
    account = await _subscription_account(factory, [])
    url = "/api/supplier-accounts/coverage"
    async with _client() as client:
        assert (await client.get(url, headers=PM)).status_code == 403
        rows = (await client.get(url, headers=OPERATOR)).json()
        assert rows == (await client.get(url, headers=OPERATOR)).json()
        assert {row["actor_id"] for row in rows} == actors
        assert next(row for row in rows if row["actor_id"] == pm)["reason"] == "supplier_account_not_set"
        current = next(row for row in rows if row["actor_id"] == worker)
        assert [item["reason"] for item in current["bindings"]] == [
            "supplier_account_not_set", "quota_local_approval_required"]
        body = {"account_id": account, "free_local": True, "reason": "Approve two runtimes",
                "expected_revision": current["revision"]}
        url += f"/{worker}"
        assert (await client.put(url, headers=PM, json=body)).status_code == 403
        changed = await client.put(url, headers=OPERATOR, json=body)
        assert changed.status_code == 200, changed.text
        assert [item["mode"] for item in changed.json()["bindings"]] == ["subscription", "free_local"]
        binding = changed.json()["bindings"][0]
        assert binding["configured_model_alias"] == "claude-opus-5-5"
        assert binding["effort"] == "high"
        assert binding["catalog_key"] != binding["configured_model_alias"]
        stale = await client.put(url, headers=OPERATOR, json=body)
        assert stale.status_code == 409 and stale.json()["detail"]["code"] == "quota_coverage_changed"
    async with factory() as db:
        assert len((await db.scalars(select(TaskEvent).where(TaskEvent.event_type == "agent.quota_changed"))).all()) == 1
        with pytest.raises(PlanningConflict) as exc:
            await SupplierQuotaService(db).unlink_actor(account, worker, SupplierActorLink())
        assert exc.value.code == "quota_replacement_required"
        rev = (await db.get(SupplierAccount, account)).revision
        with pytest.raises(PlanningConflict):
            await SupplierQuotaService(db).update_account(account, SupplierAccountUpdate(
                state="disabled", expected_revision=rev))


async def test_mixed_local_run_has_no_supplier_charge_after_report_or_relink(delivery_store, clock):
    factory, scenario, _ = delivery_store
    _, _, _, local = await _store(factory, scenario)
    await _grant(factory, scenario)
    worker = scenario.actors[0]
    account = await _api_account(factory, [worker])
    async with factory() as db:
        binding = AgentModelBinding(actor_id=worker, model_catalog_id=local)
        db.add(binding)
        await db.commit()
        service = QuotaCoverageService(db)
        row, = await service.report(worker)
        assert [item["mode"] for item in row["bindings"]] == ["api", "api"]
        row = await service.repair(worker, AgentQuotaRepair(account_id=account, free_local=True,
                                   reason="Allow local", expected_revision=row["revision"]))
        remote = row["bindings"][0]["binding_id"]
        async with command_transaction(db):
            for key, model, mode in (("planned", binding.id, "free_local"), ("active", remote, "api")):
                run = AgentRun(actor_id=worker, model_binding_id=model, model_binding_revision=1, started_at=NOW,
                               task_id=scenario.tasks[key])
                db.add(run)
                await SupplierRunService(db).on_run_started(run)
                await SupplierRunService(db).on_run_started(run)
                assert run.quota_mode == mode
                if mode == "free_local":
                    local_run = run.id
                run.ended_at, run.status = NOW + timedelta(minutes=5), "succeeded"
        row, = await service.report(worker)
        assert (row["local_runs"], row["local_seconds"]) == (1, 300)
    clock(minutes=5)
    await _subscription_account(factory, [worker])
    receipt = await _report_usage(factory, worker, local_run, _report(
        NOW, clock.now(), reported_cost=Decimal(4), currency="USD"))
    assert receipt.sequence == 1
    async with factory() as db:
        charge, = (await db.scalars(select(SupplierRunCharge))).all()
        assert charge.run_id != local_run and charge.account_id == account
        assert (await db.get(AgentRun, local_run)).quota_mode == "free_local"


async def test_activation_for_each_role_and_source(delivery_store, monkeypatch):
    from app.services import operating_teams

    async def required(_db):
        return True

    monkeypatch.setattr(operating_teams, "teams_required", required)
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    api = await _api_account(factory, [])
    subscription = await _subscription_account(factory, [])
    admin = AgentActor(id=0, scopes='["admin"]')
    async with factory() as db:
        for role in ("pm", "verifier", "worker"):
            with pytest.raises(PlanningConflict):
                await AgentService(db).create_actor(AgentActorCreate(name=role, display_name=role, role=role))
            assert not await db.scalar(select(AgentActor.id).where(AgentActor.name == role))
            actor, _, _ = await AgentService(db).create_actor(
                AgentActorCreate(name=role, display_name=role, role=role, enabled=False))
            with pytest.raises(PlanningConflict):
                await AgentWorkService(db).update_actor(admin, actor.id, AgentActorUpdate(enabled=True))
            for kind, account_id in (("api", api), ("subscription", subscription), ("free_local", None)):
                actor, _, _ = await AgentService(db).create_actor(AgentActorCreate(
                    name=f"{role}-{kind}", display_name=role, role=role,
                    quota={"account_id": account_id, "free_local": account_id is None}))
                assert (await resolve_coverage(db, actor.id)).mode == kind
        with pytest.raises(PlanningConflict):
            await AgentService(db).create_actor(AgentActorCreate(
                name="wrong-local", display_name="Local", quota={"free_local": True},
                model_binding={"model_catalog_key": "anthropic.claude-opus-5-5.high"}))


async def test_racing_unlink_cannot_leave_untracked_work(delivery_store, clock):
    factory, scenario, _ = delivery_store
    await _store(factory, scenario)
    worker = scenario.actors[0]
    account = await _subscription_account(factory, [worker])
    async with factory() as db:
        service = QuotaCoverageService(db)
        review, = await service.report(worker)
        await service.repair(worker, AgentQuotaRepair(account_id=account, free_local=False,
                             reason="Confirm supplier", expected_revision=review["revision"]))

    async def start():
        async with factory() as db, command_transaction(db):
            actor = await db.get(AgentActor, worker)
            await SupplierLimitService(db).require_dispatchable(actor)
            run = AgentRun(actor_id=worker, started_at=NOW, task_id=scenario.tasks["planned"])
            db.add(run)
            await SupplierRunService(db).on_run_started(run)
            return run.id

    async def unlink():
        async with factory() as db:
            with pytest.raises(PlanningConflict):
                await SupplierQuotaService(db).unlink_actor(account, worker, SupplierActorLink())

    run_id, _ = await asyncio.wait_for(asyncio.gather(start(), unlink()), timeout=30)
    async with factory() as db:
        assert (await require_coverage(db, worker)).account_id == account
        assert await db.scalar(select(SupplierRunCharge.account_id).where(SupplierRunCharge.run_id == run_id)) == account


@pytest.mark.parametrize("dialect", [
    pytest.param("sqlite", marks=pytest.mark.sqlite),
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.allow_network]),
])
def test_migration_repeats_without_guessing_or_duplicating(dialect, request, tmp_path, configure_database):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_quota_coverage.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = sa.create_engine(url)
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, "20261212_0068")
            actors = sa.Table("agent_actors", sa.MetaData(), autoload_with=db)
            runs = sa.Table("agent_runs", sa.MetaData(), autoload_with=db)
            db.execute(SupplierAccount.__table__.insert().values(
                key="subscription", name="Subscription", provider="other", kind="subscription",
                quota_unit="percent", created_by="person", id=1))
            for key in (1, 2):
                db.execute(actors.insert().values(
                    id=key, name=f"worker-{key}", display_name="Worker", role="worker", api_key_hash=str(key) * 64,
                    scopes="[]", enabled=True, lifecycle_state="active", work_policy="assigned_only",
                    max_parallel_work=1, queue_revision=1, created_at=NOW, supplier_account_id=1 if key == 1 else None))
                db.execute(runs.insert().values(id=key, actor_id=key, started_at=NOW, status="succeeded",
                                              artifact_links="[]", run_metadata="{}"))
            db.execute(SupplierRunCharge.__table__.insert().values(
                account_id=1, actor_id=1, run_id=1, run_identity="a" * 64, run_started_at=NOW,
                expected_amount=Decimal(1), estimate_open=True, booked_total=Decimal(0), details={}, revision=1))
            db.commit()
            for _ in range(2):
                command.upgrade(config, "20261212_0069")
                assert db.execute(select(AgentActor.supplier_account_id, AgentActor.quota_free_local)
                                  .order_by(AgentActor.id)).all() == [(1, False), (None, False)]
                assert db.scalars(select(AgentRun.quota_mode).order_by(AgentRun.id)).all() == ["subscription", None]
                assert db.scalars(select(SupplierRunCharge.run_identity)).all() == ["a" * 64]
                db.commit()
                command.downgrade(config, "20261212_0068")
    finally:
        engine.dispose()
