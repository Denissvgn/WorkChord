"""Contract and service coverage for portable agent-team setup."""

from __future__ import annotations

from collections.abc import AsyncIterator
from copy import deepcopy
import json
from pathlib import Path
from typing import Any

import httpx
import pytest
import pytest_asyncio
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import mcp_agent_tools
from app.commands import command_transaction
from app.config import get_settings
from app.database import get_db
from app.main import app as main_app
from app.mcp_server import mcp
from app.models.agent import (
    AgentActor,
    AgentModelCatalogEntry,
    AgentModelBinding,
    AgentTeamTopology,
    AgentTeamTopologyMember,
)
from app.routers.agent import get_agent_team_setup_service
from app.schemas.agent_planning import AgentPlanningCommandContext
from app.schemas.agent_team_setup import (
    MAX_AGENT_TEAM_MANIFEST_BYTES,
    AgentTeamApplyRequest,
    AgentTeamConnectApplyRequest,
    AgentTeamConnectPlanRequest,
    AgentTeamCurrentMember,
    AgentTeamCurrentSnapshot,
    AgentTeamManifestRequest,
    AgentTeamMaster,
    AgentTeamPlanRequest,
    AgentTeamReconciliationClass,
    AgentTeamRename,
    AgentTeamRuntimeAcknowledgement,
    ManifestRuleError,
    parse_agent_team_master,
    reconcile_agent_team_master,
)
from app.services.agent_service import AgentService, hash_api_key
from app.services.agent_team_setup_service import (
    AgentTeamSetupConflictError,
    AgentTeamSetupService,
)
from app.services.agent_team_setup_service import _digest as agent_team_setup_digest
from app.utils.time import utc_now
from tests.support.both_databases import both_databases, both_databases_session_factory  # noqa: F401
from tests.test_delivery_scenarios import delivery_store


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.usefixtures("deployed_agent_skill_release")
EXAMPLE_PATH = REPOSITORY_ROOT / "config" / "examples" / "agent-team-master.json"


def example_payload() -> dict[str, Any]:
    return json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))


def operator() -> AgentActor:
    return AgentActor(
        id=0,
        name="admin-api-key",
        display_name="Admin API Key",
        api_key_hash="admin",
        scopes='["admin"]',
        enabled=True,
        lifecycle_state="active",
        role="pm",
        created_at=utc_now(),
    )


class CapturingCredentialSink:
    reference = "agent-team-secure-sink"
    available = True

    def __init__(self) -> None:
        self.keys: dict[str, str] = {}

    async def deliver(
        self,
        *,
        credential_ref: str,
        actor_key: str,
        actor_name: str,
        api_key: str,
    ) -> str:
        assert credential_ref.startswith(f"{self.reference}/")
        assert actor_name
        self.keys[actor_key] = api_key
        # A digest column holds 64 characters, also for the tenth delivery and later ones.
        return str(len(self.keys)).rjust(64, "a")


class FailingOnceCredentialSink(CapturingCredentialSink):
    def __init__(self) -> None:
        super().__init__()
        self.failed = False
        self.failed_actor_key: str | None = None

    async def deliver(
        self,
        *,
        credential_ref: str,
        actor_key: str,
        actor_name: str,
        api_key: str,
    ) -> str:
        if not self.failed:
            self.failed = True
            self.failed_actor_key = actor_key
            raise RuntimeError("simulated uncertain sink delivery")
        return await super().deliver(
            credential_ref=credential_ref,
            actor_key=actor_key,
            actor_name=actor_name,
            api_key=api_key,
        )


@pytest.mark.contract
def test_master_is_canonical_secret_free_and_forward_versioned() -> None:
    payload = example_payload()
    master = parse_agent_team_master(payload)
    assert master.schema_version == "agent-team-master-v1"
    assert master.canonical_bytes() == AgentTeamMaster.model_validate(
        deepcopy(payload)
    ).canonical_bytes()
    assert len(master.digest()) == 64

    secret_payload = deepcopy(payload)
    secret_payload["controller"]["api_key"] = "forbidden"
    with pytest.raises(ValidationError, match="Extra inputs"):
        AgentTeamMaster.model_validate(secret_payload)

    secret_reference = deepcopy(payload)
    secret_reference["controller"]["runtime_ref"] = (
        "https://runtime.invalid?access_token=forbidden"
    )
    with pytest.raises(ValidationError, match="secret-like"):
        AgentTeamMaster.model_validate(secret_reference)

    unsupported = deepcopy(payload)
    unsupported["schema_version"] = "agent-team-master-v3"
    with pytest.raises(ValueError, match="Unsupported"):
        parse_agent_team_master(unsupported)

    no_workers = deepcopy(payload)
    no_workers["workers"] = []
    assert AgentTeamMaster.model_validate(no_workers).readiness_policy.minimum_execution_workers == 1


@pytest.mark.contract
def test_master_rejects_role_identity_binding_and_size_mutations() -> None:
    base = example_payload()
    invalid: list[dict[str, Any]] = []

    duplicate_key = deepcopy(base)
    duplicate_key["workers"][0]["actor_key"] = (
        duplicate_key["controller"]["actor_key"]
    )
    invalid.append(duplicate_key)

    pm_worker_scopes = deepcopy(base)
    pm_worker_scopes["controller"]["scope_preset"] = "worker-v1"
    invalid.append(pm_worker_scopes)

    worker_without_execution = deepcopy(base)
    worker_without_execution["workers"][0]["assignment_modes"] = [
        "design_handoff"
    ]
    invalid.append(worker_without_execution)

    missing_default = deepcopy(base)
    missing_default["workers"][0]["default_model_binding_key"] = (
        "undeclared-model"
    )
    invalid.append(missing_default)

    incompatible_package = deepcopy(base)
    incompatible_package["workers"][0]["skill_package"]["name"] = (
        "workchord-pm"
    )
    invalid.append(incompatible_package)

    verifier_with_pm_package = deepcopy(base)
    verifier_with_pm_package["verifiers"][0]["skill_package"]["name"] = (
        "workchord-pm"
    )
    invalid.append(verifier_with_pm_package)

    unknown_scope = deepcopy(base)
    unknown_scope["workers"][0]["scope_preset"] = "worker-v2"
    invalid.append(unknown_scope)

    credential_value = deepcopy(base)
    credential_value["workers"][0]["display_name"] = (
        f"pmag_{'a' * 24}"
    )
    invalid.append(credential_value)

    for payload in invalid:
        with pytest.raises(ValidationError):
            AgentTeamMaster.model_validate(payload)

    oversized = deepcopy(base)
    worker_template = oversized["workers"][0]
    oversized["workers"] = []
    for index in range(64):
        worker = deepcopy(worker_template)
        worker["actor_key"] = f"worker-{index}"
        worker["actor_name"] = f"workchord-worker-{index}"
        worker["runtime_ref"] = (
            f"runtime://worker-{index}/" + ("r" * 900)
        )
        worker["credential_ref"] = (
            f"agent-team-secure-sink/worker-{index}/" + ("c" * 900)
        )
        oversized["workers"].append(worker)
    assert len(json.dumps(oversized).encode("utf-8")) > (
        MAX_AGENT_TEAM_MANIFEST_BYTES
    )
    with pytest.raises(ValidationError, match="manifest exceeds"):
        AgentTeamMaster.model_validate(oversized)


@pytest.mark.contract
def test_reconciliation_is_stable_and_never_hard_deletes() -> None:
    master = AgentTeamMaster.model_validate(example_payload())
    empty = AgentTeamCurrentSnapshot(
        topology_key=master.topology_key,
        revision=0,
    )
    create_plan = reconcile_agent_team_master(master, empty)
    assert {
        action.reconciliation_class for action in create_plan.actions
    } == {AgentTeamReconciliationClass.CREATE}
    assert create_plan == reconcile_agent_team_master(master, empty)

    controller = master.controller
    current = AgentTeamCurrentSnapshot(
        topology_key=master.topology_key,
        revision=4,
        manifest_digest=master.digest(),
        members=(
            AgentTeamCurrentMember(
                actor_key=controller.actor_key,
                actor_id=7,
                actor_name=controller.actor_name,
                topology_key=master.topology_key,
                object_revision=2,
                lifecycle_state="runtime_ready",
                desired_spec=controller,
            ),
            AgentTeamCurrentMember(
                actor_key="retired-worker",
                actor_id=8,
                actor_name="retired-worker",
                topology_key=master.topology_key,
                object_revision=3,
                lifecycle_state="runtime_ready",
                desired_spec=master.workers[0].model_copy(
                    update={
                        "actor_key": "retired-worker",
                        "actor_name": "retired-worker",
                        "credential_ref": (
                            "agent-team-secure-sink/retired-worker"
                        ),
                        "runtime_ref": "runtime://retired-worker",
                    }
                ),
            ),
        ),
    )
    plan = reconcile_agent_team_master(master, current)
    by_actor = {action.actor_key: action for action in plan.actions}
    assert by_actor[controller.actor_key].reconciliation_class == "no_change"
    retired = by_actor["retired-worker"]
    assert retired.reconciliation_class == "propose_disable"
    assert retired.operation == "disable_member"
    assert retired.requires_explicit_confirmation is True
    assert all(action.operation != "delete" for action in plan.actions)


@pytest.fixture(params=["trusted_local", "managed"])
def onboarding_access_mode(request, monkeypatch):
    from app.config import get_settings
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", request.param)
    get_settings.cache_clear()
    yield request.param
    get_settings.cache_clear()


@pytest.mark.asyncio
async def test_fresh_apply_replay_onboarding_and_runtime_readiness(
    db_session: AsyncSession,
    onboarding_access_mode,
) -> None:
    from app.services.identity_service import initialize_control_plane
    await initialize_control_plane(db_session)
    await db_session.commit()
    payload = example_payload()
    manifest = AgentTeamMaster.model_validate(payload)
    for key in {
        member.default_model_binding_key for member in manifest.all_members
    }:
        db_session.add(
            AgentModelCatalogEntry(
                key=key,
                provider="configured-provider",
                configured_model_alias=key,
                reasoning_tier=2,
                context_tier="medium",
                modality_tags=["text"],
                cost_tier="medium",
                latency_tier="balanced",
                enabled=True,
                revision=1,
            )
        )
    await db_session.commit()

    sink = CapturingCredentialSink()
    service = AgentTeamSetupService(db_session, credential_sink=sink)
    admin = operator()
    validation = await service.validate(
        admin,
        AgentTeamManifestRequest(manifest=manifest),
    )
    assert validation.valid is True
    plan = await service.plan(
        admin,
        AgentTeamPlanRequest(
            manifest=manifest,
            expected_topology_revision=0,
        ),
    )
    request = AgentTeamApplyRequest(
        manifest=manifest,
        expected_topology_revision=0,
        plan_digest=plan.plan_digest,
        approved_action_ids=tuple(
            action.action_id for action in plan.actions
        ),
    )
    command = AgentPlanningCommandContext(
        idempotency_key="agent-team-fresh-setup",
        rationale="Establish the approved logical topology",
        correlation_id="agent-team-fresh-setup-correlation",
    )
    applied = await service.apply(admin, request, command=command)
    assert applied.status == "completed"
    assert applied.resulting_topology_revision == 1
    assert set(sink.keys) == {
        member.actor_key for member in manifest.all_members
    }
    assert "pmag_" not in applied.model_dump_json()

    replay = await service.apply(admin, request, command=command)
    assert replay.replayed is True
    assert replay.apply_id == applied.apply_id

    status = await service.status(admin, topology_key=manifest.topology_key)
    assert status.topology_state == "blocked"
    assert status.runtime_ready is False
    assert all(member.handoff is not None for member in status.members)
    assert all(
        member.handoff.network_access.mode == "loopback_only" for member in status.members
    )
    assert all(
        member.availability == "availability_unknown"
        for member in status.members
    )
    assert all(
        (
            member.queued_assignments,
            member.accepted_assignments,
            member.running_runs,
        )
        == (0, 0, 0)
        for member in status.members
    )
    onboarding_report = await service.report(
        admin,
        topology_key=manifest.topology_key,
    )
    assert onboarding_report.schema_version == "agent-team-setup-report-v1"
    assert onboarding_report.counts.desired == len(manifest.all_members)
    assert onboarding_report.counts.configured == len(manifest.all_members)
    assert onboarding_report.counts.credential_delivered == len(
        manifest.all_members
    )
    assert onboarding_report.counts.onboarding == len(manifest.all_members)
    assert onboarding_report.counts.connected == 0
    assert onboarding_report.counts.runtime_ready == 0
    assert onboarding_report.counts.blocked == len(manifest.all_members)
    assert onboarding_report.dispatch_context.state == "availability_unknown"
    assert onboarding_report.dispatch_context.dispatch_eligible is None
    assert onboarding_report.evidence.apply_runs == 1
    assert onboarding_report.evidence.action_receipts == len(
        manifest.all_members
    )
    serialized_report = onboarding_report.model_dump_json()
    assert "pmag_" not in serialized_report
    assert "runtime://" not in serialized_report
    assert "credential_ref" not in serialized_report

    actor_service = AgentService(db_session)
    for member_status in status.members:
        handoff = member_status.handoff
        assert handoff is not None
        api_key = sink.keys[member_status.actor_key]
        assert await actor_service.authenticate(api_key) is None
        acknowledgement = AgentTeamRuntimeAcknowledgement(
            topology_key=handoff.topology_key,
            topology_revision=handoff.topology_revision,
            actor_key=handoff.actor_key,
            role=handoff.role,
            skill_package=handoff.skill_package,
            profile_revision=handoff.profile_revision,
            model_binding_revisions=handoff.model_binding_revisions,
            server_features=handoff.required_server_features,
            supported_assignment_modes=handoff.supported_assignment_modes,
        )
        async def onboarding_db():
            async with command_transaction(db_session):
                yield db_session
        original_overrides = main_app.dependency_overrides.copy()
        main_app.dependency_overrides[get_db] = onboarding_db
        try:
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=main_app), base_url="https://test") as client:
                ordinary = await client.get("/api/agent/actors", headers={"X-Agent-API-Key": api_key})
                assert ordinary.status_code == 401
                response = await client.post("/api/agent/team-setup/onboarding/acknowledge",
                    headers={"X-Agent-API-Key": api_key}, json=acknowledgement.model_dump(mode="json"))
                assert response.status_code == 200, response.text
                assert response.json()["actor_key"] == handoff.actor_key
                mixed = await client.post("/api/agent/team-setup/onboarding/acknowledge",
                    headers={"X-Agent-API-Key": api_key, "Authorization": "Bearer unrelated"}, json=acknowledgement.model_dump(mode="json"))
                assert mixed.status_code == 401
                from app.models.identity import Principal
                principal = await db_session.scalar(select(Principal).join(AgentActor, AgentActor.id == Principal.agent_actor_id).where(AgentActor.api_key_hash == hash_api_key(api_key)))
                principal_id = principal.id
                principal.enabled = False
                await db_session.commit()
                disabled = await client.post("/api/agent/team-setup/onboarding/acknowledge", headers={"X-Agent-API-Key": api_key}, json=acknowledgement.model_dump(mode="json"))
                assert disabled.status_code == 403
                principal = await db_session.get(Principal, principal_id)
                principal.enabled = True
                await db_session.commit()
        finally:
            main_app.dependency_overrides.clear()
            main_app.dependency_overrides.update(original_overrides)
        assert await actor_service.authenticate(api_key) is not None

    ready = await service.status(admin, topology_key=manifest.topology_key)
    assert ready.topology_state == "runtime_ready"
    assert ready.runtime_ready is True
    assert ready.blocker_codes == ()
    assert all(member.runtime_ready for member in ready.members)
    ready_report = await service.report(
        admin,
        topology_key=manifest.topology_key,
    )
    assert ready_report.runtime_ready is True
    assert ready_report.counts.runtime_ready == len(manifest.all_members)
    assert ready_report.counts.connected == len(manifest.all_members)
    assert ready_report.counts.blocked == 0

    controller_key = sink.keys[manifest.controller.actor_key]
    controller = await actor_service.authenticate(controller_key)
    assert controller is not None
    if onboarding_access_mode == "managed":
        from app.models.identity import Principal, WorkspaceMembership
        principal = await db_session.scalar(select(Principal).where(Principal.agent_actor_id == controller.id))
        db_session.add(WorkspaceMembership(principal_id=principal.id, role="member"))
        await db_session.commit()
    outsider = AgentActor(
        name="unmanaged-worker",
        display_name="Unmanaged Worker",
        api_key_hash="unmanaged",
        scopes='["work:execute"]',
        enabled=True,
        lifecycle_state="active",
        role="worker",
    )
    db_session.add(outsider)
    await db_session.commit()
    with pytest.raises(
        AgentTeamSetupConflictError,
        match="not runtime-ready",
    ):
        await service.require_dispatch_member(controller, outsider.id)

    async def override_db():
        async with command_transaction(db_session):
            yield db_session

    main_app.dependency_overrides[get_db] = override_db
    client = httpx.AsyncClient(
        transport=httpx.ASGITransport(app=main_app),
        base_url="http://workchord.test",
    )
    try:
        rest = await client.get(
            "/api/agent/team-setup/status",
            headers={"X-Agent-API-Key": controller_key},
        )
        assert rest.status_code == 200
        assert rest.json() == await mcp_agent_tools.get_agent_team_setup_status(
            db_session,
            controller,
        )
        assert rest.json()["can_mutate"] is False
        assert rest.json()["caller_binding"] == "bound"
        assert rest.json()["roster_scope"] == "team"
        assert rest.json()["feature_advertised"] is True

        bound_roster = await client.get(
            "/api/agent/actors",
            headers={"X-Agent-API-Key": controller_key},
        )
        assert bound_roster.status_code == 200, bound_roster.text
        bound_items = bound_roster.json()
        assert bound_items
        assert {item["roster_scope"] for item in bound_items} == {"team"}
        assert {item["topology_key"] for item in bound_items} == {
            manifest.topology_key
        }
        assert {item["topology_revision"] for item in bound_items} == {
            ready.topology_revision
        }
        assert outsider.id not in {item["id"] for item in bound_items}
        assert bound_items == await mcp_agent_tools.list_agent_actor_roster(
            db_session,
            controller,
        )

        unbound_key = "pmag_unbound_pm_key"
        unbound = AgentActor(
            name="unbound-pm",
            display_name="Unbound PM",
            api_key_hash=hash_api_key(unbound_key),
            scopes='["planning:read", "assignments:read"]',
            enabled=True,
            lifecycle_state="active",
            role="pm",
        )
        from app.authority import internal_authority
        with internal_authority(db_session):
            db_session.add(unbound)
            await db_session.commit()
        unbound_status = await client.get(
            "/api/agent/team-setup/status",
            headers={"X-Agent-API-Key": unbound_key},
        )
        assert unbound_status.status_code == 200, unbound_status.text
        body = unbound_status.json()
        assert body["caller_binding"] == "unbound"
        assert body["roster_scope"] == "none"
        assert body["feature_advertised"] is True
        assert body["blocker_codes"] == ["caller_not_bound_to_topology"]
        assert body["next_action"]
        assert body["topology_key"] is None
        assert body["members"] == []
        assert body == await mcp_agent_tools.get_agent_team_setup_status(
            db_session,
            unbound,
        )
        assert manifest.topology_key not in unbound_status.text
        unbound_roster = await client.get(
            "/api/agent/actors",
            headers={"X-Agent-API-Key": unbound_key},
        )
        assert unbound_roster.status_code == 200, unbound_roster.text
        workspace_items = unbound_roster.json()
        assert workspace_items
        assert {item["roster_scope"] for item in workspace_items} == {
            "workspace"
        }
        assert {item["topology_revision"] for item in workspace_items} == {None}
        assert workspace_items == await mcp_agent_tools.list_agent_actor_roster(
            db_session,
            unbound,
        )

        report = await client.get(
            "/api/agent/team-setup/report",
            headers={"X-Agent-API-Key": controller_key},
        )
        assert report.status_code == 200
        assert report.headers["cache-control"] == "private, no-store"
        assert report.json()["runtime_ready"] is True
        assert report.json()["counts"]["runtime_ready"] == len(
            manifest.all_members
        )
        assert "pmag_" not in report.text
        assert "runtime://" not in report.text

        denied = await client.post(
            "/api/agent/team-setup/validate",
            headers={"X-Agent-API-Key": controller_key},
            json={"manifest": payload},
        )
        assert denied.status_code == 403
        assert denied.json()["detail"]["code"] == "agent_permission_denied"
    finally:
        await client.aclose()
        main_app.dependency_overrides.clear()

    # A prior acknowledgement cannot validate changed model configuration.
    from app.authority import internal_authority
    worker_id = next(member.actor_id for member in ready.members if member.role == "worker")
    with internal_authority(db_session):
        binding = await db_session.scalar(select(AgentModelBinding).where(AgentModelBinding.actor_id == worker_id).limit(1))
        binding.revision += 1
        await db_session.commit()
    changed = await service.status(admin, topology_key=manifest.topology_key)
    member = next(item for item in changed.members if item.actor_id == worker_id)
    assert member.runtime_ready is False
    assert "runtime_acknowledgement_stale" in member.blocker_codes
    assert changed.runtime_ready is False
    handoff = member.handoff
    assert handoff is not None
    record = await db_session.scalar(select(AgentTeamTopologyMember).where(AgentTeamTopologyMember.actor_id == worker_id))
    previous_digest = record.runtime_acknowledgement_digest
    refreshed = AgentTeamRuntimeAcknowledgement(
        topology_key=handoff.topology_key, topology_revision=handoff.topology_revision,
        actor_key=handoff.actor_key, role=handoff.role, skill_package=handoff.skill_package,
        profile_revision=handoff.profile_revision, model_binding_revisions=handoff.model_binding_revisions,
        server_features=handoff.required_server_features, supported_assignment_modes=handoff.supported_assignment_modes,
        expected_previous_acknowledgement_digest=previous_digest)
    # The restricted HTTP acknowledgement boundary starts with a fresh identity context.
    db_session.info.pop("authority", None)
    with pytest.raises(AgentTeamSetupConflictError, match="exact previous acknowledgement"):
        await service.acknowledge_runtime(sink.keys[member.actor_key], refreshed.model_copy(update={"expected_previous_acknowledgement_digest": None}))
    with pytest.raises(AgentTeamSetupConflictError, match="exact previous acknowledgement"):
        await service.acknowledge_runtime(sink.keys[member.actor_key], refreshed.model_copy(update={"expected_previous_acknowledgement_digest": "0" * 64}))
    response = await service.acknowledge_runtime(sink.keys[member.actor_key], refreshed)
    assert response.acknowledgement_digest != previous_digest
    current = await service.status(admin, topology_key=manifest.topology_key)
    assert next(item for item in current.members if item.actor_id == worker_id).acknowledgement_state == "current"
    assert current.runtime_ready is True
    assert all(item.availability == "availability_unknown" for item in current.members)


@pytest.mark.asyncio
async def test_confirmed_identity_replacement_disables_old_actor(
    db_session: AsyncSession,
) -> None:
    manifest = AgentTeamMaster.model_validate(example_payload())
    for key in {
        member.default_model_binding_key for member in manifest.all_members
    }:
        db_session.add(
            AgentModelCatalogEntry(
                key=key,
                provider="configured-provider",
                configured_model_alias=key,
                reasoning_tier=2,
                context_tier="medium",
                modality_tags=["text"],
                cost_tier="medium",
                latency_tier="balanced",
                enabled=True,
                revision=1,
            )
        )
    await db_session.commit()

    sink = CapturingCredentialSink()
    service = AgentTeamSetupService(db_session, credential_sink=sink)
    admin = operator()
    initial_plan = await service.plan(
        admin,
        AgentTeamPlanRequest(
            manifest=manifest,
            expected_topology_revision=0,
        ),
    )
    initial = await service.apply(
        admin,
        AgentTeamApplyRequest(
            manifest=manifest,
            expected_topology_revision=0,
            plan_digest=initial_plan.plan_digest,
            approved_action_ids=tuple(
                action.action_id for action in initial_plan.actions
            ),
        ),
        command=AgentPlanningCommandContext(
            idempotency_key="agent-team-before-replacement",
            rationale="Create the topology before replacing one worker",
            correlation_id="agent-team-before-replacement-correlation",
        ),
    )
    assert initial.status == "completed"

    worker = manifest.workers[0]
    old_key = sink.keys[worker.actor_key]
    old_record = (
        await db_session.execute(
            select(AgentTeamTopologyMember).where(
                AgentTeamTopologyMember.actor_key == worker.actor_key
            )
        )
    ).scalar_one()
    assert old_record.actor_id is not None
    old_actor_id = old_record.actor_id

    replacement_payload = example_payload()
    replacement_payload["workers"][0].update(
        {
            "actor_name": "worker-v2",
            "runtime_ref": "runtime://worker-v2",
            "credential_ref": (
                "agent-team-secure-sink/worker-v2"
            ),
        }
    )
    replacement_manifest = AgentTeamMaster.model_validate(
        replacement_payload
    )
    replacement_plan = await service.plan(
        admin,
        AgentTeamPlanRequest(
            manifest=replacement_manifest,
            expected_topology_revision=1,
        ),
    )
    replacement_action = next(
        action
        for action in replacement_plan.actions
        if action.actor_key == worker.actor_key
    )
    assert replacement_action.operation == "replace_member"
    assert replacement_action.requires_explicit_confirmation is True

    replaced = await service.apply(
        admin,
        AgentTeamApplyRequest(
            manifest=replacement_manifest,
            expected_topology_revision=1,
            plan_digest=replacement_plan.plan_digest,
            approved_action_ids=(replacement_action.action_id,),
            confirmed_action_ids=(replacement_action.action_id,),
        ),
        command=AgentPlanningCommandContext(
            idempotency_key="agent-team-replace-worker",
            rationale="Replace the reviewed stable worker identity",
            correlation_id="agent-team-replace-worker-correlation",
        ),
    )
    assert replaced.status == "completed"
    assert replaced.resulting_topology_revision == 2
    assert replaced.receipts[0].status == "applied"

    current_record = (
        await db_session.execute(
            select(AgentTeamTopologyMember).where(
                AgentTeamTopologyMember.actor_key == worker.actor_key
            )
        )
    ).scalar_one()
    assert current_record.actor_id is not None
    assert current_record.actor_id != old_actor_id
    old_actor = await db_session.get(AgentActor, old_actor_id)
    new_actor = await db_session.get(AgentActor, current_record.actor_id)
    assert old_actor is not None
    assert old_actor.enabled is False
    assert old_actor.lifecycle_state == "disabled"
    assert new_actor is not None
    assert new_actor.enabled is False
    assert new_actor.lifecycle_state == "onboarding"
    assert sink.keys[worker.actor_key] != old_key
    assert await AgentService(db_session).authenticate(old_key) is None


@pytest.mark.asyncio
async def test_uncertain_delivery_requires_explicit_new_reference_recovery(
    db_session: AsyncSession,
) -> None:
    manifest = AgentTeamMaster.model_validate(example_payload())
    for key in {
        member.default_model_binding_key for member in manifest.all_members
    }:
        db_session.add(
            AgentModelCatalogEntry(
                key=key,
                provider="configured-provider",
                configured_model_alias=key,
                reasoning_tier=2,
                context_tier="medium",
                modality_tags=["text"],
                cost_tier="medium",
                latency_tier="balanced",
                enabled=True,
                revision=1,
            )
        )
    await db_session.commit()

    sink = FailingOnceCredentialSink()
    service = AgentTeamSetupService(db_session, credential_sink=sink)
    admin = operator()
    plan = await service.plan(
        admin,
        AgentTeamPlanRequest(
            manifest=manifest,
            expected_topology_revision=0,
        ),
    )
    first_apply = await service.apply(
        admin,
        AgentTeamApplyRequest(
            manifest=manifest,
            expected_topology_revision=0,
            plan_digest=plan.plan_digest,
            approved_action_ids=tuple(
                action.action_id for action in plan.actions
            ),
        ),
        command=AgentPlanningCommandContext(
            idempotency_key="agent-team-uncertain-delivery",
            rationale="Exercise fail-closed credential delivery",
            correlation_id="agent-team-uncertain-delivery-correlation",
        ),
    )
    assert first_apply.status == "blocked"
    assert sink.failed_actor_key is not None
    failed_actor_key = sink.failed_actor_key
    failed_record = (
        await db_session.execute(
            select(AgentTeamTopologyMember).where(
                AgentTeamTopologyMember.actor_key == failed_actor_key
            )
        )
    ).scalar_one()
    assert failed_record.actor_id is not None
    assert failed_record.credential_delivery_state == "uncertain"
    failed_actor = await db_session.get(AgentActor, failed_record.actor_id)
    assert failed_actor is not None
    assert failed_actor.enabled is False
    assert failed_actor.lifecycle_state == "disabled"
    original_hash = failed_actor.api_key_hash

    recovery_payload = example_payload()
    recovery_members = [
        recovery_payload["controller"],
        *recovery_payload["workers"],
        *recovery_payload["verifiers"],
    ]
    recovery_member = next(
        member
        for member in recovery_members
        if member["actor_key"] == failed_actor_key
    )
    recovery_member["credential_ref"] = (
        f"agent-team-secure-sink/{failed_actor_key}-recovery"
    )
    recovery_manifest = AgentTeamMaster.model_validate(recovery_payload)
    recovery_plan = await service.plan(
        admin,
        AgentTeamPlanRequest(
            manifest=recovery_manifest,
            expected_topology_revision=1,
        ),
    )
    recovery_action = next(
        action
        for action in recovery_plan.actions
        if action.actor_key == failed_actor_key
    )
    assert recovery_action.operation == "replace_member"
    assert recovery_action.blocker_code == "credential_delivery_uncertain"
    recovered = await service.apply(
        admin,
        AgentTeamApplyRequest(
            manifest=recovery_manifest,
            expected_topology_revision=1,
            plan_digest=recovery_plan.plan_digest,
            approved_action_ids=(recovery_action.action_id,),
            confirmed_action_ids=(recovery_action.action_id,),
        ),
        command=AgentPlanningCommandContext(
            idempotency_key="agent-team-recover-delivery",
            rationale="Rotate the uncertain credential to a new sink reference",
            correlation_id="agent-team-recover-delivery-correlation",
        ),
    )
    assert recovered.status == "completed"
    assert recovered.receipts[0].status == "applied"

    await db_session.refresh(failed_record)
    await db_session.refresh(failed_actor)
    assert failed_record.actor_id == failed_actor.id
    assert failed_record.credential_ref == recovery_member["credential_ref"]
    assert failed_record.credential_delivery_state == "delivered"
    assert failed_actor.api_key_hash != original_hash
    assert failed_actor.enabled is False
    assert failed_actor.lifecycle_state == "onboarding"
    assert failed_actor_key in sink.keys


@pytest.mark.asyncio
async def test_mcp_registers_secret_free_setup_status_read_only() -> None:
    tools = {tool.name: tool for tool in await mcp.list_tools()}

    assert "agent_get_team_setup_status" in tools
    assert "agent_apply_team_setup" not in tools
    assert "agent_validate_team_setup" not in tools
    # MCP has no tool that takes a manifest or another setup request, so the request rules are REST only.
    team_tools = {name: tool for name, tool in tools.items() if "team_setup" in name or "team_topology" in name}
    assert set(team_tools) == {
        "agent_get_team_setup_status", "agent_get_team_topology", "system_get_admin_team_setup_status",
    }
    assert all(tool.annotations.readOnlyHint for tool in team_tools.values())


@pytest.mark.asyncio
async def test_topologies_share_catalog_and_profile_references_not_identities(
    db_session: AsyncSession,
) -> None:
    first_payload = example_payload()
    first = AgentTeamMaster.model_validate(first_payload)
    for key in {
        member.default_model_binding_key for member in first.all_members
    }:
        db_session.add(
            AgentModelCatalogEntry(
                key=key,
                provider="configured-provider",
                configured_model_alias=key,
                reasoning_tier=2,
                context_tier="medium",
                modality_tags=["text"],
                cost_tier="medium",
                latency_tier="balanced",
                enabled=True,
                revision=1,
            )
        )
    await db_session.commit()

    sink = CapturingCredentialSink()
    service = AgentTeamSetupService(db_session, credential_sink=sink)
    admin = operator()

    async def apply_manifest(
        manifest: AgentTeamMaster,
        command_key: str,
    ):
        plan = await service.plan(
            admin,
            AgentTeamPlanRequest(
                manifest=manifest,
                expected_topology_revision=0,
            ),
        )
        return await service.apply(
            admin,
            AgentTeamApplyRequest(
                manifest=manifest,
                expected_topology_revision=0,
                plan_digest=plan.plan_digest,
                approved_action_ids=tuple(
                    action.action_id for action in plan.actions
                ),
            ),
            command=AgentPlanningCommandContext(
                idempotency_key=command_key,
                rationale="Apply an isolated topology",
                correlation_id=f"{command_key}-correlation",
            ),
        )

    assert (await apply_manifest(first, "first-topology")).status == "completed"

    second_payload = deepcopy(first_payload)
    second_payload["topology_key"] = "second-agent-team"
    for member in (
        second_payload["controller"],
        *second_payload["workers"],
        *second_payload["verifiers"],
    ):
        member["actor_key"] = f"second-{member['actor_key']}"
        member["actor_name"] = f"second-{member['actor_name']}"
        member["runtime_ref"] = f"runtime://second/{member['actor_key']}"
        member["credential_ref"] = (
            f"agent-team-secure-sink/second/{member['actor_key']}"
        )
    second = AgentTeamMaster.model_validate(second_payload)
    second_receipt = await apply_manifest(second, "second-topology")
    assert second_receipt.status == "completed"

    collision_payload = deepcopy(second_payload)
    collision_payload["topology_key"] = "third-agent-team"
    collision_payload["controller"]["actor_key"] = "third-primary-pm"
    collision_payload["controller"]["actor_name"] = "third-primary-pm"
    collision_payload["controller"]["credential_ref"] = (
        "agent-team-secure-sink/third-primary-pm"
    )
    collision_payload["controller"]["runtime_ref"] = (
        first.controller.runtime_ref
    )
    collision = AgentTeamMaster.model_validate(collision_payload)
    collision_plan = await service.plan(
        admin,
        AgentTeamPlanRequest(
            manifest=collision,
            expected_topology_revision=0,
        ),
    )
    controller_action = next(
        action
        for action in collision_plan.actions
        if action.actor_key == collision.controller.actor_key
    )
    assert controller_action.blocker_code == (
        "cross_topology_runtime_reference"
    )


async def test_revision_bound_acknowledgement_with_database_scenarios(delivery_store, onboarding_access_mode):
    factory, _, _ = delivery_store
    async with factory() as db:
        await test_fresh_apply_replay_onboarding_and_runtime_readiness(db, onboarding_access_mode)


@both_databases
async def test_starting_points_offer_a_neutral_catalog_filled_template(db_session: AsyncSession) -> None:
    from app.services.identity_service import initialize_control_plane
    await initialize_control_plane(db_session)
    db_session.add(AgentModelCatalogEntry(key="general-default", provider="configured-provider", configured_model_alias="general-default",
        reasoning_tier=2, context_tier="medium", modality_tags=["text"], cost_tier="medium", latency_tier="balanced", enabled=True, revision=1))
    await db_session.commit()
    service = AgentTeamSetupService(db_session, credential_sink=CapturingCredentialSink())
    admin = operator()
    points = await service.starting_points(admin, server_url="http://localhost:8001")
    assert points["current"] is None
    template = AgentTeamMaster.model_validate(points["template"])
    example = AgentTeamMaster.model_validate(example_payload())
    assert template.workers[0].actor_key == "worker"
    assert template.workers[0].profile_key == "general-purpose-worker"
    for member, sample in zip(template.all_members, example.all_members, strict=True):
        assert (member.actor_key, member.display_name, member.profile_key, member.skill_package) == (
            sample.actor_key, sample.display_name, sample.profile_key, sample.skill_package,
        )
        assert sample.actor_name == sample.actor_key
        assert member.actor_name.startswith("team-")
        assert member.runtime_ref == f"runtime://{member.actor_name}"
        assert member.credential_ref == f"{template.credential_sink_ref}/{member.actor_name}"
    validation = await service.validate(admin, AgentTeamManifestRequest(manifest=template))
    assert validation.valid is True, validation


async def _named_team(db_session: AsyncSession, key: str, *, payload: dict[str, Any] | None = None):
    """Apply the example as a team whose topology is not named like the template."""
    from app.models.agent import AgentTeamApplyRun, AgentTeamTopology
    manifest, service, admin = await _apply_example(db_session, {**(payload or example_payload()), "topology_key": "delivery-team"}, key)
    topology = (await db_session.execute(select(AgentTeamTopology))).scalar_one()
    runs = len((await db_session.execute(select(AgentTeamApplyRun))).scalars().all())
    return manifest, service, admin, topology, runs


async def _assert_dry_run_changed_nothing(db_session: AsyncSession, topology, runs: int) -> None:
    from app.models.agent import AgentTeamApplyRun
    await db_session.refresh(topology)
    assert topology.revision == 1
    assert len((await db_session.execute(select(AgentTeamApplyRun))).scalars().all()) == runs


async def test_plan_for_the_configured_team_key_uses_its_current_revision(db_session: AsyncSession) -> None:
    manifest, service, admin, topology, runs = await _named_team(db_session, "named-team-match")
    plan = await service.plan(admin, AgentTeamPlanRequest(
        manifest=manifest, expected_topology_revision=1, expected_topology_key="delivery-team"))
    assert plan.topology_key == "delivery-team"
    assert plan.expected_topology_revision == 1
    await _assert_dry_run_changed_nothing(db_session, topology, runs)


async def test_plan_for_another_topology_key_is_an_identity_mismatch_not_a_stale_revision(db_session: AsyncSession) -> None:
    manifest, service, admin, topology, runs = await _named_team(db_session, "named-team-mismatch")
    template = AgentTeamMaster.model_validate({**manifest.model_dump(mode="json"), "topology_key": "default-agent-team"})
    # The page names the team it means to change.
    with pytest.raises(AgentTeamSetupConflictError) as named:
        await service.plan(admin, AgentTeamPlanRequest(
            manifest=template, expected_topology_revision=1, expected_topology_key="delivery-team"))
    assert named.value.code == "agent_team_topology_identity_mismatch"
    assert named.value.context == {"draft_topology_key": "default-agent-team", "configured_topology_keys": ["delivery-team"],
                                   "expected_topology_key": "delivery-team"}
    assert "'delivery-team'" in named.value.message
    # A caller that only sends the revision gets the same answer: no refresh can make it match.
    with pytest.raises(AgentTeamSetupConflictError) as unnamed:
        await service.plan(admin, AgentTeamPlanRequest(manifest=template, expected_topology_revision=1))
    assert unnamed.value.code == "agent_team_topology_identity_mismatch"
    assert unnamed.value.context == {"draft_topology_key": "default-agent-team", "configured_topology_keys": ["delivery-team"]}
    await _assert_dry_run_changed_nothing(db_session, topology, runs)
    # Adapting the draft to the team's key gives a preview scoped to that team.
    adapted = await service.plan(admin, AgentTeamPlanRequest(
        manifest=AgentTeamMaster.model_validate({**template.model_dump(mode="json"), "topology_key": "delivery-team"}),
        expected_topology_revision=1, expected_topology_key="delivery-team"))
    assert adapted.topology_key == "delivery-team"


async def test_plan_after_a_real_revision_change_is_a_revision_conflict(db_session: AsyncSession) -> None:
    manifest, service, admin, topology, runs = await _named_team(db_session, "named-team-concurrent")
    for expected in (0, 2):
        with pytest.raises(AgentTeamSetupConflictError) as stale:
            await service.plan(admin, AgentTeamPlanRequest(
                manifest=manifest, expected_topology_revision=expected, expected_topology_key="delivery-team"))
        assert stale.value.code == "agent_team_topology_revision_conflict"
        assert stale.value.context == {"expected_topology_revision": expected, "current_topology_revision": 1}
    await _assert_dry_run_changed_nothing(db_session, topology, runs)


@both_databases
async def test_template_on_a_configured_team_preserves_its_member_identities(db_session: AsyncSession) -> None:
    payload = example_payload()
    payload["workers"][0].update(
        actor_key="backend-worker",
        actor_name="workchord-backend-worker",
        profile_key="backend-implementation-agent",
        runtime_ref="runtime://backend-worker",
        credential_ref="agent-team-secure-sink/backend-worker",
    )
    manifest, service, admin, topology, runs = await _named_team(db_session, "named-team-template", payload=payload)
    points = await service.starting_points(admin, server_url="http://localhost:8001")
    assert points["current"] == manifest.model_dump(mode="json")
    template = AgentTeamMaster.model_validate(points["template"])
    assert template.topology_key == "delivery-team"
    assert template.workers[0].profile_key == "general-purpose-worker"
    for member, saved in zip(template.all_members, manifest.all_members, strict=True):
        assert (member.actor_key, member.actor_name, member.runtime_ref, member.credential_ref) == (
            saved.actor_key, saved.actor_name, saved.runtime_ref, saved.credential_ref,
        )
    plan = await service.plan(admin, AgentTeamPlanRequest(
        manifest=template, expected_topology_revision=1, expected_topology_key="delivery-team"))
    assert plan.topology_key == "delivery-team"
    assert all(action.reconciliation_class in {
        AgentTeamReconciliationClass.NO_CHANGE, AgentTeamReconciliationClass.SAFE_UPDATE,
    } for action in plan.actions)
    await _assert_dry_run_changed_nothing(db_session, topology, runs)


async def _apply_example(db_session: AsyncSession, payload: dict[str, Any], key: str):
    from app.services.identity_service import initialize_control_plane
    await initialize_control_plane(db_session)
    await db_session.commit()
    manifest = AgentTeamMaster.model_validate(payload)
    for binding_key in {k for member in manifest.all_members for k in member.model_binding_keys}:
        db_session.add(AgentModelCatalogEntry(
            key=binding_key, provider="configured-provider", configured_model_alias=binding_key,
            reasoning_tier=2, context_tier="medium", modality_tags=["text"], cost_tier="medium",
            latency_tier="balanced", enabled=True, revision=1,
        ))
    await db_session.commit()
    service = AgentTeamSetupService(db_session, credential_sink=CapturingCredentialSink())
    admin = operator()
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=0))
    await service.apply(
        admin,
        AgentTeamApplyRequest(
            manifest=manifest, expected_topology_revision=0, plan_digest=plan.plan_digest,
            approved_action_ids=tuple(action.action_id for action in plan.actions),
        ),
        command=AgentPlanningCommandContext(idempotency_key=key, rationale="Establish the topology", correlation_id=key),
    )
    return manifest, service, admin


@pytest.mark.contract
def test_declared_tool_tags_are_optional_validated_and_digest_neutral() -> None:
    payload = example_payload()
    baseline = AgentTeamMaster.model_validate(payload)
    assert "declared_tool_tags" not in baseline.workers[0].model_dump(mode="json")
    assert baseline.digest() == AgentTeamMaster.model_validate(
        {**payload, "workers": [{**payload["workers"][0], "declared_tool_tags": {}}]}
    ).digest()
    declared = deepcopy(payload)
    declared["workers"][0]["declared_tool_tags"] = {"implementation-default": ["Host-Shell"]}
    member = AgentTeamMaster.model_validate(declared).workers[0]
    assert member.declared_tool_tags == {"implementation-default": ("host-shell",)}
    assert AgentTeamMaster.model_validate(declared).digest() != baseline.digest()
    for bad in ({"unlisted-binding": ["host-shell"]}, {"implementation-default": ["bad tag"]},
                {"implementation-default": ["host-shell", "host-shell"]}):
        broken = deepcopy(payload)
        broken["workers"][0]["declared_tool_tags"] = bad
        with pytest.raises(ValidationError):
            AgentTeamMaster.model_validate(broken)


@both_databases
@pytest.mark.asyncio
async def test_declared_tool_tags_stay_unverified_until_the_binding_carries_them(db_session: AsyncSession) -> None:
    from app.services.agent_routing_policy import evaluate_model_envelope
    payload = example_payload()
    payload["workers"][0]["declared_tool_tags"] = {"implementation-default": ["host-shell"]}
    manifest, service, admin = await _apply_example(db_session, payload, "declared-tools")
    worker = manifest.workers[0]

    binding = await db_session.scalar(
        select(AgentModelBinding).join(AgentModelCatalogEntry).join(AgentActor, AgentActor.id == AgentModelBinding.actor_id)
        .where(AgentActor.name == worker.actor_name, AgentModelCatalogEntry.key == "implementation-default")
    )
    assert binding is not None and list(binding.tool_tags) == []
    required = {"minimum_reasoning_tier": 1, "minimum_context_tier": "small", "modality_tags": ["text"],
                "tool_tags": ["host-shell"], "data_policy_tags": []}

    def envelope():
        return evaluate_model_envelope(
            required, actual_reasoning_tier=2, actual_context_tier="medium", actual_modality_tags=["text"],
            actual_tool_tags=binding.tool_tags or (), actual_data_policy_tags=[],
        )

    assert envelope().hard_blocker_codes == ("model_tool_missing",)
    status = await service.status(admin, topology_key=manifest.topology_key)
    member = next(item for item in status.members if item.actor_key == worker.actor_key)
    assert member.declared_tool_tags == {"implementation-default": ("host-shell",)}
    assert member.unverified_tool_tags == {"implementation-default": ("host-shell",)}
    assert "host-shell" in (member.tool_capability_next_action or "")
    assert "binding edit" in member.tool_capability_next_action
    assert any("host-shell" in line for line in member.handoff.startup_instructions)
    assert "unverified" in status.next_action
    others = [item for item in status.members if item.actor_key != worker.actor_key]
    assert all(not item.unverified_tool_tags and item.tool_capability_next_action is None for item in others)
    assert all(len(item.handoff.startup_instructions) == 4 for item in others)

    # The operator verifies the capability by editing the binding; the revision moves.
    binding.tool_tags = ["host-shell"]
    binding.revision += 1
    await db_session.commit()
    assert envelope().eligible is True
    status = await service.status(admin, topology_key=manifest.topology_key)
    member = next(item for item in status.members if item.actor_key == worker.actor_key)
    assert member.declared_tool_tags == {"implementation-default": ("host-shell",)}
    assert member.unverified_tool_tags == {}
    assert member.tool_capability_next_action is None
    assert len(member.handoff.startup_instructions) == 4
    assert member.handoff.model_binding_revisions["implementation-default"] == binding.revision


@both_databases
@pytest.mark.asyncio
async def test_reconciliation_without_declarations_records_no_tool_capabilities(db_session: AsyncSession) -> None:
    manifest, service, admin = await _apply_example(db_session, example_payload(), "no-declared-tools")
    bindings = (await db_session.scalars(select(AgentModelBinding))).all()
    assert bindings and all(list(binding.tool_tags) == [] for binding in bindings)
    status = await service.status(admin, topology_key=manifest.topology_key)
    assert all(
        not item.declared_tool_tags and not item.unverified_tool_tags and item.tool_capability_next_action is None
        and len(item.handoff.startup_instructions) == 4
        for item in status.members
    )
    assert "unverified" not in status.next_action


@both_databases
@pytest.mark.asyncio
async def test_largest_declaration_keeps_apply_status_and_handoff_valid(db_session: AsyncSession) -> None:
    payload = example_payload()
    worker = payload["workers"][0]
    extra = [f"extra-binding-{index:02d}" for index in range(15)]
    worker["model_binding_keys"] = [*worker["model_binding_keys"], *extra]
    worker["declared_tool_tags"] = {
        key: [f"tool-capability-{index:02d}-{'x' * 90}" for index in range(32)]
        for key in worker["model_binding_keys"]
    }
    assert len(worker["declared_tool_tags"]) == 16
    manifest, service, admin = await _apply_example(db_session, payload, "largest-declaration")
    status = await service.status(admin, topology_key=manifest.topology_key)
    member = next(item for item in status.members if item.actor_key == manifest.workers[0].actor_key)
    assert sum(len(tags) for tags in member.unverified_tool_tags.values()) == 16 * 32
    assert len(member.tool_capability_next_action) <= 500 and "more" in member.tool_capability_next_action
    assert member.tool_capability_next_action.endswith(".")
    assert any(line == member.tool_capability_next_action for line in member.handoff.startup_instructions)
    assert len(status.next_action) <= 255 and status.next_action.endswith(".")


async def team_with_unconfirmed_delivery(
    db_session: AsyncSession,
) -> tuple[AgentTeamSetupService, FailingOnceCredentialSink, int, str]:
    """Apply the example team with one member's key delivery left uncertain."""

    manifest = AgentTeamMaster.model_validate(example_payload())
    for key in {
        member.default_model_binding_key for member in manifest.all_members
    }:
        db_session.add(
            AgentModelCatalogEntry(
                key=key,
                provider="configured-provider",
                configured_model_alias=key,
                reasoning_tier=2,
                context_tier="medium",
                modality_tags=["text"],
                cost_tier="medium",
                latency_tier="balanced",
                enabled=True,
                revision=1,
            )
        )
    await db_session.commit()
    sink = FailingOnceCredentialSink()
    service = AgentTeamSetupService(db_session, credential_sink=sink)
    plan = await service.plan(
        operator(),
        AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=0),
    )
    applied = await service.apply(
        operator(),
        AgentTeamApplyRequest(
            manifest=manifest,
            expected_topology_revision=0,
            plan_digest=plan.plan_digest,
            approved_action_ids=tuple(
                action.action_id for action in plan.actions
            ),
        ),
        command=AgentPlanningCommandContext(
            idempotency_key="agent-team-unconfirmed-delivery-seed",
            rationale="Leave one member's key delivery unconfirmed",
            correlation_id="agent-team-unconfirmed-delivery-seed",
        ),
    )
    assert applied.status == "blocked"
    assert sink.failed_actor_key is not None
    return service, sink, applied.resulting_topology_revision, sink.failed_actor_key


def payload_members(payload: dict[str, Any]) -> list[dict[str, Any]]:
    return [payload["controller"], *payload["workers"], *payload["verifiers"]]


def added_worker(payload: dict[str, Any], key: str) -> dict[str, Any]:
    worker = deepcopy(payload["workers"][0])
    worker.update(
        actor_key=key,
        actor_name=f"workchord-{key}",
        display_name="Added Worker Runtime",
        runtime_ref=f"runtime://{key}",
        credential_ref=f"agent-team-secure-sink/{key}",
    )
    payload["workers"].append(worker)
    return worker


@both_databases
@pytest.mark.asyncio
async def test_connect_adds_only_the_reviewed_agent_even_with_an_unavailable_saved_pin(
    db_session: AsyncSession, monkeypatch: pytest.MonkeyPatch,
) -> None:
    from app.services.identity_service import initialize_control_plane

    await initialize_control_plane(db_session)
    service, sink, revision, uncertain_key = await team_with_unconfirmed_delivery(db_session)
    topology = (await db_session.execute(select(AgentTeamTopology))).scalar_one()
    saved = json.loads(topology.manifest_payload)
    unavailable = added_worker(saved, "unconfigured-worker")
    unavailable["skill_package"]["version"] = "9.9.9"
    topology.manifest_payload = json.dumps(saved)
    topology.manifest_digest = AgentTeamMaster.model_validate(saved).digest()
    await db_session.commit()
    members = select(AgentTeamTopologyMember.__table__).order_by(AgentTeamTopologyMember.id)
    before = (await db_session.execute(members)).mappings().all()
    actor_ids = [row["actor_id"] for row in before]
    actors = select(AgentActor.__table__).where(AgentActor.id.in_(actor_ids)).order_by(AgentActor.id)
    bindings = select(AgentModelBinding.__table__).where(AgentModelBinding.actor_id.in_(actor_ids)).order_by(AgentModelBinding.id)
    actors_before = (await db_session.execute(actors)).mappings().all()
    bindings_before = (await db_session.execute(bindings)).mappings().all()
    delivered = sink.keys.copy()

    reviewer = deepcopy(saved["verifiers"][0])
    reviewer.update(
        actor_key="codex-verifier-1",
        actor_name="workchord-codex-verifier-1",
        display_name="Codex Reviewer 1",
        runtime_ref="runtime://codex/codex-verifier-1",
        credential_ref=f"{sink.reference}/codex-verifier-1",
    )
    request = {
        "topology_key": topology.topology_key,
        "expected_topology_revision": revision,
        "member": reviewer,
    }

    async def request_db():
        async with command_transaction(db_session):
            yield db_session

    monkeypatch.setitem(main_app.dependency_overrides, get_db, request_db)
    monkeypatch.setitem(main_app.dependency_overrides, get_agent_team_setup_service, lambda: service)
    admin_key = "isolated-connect-test-key"
    monkeypatch.setattr(get_settings(), "workchord_admin_api_key", admin_key)
    headers = {
        "Idempotency-Key": "connect-one-reviewer",
        "X-Agent-Rationale": "Connect the reviewed Codex reviewer",
        "X-Correlation-ID": "connect-one-reviewer",
    }
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=main_app), base_url="https://test", headers={"X-Admin-API-Key": admin_key},
    ) as client:
        missing_pin = {**reviewer["skill_package"], "version": "9.9.10"}
        invalid = {**request, "member": {**reviewer, "skill_package": missing_pin}}
        refused = await client.post("/api/agent/team-setup/connection/plan", json=invalid)
        assert refused.status_code == 409, refused.text
        detail = refused.json()["detail"]
        assert detail["code"] == "role_package_missing"
        assert detail["actor_key"] == reviewer["actor_key"]
        assert detail["actor_name"] == reviewer["actor_name"]
        assert detail["display_name"] == reviewer["display_name"]
        assert detail["package_name"] == missing_pin["name"]
        assert detail["package_version"] == "9.9.10"

        reviewed = await client.post("/api/agent/team-setup/connection/plan", json=request)
        assert reviewed.status_code == 200, reviewed.text
        plan = reviewed.json()
        assert plan["blocker_codes"] == []
        assert [warning["actor_key"] for warning in plan["warnings"]] == [uncertain_key]
        action, = plan["actions"]
        assert (action["operation"], action["actor_key"]) == ("create_member", reviewer["actor_key"])
        assert sink.keys == delivered
        assert (await db_session.execute(members)).mappings().all() == before

        apply = {**request, "plan_digest": plan["plan_digest"], "confirmed_action_id": action["action_id"]}
        wrong_action = {**apply, "confirmed_action_id": "create:someone-else"}
        rejected = await client.post("/api/agent/team-setup/connection/apply", json=wrong_action, headers=headers)
        assert rejected.status_code == 409, rejected.text
        assert rejected.json()["detail"]["code"] == "agent_team_unknown_action"
        applied = await client.post("/api/agent/team-setup/connection/apply", json=apply, headers=headers)
        assert applied.status_code == 200, applied.text
        receipt = applied.json()
        assert receipt["status"] == "completed" and receipt["resulting_topology_revision"] == revision + 1
        assert receipt["pending_action_ids"] == []
        assert [item["actor_key"] for item in receipt["receipts"]] == [reviewer["actor_key"]]

        replay = await client.post("/api/agent/team-setup/connection/apply", json=apply, headers=headers)
        assert replay.status_code == 200 and replay.json() == {**receipt, "replayed": True}
        stale = await client.post("/api/agent/team-setup/connection/plan", json=request)
        assert stale.status_code == 409 and stale.json()["detail"]["code"] == "agent_team_topology_revision_conflict"

    await db_session.refresh(topology)
    expected_reviewer = AgentTeamConnectPlanRequest.model_validate(request).member.model_dump(mode="json")
    assert json.loads(topology.manifest_payload) == {**saved, "verifiers": [*saved["verifiers"], expected_reviewer]}
    rows = (await db_session.execute(members)).mappings().all()
    assert [row for row in rows if row["actor_key"] != reviewer["actor_key"]] == before
    assert (await db_session.execute(actors)).mappings().all() == actors_before
    assert (await db_session.execute(bindings)).mappings().all() == bindings_before
    assert set(sink.keys) == {*delivered, reviewer["actor_key"]}
    assert all(sink.keys[key] == value for key, value in delivered.items())
    assert "pmag_" not in applied.text


@both_databases
@pytest.mark.asyncio
async def test_connect_bootstraps_one_pm_and_then_adds_a_worker(db_session: AsyncSession) -> None:
    master = AgentTeamMaster.model_validate(example_payload())
    await _catalog_for(db_session, master)
    sink = CapturingCredentialSink()
    service = AgentTeamSetupService(db_session, credential_sink=sink)
    admin = operator()

    async def connect(member, revision):
        request = AgentTeamConnectPlanRequest(
            topology_key=master.topology_key, expected_topology_revision=revision, member=member,
        )
        plan = await service.plan_connection(admin, request, server_url=master.server_url)
        action, = plan.actions
        return await service.apply_connection(
            admin,
            AgentTeamConnectApplyRequest(
                **request.model_dump(), plan_digest=plan.plan_digest, confirmed_action_id=action.action_id,
            ),
            command=AgentPlanningCommandContext(
                idempotency_key=f"connect-{member.actor_key}",
                rationale="Connect one agent to the team",
                correlation_id=f"connect-{member.actor_key}",
            ),
            server_url=master.server_url,
        )

    with pytest.raises(AgentTeamSetupConflictError) as refusal:
        await connect(master.workers[0], 0)
    assert refusal.value.code == "agent_team_initial_controller_required"

    bootstrap = await connect(master.controller, 0)
    assert bootstrap.status == "completed" and bootstrap.resulting_topology_revision == 1
    status = await service.status(admin, topology_key=master.topology_key)
    assert [member.actor_key for member in status.members] == [master.controller.actor_key]
    assert not status.runtime_ready
    points = await service.starting_points(admin, server_url=master.server_url, topology_key=master.topology_key)
    assert points["current"]["workers"] == points["current"]["verifiers"] == []
    assert points["template"]["workers"]
    assert {item["role"] for item in points["role_packages"]} == {"pm", "worker", "verifier"}
    assert {"role": "pm", **master.controller.skill_package.model_dump()} in points["role_packages"]
    assert set(sink.keys) == {master.controller.actor_key}

    worker = await connect(master.workers[0], 1)
    assert worker.status == "completed" and worker.resulting_topology_revision == 2
    points = await service.starting_points(admin, server_url=master.server_url, topology_key=master.topology_key)
    assert points["current"]["controller"] == master.controller.model_dump(mode="json")
    assert points["current"]["workers"] == [master.workers[0].model_dump(mode="json")]
    assert not points["current"]["verifiers"]


@both_databases
@pytest.mark.asyncio
async def test_named_teams_keep_their_handoffs_and_remove_only_the_reviewed_waiting_member(db_session):
    master = AgentTeamMaster.model_validate(example_payload())
    await _catalog_for(db_session, master)
    sink = CapturingCredentialSink()
    service = AgentTeamSetupService(db_session, credential_sink=sink)
    admin = operator()

    async def connect(team_key, member, revision, name=None):
        actor_name = f"{team_key}-{member.actor_key}"
        request = AgentTeamConnectPlanRequest(
            topology_key=team_key, expected_topology_revision=revision, team_display_name=name,
            member=member.model_copy(update={
                "actor_name": actor_name, "runtime_ref": f"runtime://{actor_name}",
                "credential_ref": f"{sink.reference}/{actor_name}",
            }),
        )
        plan = await service.plan_connection(admin, request, server_url=master.server_url)
        apply = AgentTeamConnectApplyRequest(
            **request.model_dump(), plan_digest=plan.plan_digest, confirmed_action_id=plan.actions[0].action_id,
        )
        command = AgentPlanningCommandContext(
            idempotency_key=actor_name, rationale="Connect a member", correlation_id=actor_name,
        )
        receipt = await service.apply_connection(admin, apply, command=command, server_url=master.server_url)
        replay = await service.apply_connection(admin, apply, command=command, server_url=master.server_url)
        assert replay.replayed and replay.apply_id == receipt.apply_id
        return receipt

    await connect("support", master.controller, 0, "Support")
    before = await service.status(admin, topology_key="support")
    renamed = await service.rename_team(admin, "support", AgentTeamRename(
        display_name=" Service Desk ", expected_name_revision=1,
    ))
    assert renamed.display_name == "Service Desk" and renamed.name_revision == 2
    after = await service.status(admin, topology_key="support")
    assert after.topology_revision == before.topology_revision
    assert after.members[0].handoff == before.members[0].handoff
    with pytest.raises(AgentTeamSetupConflictError, match="name changed"):
        await service.rename_team(admin, "support", AgentTeamRename(display_name="Stale", expected_name_revision=1))
    assert (await service.preview_waiting_removal("support", master.controller.actor_key)).blocker == "primary_pm"

    await connect("delivery", master.controller, 0, "Delivery")
    worker = master.workers[0]
    removed = await connect("support", worker, 1)
    revoked_key = sink.keys[worker.actor_key]
    retained = await connect("delivery", worker, 1)
    retained_key = sink.keys[worker.actor_key]
    preview = await service.preview_waiting_removal("support", worker.actor_key)
    with pytest.raises(AgentTeamSetupConflictError, match="team changed"):
        await service.remove_waiting_member(admin, "delivery", worker.actor_key, preview.revision)
    await service.remove_waiting_member(admin, "support", worker.actor_key, preview.revision)
    await service.remove_waiting_member(admin, "support", worker.actor_key, preview.revision)
    points = await service.starting_points(admin, server_url=master.server_url, topology_key="support")
    assert points["current"]["workers"] == []
    assert points["topology_revision"] == 3
    points["current"]["readiness_policy"]["maximum_runtime_staleness_seconds"] = 900
    revised = AgentTeamMaster.model_validate(points["current"])
    plan = await service.plan(admin, AgentTeamPlanRequest(
        manifest=revised, expected_topology_revision=3, review_team_settings=True,
    ))
    assert all(action.operation != "disable_member" for action in plan.actions)
    edited = await service.apply(admin, AgentTeamApplyRequest(
        manifest=revised, expected_topology_revision=3, review_team_settings=True,
        plan_digest=plan.plan_digest, approved_action_ids=("update-team-settings",),
    ), command=AgentPlanningCommandContext(
        idempotency_key="after-removal", rationale="Adjust team readiness", correlation_id="after-removal",
    ))
    assert edited.status == "completed"
    points = await service.starting_points(admin, server_url=master.server_url, topology_key="support")
    assert points["current"]["workers"] == []
    assert points["current"]["readiness_policy"]["maximum_runtime_staleness_seconds"] == 900
    history = await db_session.get(AgentActor, removed.receipts[0].target_actor_id)
    assert history is not None and history.lifecycle_state == "disabled"
    assert await AgentService(db_session).authenticate_onboarding(revoked_key) is None
    other = await AgentService(db_session).authenticate_onboarding(retained_key)
    assert other is not None and other.id == retained.receipts[0].target_actor_id
    assert [(team.topology_key, team.display_name) for team in await service.list_setup_targets()] == [
        ("support", "Service Desk"), ("delivery", "Delivery"),
    ]
    before_connect = await service.preview_waiting_removal("delivery", worker.actor_key)
    delivery = await service.status(admin, topology_key="delivery")
    handoff = next(row.handoff for row in delivery.members if row.actor_key == worker.actor_key)
    assert handoff is not None
    await db_session.commit()
    await service.acknowledge_runtime(retained_key, AgentTeamRuntimeAcknowledgement(
        topology_key=handoff.topology_key, topology_revision=handoff.topology_revision,
        actor_key=handoff.actor_key, role=handoff.role, skill_package=handoff.skill_package,
        profile_revision=handoff.profile_revision, model_binding_revisions=handoff.model_binding_revisions,
        server_features=handoff.required_server_features, supported_assignment_modes=handoff.supported_assignment_modes,
        runtime_instance_id=handoff.runtime_instance_id,
    ))
    with pytest.raises(AgentTeamSetupConflictError, match="team changed"):
        await service.remove_waiting_member(admin, "delivery", worker.actor_key, before_connect.revision)
    assert (await service.preview_waiting_removal("delivery", worker.actor_key)).blocker == "connected"


@both_databases
@pytest.mark.asyncio
async def test_team_settings_are_independently_reviewed_and_applied(db_session):
    saved, service, admin = await _apply_example(db_session, example_payload(), "setup-settings")
    payload = saved.model_dump(mode="json")
    payload["readiness_policy"]["maximum_runtime_staleness_seconds"] = 900
    payload["workers"][0]["display_name"] = "Specialist"
    proposed = AgentTeamMaster.model_validate(payload)

    async def apply_change(revision, operation, command_key):
        plan = await service.plan(admin, AgentTeamPlanRequest(
            manifest=proposed, expected_topology_revision=revision, review_team_settings=True,
        ))
        settings = next(action for action in plan.actions if action.operation == "update_team_settings")
        assert settings.before["readiness_policy"]["maximum_runtime_staleness_seconds"] == 300
        action = next(action for action in plan.actions if action.operation == operation)
        result = await service.apply(admin, AgentTeamApplyRequest(
            manifest=proposed, expected_topology_revision=revision, plan_digest=plan.plan_digest,
            review_team_settings=True, approved_action_ids=(action.action_id,),
        ), command=AgentPlanningCommandContext(
            idempotency_key=command_key, rationale="Apply the selected change", correlation_id=command_key,
        ))
        assert result.receipts[0].operation == operation
        assert result.receipts[0].status == "applied"
        return await service.starting_points(admin, server_url=saved.server_url, topology_key=saved.topology_key)

    partial = await apply_change(1, "update_member", "review-member")
    assert partial["current"]["workers"][0]["display_name"] == "Specialist"
    assert partial["current"]["readiness_policy"]["maximum_runtime_staleness_seconds"] == 300
    completed = await apply_change(2, "update_team_settings", "review-readiness")
    assert completed["current"]["readiness_policy"]["maximum_runtime_staleness_seconds"] == 900
    legacy = await service.plan(admin, AgentTeamPlanRequest(manifest=proposed, expected_topology_revision=3))
    assert all(action.operation != "update_team_settings" for action in legacy.actions)


@pytest.mark.asyncio
async def test_connect_refuses_stored_payload_for_a_different_team(db_session: AsyncSession) -> None:
    manifest, service, admin, topology, runs = await _named_team(db_session, "connect-wrong-stored-team")
    topology.manifest_payload = json.dumps({**manifest.model_dump(mode="json"), "topology_key": "wrong-team"})
    await db_session.commit()
    worker = added_worker(manifest.model_dump(mode="json"), "extra-worker")
    request = AgentTeamConnectPlanRequest(
        topology_key=manifest.topology_key, expected_topology_revision=topology.revision, member=worker,
    )
    with pytest.raises(AgentTeamSetupConflictError) as refusal:
        await service.plan_connection(admin, request, server_url=manifest.server_url)
    assert refusal.value.code == "agent_team_stored_manifest_invalid"
    await _assert_dry_run_changed_nothing(db_session, topology, runs)


@both_databases
@pytest.mark.asyncio
async def test_unrelated_unconfirmed_delivery_warns_without_blocking(
    db_session: AsyncSession,
) -> None:
    service, sink, revision, stuck_key = await team_with_unconfirmed_delivery(
        db_session
    )
    payload = example_payload()
    stuck = next(
        member
        for member in payload_members(payload)
        if member["actor_key"] == stuck_key
    )
    added = added_worker(payload, "added-worker")
    manifest = AgentTeamMaster.model_validate(payload)

    plan = await service.plan(
        operator(),
        AgentTeamPlanRequest(
            manifest=manifest,
            expected_topology_revision=revision,
        ),
    )

    assert "credential_delivery_uncertain" not in plan.blocker_codes
    assert [warning.model_dump() for warning in plan.warnings] == [
        {
            "code": "credential_delivery_uncertain",
            "actor_key": stuck_key,
            "actor_name": stuck["actor_name"],
            "display_name": stuck["display_name"],
            "scopes": None,
        }
    ]
    # The warning is covered by the plan digest.
    assert plan.plan_digest == agent_team_setup_digest(
        plan.model_dump(mode="json", exclude={"plan_digest"})
    )
    actions = {action.actor_key: action for action in plan.actions}
    assert actions[stuck_key].operation == "no_change"
    assert actions[stuck_key].blocker_code is None
    create = actions[added["actor_key"]]
    assert create.operation == "create_member"
    assert create.blocker_code is None

    applied = await service.apply(
        operator(),
        AgentTeamApplyRequest(
            manifest=manifest,
            expected_topology_revision=revision,
            plan_digest=plan.plan_digest,
            approved_action_ids=(create.action_id,),
        ),
        command=AgentPlanningCommandContext(
            idempotency_key="agent-team-unrelated-unconfirmed-delivery",
            rationale="Add a worker beside a member awaiting recovery",
            correlation_id="agent-team-unrelated-unconfirmed-delivery",
        ),
    )
    assert [receipt.status for receipt in applied.receipts] == ["applied"]
    assert added["actor_key"] in sink.keys
    stuck_record = (
        await db_session.execute(
            select(AgentTeamTopologyMember).where(
                AgentTeamTopologyMember.actor_key == stuck_key
            )
        )
    ).scalar_one()
    assert stuck_record.credential_delivery_state == "uncertain"


@both_databases
@pytest.mark.asyncio
async def test_plan_without_warnings_keeps_its_digest_without_the_warnings_key(
    db_session: AsyncSession,
) -> None:
    service, _, revision, stuck_key = await team_with_unconfirmed_delivery(
        db_session
    )
    payload = example_payload()
    # Changing the stuck member blocks the plan instead of warning about it.
    next(
        member
        for member in payload_members(payload)
        if member["actor_key"] == stuck_key
    )["display_name"] = "Renamed Runtime"
    plan = await service.plan(
        operator(),
        AgentTeamPlanRequest(
            manifest=AgentTeamMaster.model_validate(payload),
            expected_topology_revision=revision,
        ),
    )

    assert plan.warnings == ()
    # The digest is computed exactly as it was before plans carried warnings,
    # so a plan read before an upgrade still matches after it.
    assert plan.plan_digest == agent_team_setup_digest(
        plan.model_dump(mode="json", exclude={"plan_digest", "warnings"})
    )
    assert plan.plan_digest != agent_team_setup_digest(
        plan.model_dump(mode="json", exclude={"plan_digest"})
    )


@both_databases
@pytest.mark.asyncio
async def test_plan_changing_unconfirmed_member_stays_blocked(
    db_session: AsyncSession,
) -> None:
    service, _, revision, stuck_key = await team_with_unconfirmed_delivery(
        db_session
    )
    payload = example_payload()
    added_worker(payload, "added-worker")
    next(
        member
        for member in payload_members(payload)
        if member["actor_key"] == stuck_key
    )["display_name"] = "Renamed Runtime"

    plan = await service.plan(
        operator(),
        AgentTeamPlanRequest(
            manifest=AgentTeamMaster.model_validate(payload),
            expected_topology_revision=revision,
        ),
    )

    assert "credential_delivery_uncertain" in plan.blocker_codes
    assert plan.warnings == ()
    stuck_action = next(
        action for action in plan.actions if action.actor_key == stuck_key
    )
    assert stuck_action.operation == "replace_member"
    assert stuck_action.blocker_code == "credential_delivery_uncertain"


@both_databases
@pytest.mark.asyncio
@pytest.mark.parametrize("reference", ["credential_ref", "runtime_ref"])
async def test_plan_depending_on_unconfirmed_member_reference_is_blocked(
    db_session: AsyncSession,
    reference: str,
) -> None:
    service, _, revision, stuck_key = await team_with_unconfirmed_delivery(
        db_session
    )
    payload = example_payload()
    stuck = next(
        member
        for member in payload_members(payload)
        if member["actor_key"] == stuck_key
    )
    added = added_worker(payload, "added-worker")
    # The added member takes over the stuck member's reference, which the
    # stuck member gives up in the same draft.
    added[reference] = stuck[reference]
    stuck[reference] = (
        f"agent-team-secure-sink/{stuck_key}-moved"
        if reference == "credential_ref"
        else f"runtime://{stuck_key}-moved"
    )

    plan = await service.plan(
        operator(),
        AgentTeamPlanRequest(
            manifest=AgentTeamMaster.model_validate(payload),
            expected_topology_revision=revision,
        ),
    )

    assert "credential_delivery_uncertain" in plan.blocker_codes
    assert plan.warnings == ()
    dependent = next(
        action
        for action in plan.actions
        if action.actor_key == added["actor_key"]
    )
    assert dependent.operation == "blocked"
    assert dependent.blocker_code == "credential_delivery_uncertain"


async def _catalog_for(db_session: AsyncSession, manifest: AgentTeamMaster) -> None:
    for binding_key in {k for member in manifest.all_members for k in member.model_binding_keys}:
        db_session.add(AgentModelCatalogEntry(
            key=binding_key, provider="configured-provider", configured_model_alias=binding_key,
            reasoning_tier=2, context_tier="medium", modality_tags=["text"], cost_tier="medium",
            latency_tier="balanced", enabled=True, revision=1,
        ))
    await db_session.commit()


@both_databases
@pytest.mark.asyncio
async def test_a_member_on_a_persons_profile_is_refused_by_validation_plan_and_apply(
    db_session: AsyncSession,
) -> None:
    from app.models.team_member import TeamMemberProfile

    payload = example_payload()
    payload["workers"][0]["profile_key"] = "human-backend-engineer"
    manifest = AgentTeamMaster.model_validate(payload)
    await _catalog_for(db_session, manifest)
    service = AgentTeamSetupService(db_session, credential_sink=CapturingCredentialSink())
    person_member = manifest.workers[0]

    validation = await service.validate(operator(), AgentTeamManifestRequest(manifest=manifest))
    assert validation.valid is False
    assert "agent_profile_is_person" in validation.blocker_codes

    plan = await service.plan(operator(), AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=0))
    assert "agent_profile_is_person" in plan.blocker_codes
    actions = {action.actor_key: action for action in plan.actions}
    assert actions[person_member.actor_key].operation == "blocked"
    assert actions[person_member.actor_key].blocker_code == "agent_profile_is_person"
    # Only that member is held back; the rest of the team can still be created.
    assert {key: action.operation for key, action in actions.items() if key != person_member.actor_key} == {
        key: "create_member" for key in actions if key != person_member.actor_key
    }
    assert plan.warnings == ()

    with pytest.raises(AgentTeamSetupConflictError) as refused:
        await service._resolve_profile(person_member)
    detail = refused.value.detail()
    assert detail["code"] == "agent_profile_is_person"
    assert detail["profile_key"] == "human-backend-engineer"
    assert detail["next_step"]["kind"] == "use_agent_or_hybrid_profile"
    # The person's preset is not created on the way to the refusal.
    assert (await db_session.execute(select(TeamMemberProfile).where(
        TeamMemberProfile.seed_key == "human-backend-engineer"))).scalar_one_or_none() is None


@both_databases
@pytest.mark.asyncio
async def test_an_existing_link_to_a_persons_profile_is_kept_and_named_in_a_plan_warning(
    db_session: AsyncSession,
) -> None:
    from app.models.team_member import TeamMemberProfile

    manifest, service, admin = await _apply_example(db_session, example_payload(), "person-profile-existing-link")
    worker = manifest.workers[0]
    # The worker's profile became a person's before such changes were refused.
    profile = (await db_session.execute(select(TeamMemberProfile).where(
        TeamMemberProfile.seed_key == worker.profile_key))).scalar_one()
    profile.profile_kind = "human"
    await db_session.commit()
    actor = (await db_session.execute(select(AgentActor).where(AgentActor.name == worker.actor_name))).scalar_one()
    assert actor.profile_id == profile.id

    validation = await service.validate(admin, AgentTeamManifestRequest(manifest=manifest))
    assert "agent_profile_is_person" not in validation.blocker_codes
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=1))
    assert "agent_profile_is_person" not in plan.blocker_codes
    assert all(action.blocker_code != "agent_profile_is_person" for action in plan.actions)
    assert [warning.model_dump() for warning in plan.warnings] == [{
        "code": "agent_profile_is_person", "actor_key": worker.actor_key,
        "actor_name": worker.actor_name, "display_name": worker.display_name, "scopes": None,
    }]
    # The actor that already has the link keeps it; any other actor would be a new link.
    assert (await service._resolve_profile(worker, linked_actor=actor)).id == profile.id
    with pytest.raises(AgentTeamSetupConflictError) as refused:
        await service._resolve_profile(worker)
    assert refused.value.code == "agent_profile_is_person"


async def _worker_actor(db_session: AsyncSession, manifest: AgentTeamMaster) -> AgentActor:
    worker = manifest.workers[0]
    return (await db_session.execute(select(AgentActor).where(AgentActor.name == worker.actor_name))).scalar_one()


async def _grant_extras(db_session: AsyncSession, actor: AgentActor, *extras: str) -> None:
    from app.schemas.agent_team_setup import ROLE_SCOPE_PRESETS
    # An owner granted these on top of the preset after the team was applied.
    actor.scopes = json.dumps([*ROLE_SCOPE_PRESETS["worker-v1"], *extras])
    actor.queue_revision += 1
    await db_session.commit()


def _renamed_worker(manifest: AgentTeamMaster, name: str) -> AgentTeamMaster:
    payload = manifest.model_dump(mode="json")
    payload["workers"][0]["display_name"] = name
    return AgentTeamMaster.model_validate(payload)


async def _apply_plan(
    service: AgentTeamSetupService, manifest: AgentTeamMaster, revision: int, key: str,
    approve: tuple[str, ...], confirm: tuple[str, ...] = (),
):
    plan = await service.plan(operator(), AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=revision))
    return await service.apply(
        operator(),
        AgentTeamApplyRequest(
            manifest=manifest, expected_topology_revision=revision, plan_digest=plan.plan_digest,
            approved_action_ids=approve, confirmed_action_ids=confirm,
        ),
        command=AgentPlanningCommandContext(idempotency_key=key, rationale="Re-apply the team setup", correlation_id=key),
    )


async def _extra_scope_audits(db_session: AsyncSession) -> list[tuple[str, list[str], str]]:
    from app.models.identity import CommandAudit
    rows = (await db_session.scalars(select(CommandAudit).where(CommandAudit.action.in_(
        ["agent_extra_scopes_kept", "agent_extra_scopes_revoked"])).order_by(CommandAudit.id))).all()
    return [(row.action, row.details["scopes"], row.details["reason"]) for row in rows]


@both_databases
@pytest.mark.asyncio
async def test_reapply_keeps_non_privileged_extras_and_reports_them_in_the_plan(
    db_session: AsyncSession,
) -> None:
    from app.schemas.agent_team_setup import ROLE_SCOPE_PRESETS
    from app.services.agent_service import actor_scopes

    manifest, service, admin = await _apply_example(db_session, example_payload(), "extra-scopes-non-privileged")
    worker = manifest.workers[0]
    actor = await _worker_actor(db_session, manifest)
    await _grant_extras(db_session, actor, "tasks:read", "admin:read")

    # Unchanged team: the extras are not drift; a note names them and only an explicit action revokes them.
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=1))
    assert "actor_scope_mismatch" not in plan.blocker_codes
    by_id = {action.action_id: action for action in plan.actions}
    assert by_id[f"no-change-{worker.actor_key}"].operation == "no_change"
    assert f"keep-extra-scopes-{worker.actor_key}" not in by_id
    revoke = by_id[f"revoke-extra-scopes-{worker.actor_key}"]
    assert (revoke.operation, revoke.before, revoke.after) == (
        "revoke_extra_scopes", {"scopes": ["admin:read", "tasks:read"]}, {"scopes": []})
    assert revoke.requires_explicit_confirmation and revoke.authority_change
    assert [(warning.code, warning.actor_key, warning.scopes) for warning in plan.warnings] == [
        ("keep_extra_scopes", worker.actor_key, ("admin:read", "tasks:read"))]
    status = await service.status(admin, topology_key=manifest.topology_key)
    member = next(item for item in status.members if item.actor_key == worker.actor_key)
    assert "actor_scope_mismatch" not in member.blocker_codes

    # A changed member is rewritten from its preset and keeps the extras without a confirmation.
    renamed = _renamed_worker(manifest, "Renamed worker")
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=renamed, expected_topology_revision=1))
    update = next(action for action in plan.actions if action.actor_key == worker.actor_key)
    assert update.operation == "update_member"
    assert not update.requires_explicit_confirmation
    assert {action.operation for action in plan.actions if action.actor_key == worker.actor_key} == {
        "update_member", "revoke_extra_scopes"}
    applied = await _apply_plan(service, renamed, 1, "extra-scopes-non-privileged-update", (update.action_id,))
    # Leaving the optional revoke unapproved is not unfinished work.
    assert applied.status == "completed"
    assert applied.pending_action_ids == ()
    await db_session.refresh(actor)
    assert actor_scopes(actor) == [*ROLE_SCOPE_PRESETS["worker-v1"], "admin:read", "tasks:read"]
    assert actor.display_name == "Renamed worker"
    assert await _extra_scope_audits(db_session) == [
        ("agent_extra_scopes_kept", ["admin:read", "tasks:read"], "update_member")]


@both_databases
@pytest.mark.asyncio
async def test_privileged_extras_are_dropped_and_audited_unless_the_plan_confirms_keeping_them(
    db_session: AsyncSession,
) -> None:
    from app.models.agent import TaskEvent
    from app.schemas.agent_team_setup import ROLE_SCOPE_PRESETS
    from app.services.agent_service import actor_scopes

    manifest, service, admin = await _apply_example(db_session, example_payload(), "extra-scopes-privileged")
    worker = manifest.workers[0]
    preset = list(ROLE_SCOPE_PRESETS["worker-v1"])
    actor = await _worker_actor(db_session, manifest)
    await _grant_extras(db_session, actor, "tasks:read", "tasks:write", "admin")
    keep_id = f"keep-extra-scopes-{worker.actor_key}"
    update_id = f"safe-update-{worker.actor_key}"

    renamed = _renamed_worker(manifest, "Renamed worker")
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=renamed, expected_topology_revision=1))
    by_id = {action.action_id: action for action in plan.actions}
    assert by_id[update_id].operation == "update_member"
    keep = by_id[keep_id]
    assert (keep.operation, keep.before, keep.after) == (
        "keep_extra_scopes", {"scopes": ["admin", "tasks:write"]}, {"scopes": ["admin", "tasks:write"]})
    assert keep.requires_explicit_confirmation and keep.authority_change
    assert by_id[f"revoke-extra-scopes-{worker.actor_key}"].before == {"scopes": ["admin", "tasks:read", "tasks:write"]}
    assert [(warning.code, warning.scopes) for warning in plan.warnings] == [
        ("keep_extra_scopes", ("tasks:read",)), ("privileged_extra_scopes", ("admin", "tasks:write"))]

    # Applied without the keep action: the privileged extras drop and are reported.
    applied = await _apply_plan(service, renamed, 1, "extra-scopes-privileged-dropped", (update_id,))
    assert applied.status == "completed"
    await db_session.refresh(actor)
    assert actor_scopes(actor) == [*preset, "tasks:read"]
    assert await _extra_scope_audits(db_session) == [
        ("agent_extra_scopes_kept", ["tasks:read"], "update_member"),
        ("agent_extra_scopes_revoked", ["admin", "tasks:write"], "privileged_keep_not_confirmed"),
    ]
    events = [json.loads(event.payload) for event in (await db_session.scalars(select(TaskEvent).where(
        TaskEvent.event_type == "agent.team_setup_action"))).all()]
    update_event = next(event for event in events if event["action_id"] == update_id)
    assert update_event["kept_extra_scopes"] == ["tasks:read"]
    assert update_event["dropped_extra_scopes"] == ["admin", "tasks:write"]

    # Approved but not confirmed: the keep is refused and the extras still drop.
    await _grant_extras(db_session, actor, "tasks:read", "tasks:write", "admin")
    renamed_again = _renamed_worker(manifest, "Renamed worker again")
    unconfirmed = await _apply_plan(
        service, renamed_again, 2, "extra-scopes-privileged-unconfirmed", (update_id, keep_id))
    receipts = {receipt.action_id: receipt for receipt in unconfirmed.receipts}
    assert receipts[keep_id].status == "blocked"
    assert receipts[keep_id].blocker_code == "explicit_confirmation_required"
    await db_session.refresh(actor)
    assert actor_scopes(actor) == [*preset, "tasks:read"]

    # Confirmed in the plan: the privileged extras are kept, and that is audited too.
    await _grant_extras(db_session, actor, "tasks:read", "tasks:write", "admin")
    renamed_third = _renamed_worker(manifest, "Renamed worker third")
    confirmed = await _apply_plan(
        service, renamed_third, 3, "extra-scopes-privileged-confirmed", (update_id, keep_id), (keep_id,))
    assert confirmed.status == "completed"
    assert {receipt.action_id: receipt.status for receipt in confirmed.receipts} == {
        update_id: "applied", keep_id: "applied"}
    await db_session.refresh(actor)
    assert actor_scopes(actor) == [*preset, "admin", "tasks:read", "tasks:write"]
    assert (await _extra_scope_audits(db_session))[-1] == (
        "agent_extra_scopes_kept", ["admin", "tasks:read", "tasks:write"], "update_member")


@both_databases
@pytest.mark.asyncio
async def test_extras_are_removed_only_by_the_confirmed_revoke_action(
    db_session: AsyncSession,
) -> None:
    from app.models.identity import CommandAudit
    from app.schemas.agent_team_setup import ROLE_SCOPE_PRESETS
    from app.services.agent_service import actor_scopes

    manifest, service, admin = await _apply_example(db_session, example_payload(), "extra-scopes-revoke")
    worker = manifest.workers[0]
    actor = await _worker_actor(db_session, manifest)
    await _grant_extras(db_session, actor, "admin:read", "tasks:write")
    revoke_id = f"revoke-extra-scopes-{worker.actor_key}"

    unconfirmed = await _apply_plan(service, manifest, 1, "extra-scopes-revoke-unconfirmed", (revoke_id,))
    assert unconfirmed.status == "blocked"
    assert unconfirmed.receipts[0].blocker_code == "explicit_confirmation_required"
    await db_session.refresh(actor)
    assert "tasks:write" in actor_scopes(actor) and "admin:read" in actor_scopes(actor)

    revoked = await _apply_plan(service, manifest, 1, "extra-scopes-revoke-confirmed", (revoke_id,), (revoke_id,))
    # The plan also offered the update that drops the unconfirmed tasks:write; it was left unapproved.
    assert revoked.status == "partial"
    assert revoked.pending_action_ids == (f"no-change-{worker.actor_key}",)
    assert [(receipt.action_id, receipt.status) for receipt in revoked.receipts] == [(revoke_id, "applied")]
    await db_session.refresh(actor)
    assert actor_scopes(actor) == list(ROLE_SCOPE_PRESETS["worker-v1"])
    assert await _extra_scope_audits(db_session) == [
        ("agent_extra_scopes_revoked", ["admin:read", "tasks:write"], "revoke_extra_scopes")]
    # Losing admin:read is audited the way any revocation of it is.
    assert (await db_session.scalars(select(CommandAudit.action).where(
        CommandAudit.action == "agent_admin_read_revoked"))).all() == ["agent_admin_read_revoked"]
    # Nothing is left to report or revoke.
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=2))
    assert plan.warnings == ()
    assert {action.operation for action in plan.actions} == {"no_change"}


@both_databases
@pytest.mark.asyncio
async def test_keeping_and_revoking_the_same_extras_together_is_refused(
    db_session: AsyncSession,
) -> None:
    manifest, service, _ = await _apply_example(db_session, example_payload(), "extra-scopes-contradiction")
    worker = manifest.workers[0]
    actor = await _worker_actor(db_session, manifest)
    await _grant_extras(db_session, actor, "tasks:write")
    renamed = _renamed_worker(manifest, "Renamed worker")
    both = (f"keep-extra-scopes-{worker.actor_key}", f"revoke-extra-scopes-{worker.actor_key}")
    with pytest.raises(AgentTeamSetupConflictError) as refused:
        await _apply_plan(service, renamed, 1, "extra-scopes-contradiction-apply", (f"safe-update-{worker.actor_key}", *both), both)
    assert refused.value.code == "agent_team_extra_scopes_conflict"
    await db_session.refresh(actor)
    assert "tasks:write" in json.loads(actor.scopes)


@both_databases
@pytest.mark.asyncio
async def test_adoption_keeps_read_extras_and_drops_unconfirmed_privileged_ones(
    db_session: AsyncSession,
) -> None:
    from app.schemas.agent_team_setup import ROLE_SCOPE_PRESETS
    from app.services.agent_service import actor_scopes

    manifest = AgentTeamMaster.model_validate(example_payload())
    await _catalog_for(db_session, manifest)
    worker = manifest.workers[0]
    preset = list(ROLE_SCOPE_PRESETS["worker-v1"])
    existing = AgentActor(
        name=worker.actor_name, display_name="Existing worker", api_key_hash=hash_api_key("existing-worker-key"),
        scopes=json.dumps([*preset, "admin", "planning:read"]), enabled=True, lifecycle_state="active",
        role="worker", queue_revision=1,
    )
    db_session.add(existing)
    await db_session.commit()
    service = AgentTeamSetupService(db_session, credential_sink=CapturingCredentialSink())

    plan = await service.plan(operator(), AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=0))
    assert [action.operation for action in plan.actions if action.actor_key == worker.actor_key] == [
        "adopt_member", "keep_extra_scopes", "revoke_extra_scopes"]
    member_actions = [action for action in plan.actions if action.operation not in {"keep_extra_scopes", "revoke_extra_scopes"}]
    applied = await service.apply(
        operator(),
        AgentTeamApplyRequest(
            manifest=manifest, expected_topology_revision=0, plan_digest=plan.plan_digest,
            approved_action_ids=tuple(action.action_id for action in member_actions),
            confirmed_action_ids=tuple(
                action.action_id for action in member_actions if action.requires_explicit_confirmation),
        ),
        command=AgentPlanningCommandContext(
            idempotency_key="extra-scopes-adoption", rationale="Adopt the existing worker",
            correlation_id="extra-scopes-adoption"),
    )
    assert applied.status == "completed"
    await db_session.refresh(existing)
    assert actor_scopes(existing) == [*preset, "planning:read"]
    assert await _extra_scope_audits(db_session) == [
        ("agent_extra_scopes_kept", ["planning:read"], "adopt_member"),
        ("agent_extra_scopes_revoked", ["admin"], "privileged_keep_not_confirmed"),
    ]


async def _member_status_blockers(service: AgentTeamSetupService, admin: AgentActor, manifest: AgentTeamMaster,
                                  actor_key: str) -> tuple[str, ...]:
    status = await service.status(admin, topology_key=manifest.topology_key)
    return next(item for item in status.members if item.actor_key == actor_key).blocker_codes


@both_databases
@pytest.mark.asyncio
async def test_an_unchanged_members_unconfirmed_privileged_extras_are_dropped_by_its_confirmed_update(
    db_session: AsyncSession,
) -> None:
    from app.models.agent import TaskEvent
    from app.schemas.agent_team_setup import ROLE_SCOPE_PRESETS
    from app.services.agent_service import actor_scopes

    manifest, service, admin = await _apply_example(db_session, example_payload(), "extra-scopes-unchanged-dropped")
    worker = manifest.workers[0]
    preset = list(ROLE_SCOPE_PRESETS["worker-v1"])
    actor = await _worker_actor(db_session, manifest)
    await _grant_extras(db_session, actor, "admin", "tasks:read", "tasks:write")
    member_id = f"no-change-{worker.actor_key}"
    keep_id = f"keep-extra-scopes-{worker.actor_key}"

    # The manifest is unchanged, yet privileged extras nobody confirmed are drift: the member's action
    # becomes an update that needs confirmation, and keeping them is offered beside it.
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=1))
    by_id = {action.action_id: action for action in plan.actions}
    update = by_id[member_id]
    assert update.operation == "update_member"
    assert update.requires_explicit_confirmation and update.authority_change
    assert by_id[keep_id].before == {"scopes": ["admin", "tasks:write"]}
    assert by_id[keep_id].requires_explicit_confirmation and by_id[keep_id].authority_change
    assert [(warning.code, warning.scopes) for warning in plan.warnings] == [
        ("keep_extra_scopes", ("tasks:read",)), ("privileged_extra_scopes", ("admin", "tasks:write"))]
    assert "actor_scope_mismatch" in await _member_status_blockers(service, admin, manifest, worker.actor_key)

    # An apply that leaves the update unapproved keeps nothing silently: it reports the update as pending.
    unrelated = await _apply_plan(
        service, manifest, 1, "extra-scopes-unchanged-unrelated", (f"no-change-{manifest.controller.actor_key}",))
    assert unrelated.status == "partial"
    assert member_id in unrelated.pending_action_ids

    # Approved but not confirmed: nothing changes.
    blocked = await _apply_plan(service, manifest, 1, "extra-scopes-unchanged-unconfirmed", (member_id,))
    assert blocked.status == "blocked"
    await db_session.refresh(actor)
    assert "admin" in actor_scopes(actor)

    # Confirmed without the keep: the privileged extras drop and are audited; the read extra stays.
    applied = await _apply_plan(service, manifest, 1, "extra-scopes-unchanged-update", (member_id,), (member_id,))
    assert applied.status == "completed"
    await db_session.refresh(actor)
    assert actor_scopes(actor) == [*preset, "tasks:read"]
    assert await _extra_scope_audits(db_session) == [
        ("agent_extra_scopes_kept", ["tasks:read"], "update_member"),
        ("agent_extra_scopes_revoked", ["admin", "tasks:write"], "privileged_keep_not_confirmed"),
    ]
    events = [json.loads(event.payload) for event in (await db_session.scalars(select(TaskEvent).where(
        TaskEvent.event_type == "agent.team_setup_action"))).all()]
    assert next(event for event in events if event["action_id"] == member_id)["dropped_extra_scopes"] == [
        "admin", "tasks:write"]
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=2))
    assert by_operation(plan, worker.actor_key) == {"no_change", "revoke_extra_scopes"}
    assert [(warning.code, warning.scopes) for warning in plan.warnings] == [("keep_extra_scopes", ("tasks:read",))]
    assert "actor_scope_mismatch" not in await _member_status_blockers(service, admin, manifest, worker.actor_key)

    # Granted again and kept with the update in one apply: kept, audited and not asked about again.
    await _grant_extras(db_session, actor, "admin", "tasks:read")
    kept = await _apply_plan(
        service, manifest, 2, "extra-scopes-unchanged-update-keep", (member_id, keep_id), (member_id, keep_id))
    assert kept.status == "completed"
    await db_session.refresh(actor)
    assert actor_scopes(actor) == [*preset, "admin", "tasks:read"]
    assert (await _extra_scope_audits(db_session))[-1] == (
        "agent_extra_scopes_kept", ["admin", "tasks:read"], "update_member")
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=3))
    assert by_operation(plan, worker.actor_key) == {"no_change", "revoke_extra_scopes"}
    assert [(warning.code, warning.scopes) for warning in plan.warnings] == [
        ("keep_extra_scopes", ("admin", "tasks:read"))]


def by_operation(plan, actor_key: str) -> set[str]:
    return {action.operation for action in plan.actions if action.actor_key == actor_key}


@both_databases
@pytest.mark.asyncio
async def test_a_confirmed_keep_of_an_unchanged_members_privileged_extras_is_remembered_until_revoked(
    db_session: AsyncSession,
) -> None:
    from app.models.agent import AgentTeamTopologyMember
    from app.schemas.agent_team_setup import ROLE_SCOPE_PRESETS
    from app.services.agent_service import actor_scopes

    manifest, service, admin = await _apply_example(db_session, example_payload(), "extra-scopes-unchanged-kept")
    worker = manifest.workers[0]
    preset = list(ROLE_SCOPE_PRESETS["worker-v1"])
    actor = await _worker_actor(db_session, manifest)
    await _grant_extras(db_session, actor, "admin", "tasks:write")
    keep_id = f"keep-extra-scopes-{worker.actor_key}"
    revoke_id = f"revoke-extra-scopes-{worker.actor_key}"

    # The keep alone, as plan review applies one action at a time: it changes no scope and is remembered.
    kept = await _apply_plan(service, manifest, 1, "extra-scopes-unchanged-keep", (keep_id,), (keep_id,))
    assert [(receipt.action_id, receipt.status) for receipt in kept.receipts] == [(keep_id, "applied")]
    # The update that would have dropped them is left for a fresh plan, which no longer proposes it.
    assert (kept.status, kept.pending_action_ids) == ("partial", (f"no-change-{worker.actor_key}",))
    assert kept.resulting_topology_revision == 1
    await db_session.refresh(actor)
    assert actor_scopes(actor) == [*preset, "admin", "tasks:write"]
    assert await _extra_scope_audits(db_session) == [
        ("agent_extra_scopes_kept", ["admin", "tasks:write"], "keep_extra_scopes")]
    record = (await db_session.execute(select(AgentTeamTopologyMember).where(
        AgentTeamTopologyMember.actor_key == worker.actor_key))).scalar_one()
    assert json.loads(record.confirmed_privileged_scopes) == ["admin", "tasks:write"]

    # Later plans keep them without asking again, and the member is ready.
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=1))
    assert by_operation(plan, worker.actor_key) == {"no_change", "revoke_extra_scopes"}
    assert [(warning.code, warning.scopes) for warning in plan.warnings] == [
        ("keep_extra_scopes", ("admin", "tasks:write"))]
    assert "actor_scope_mismatch" not in await _member_status_blockers(service, admin, manifest, worker.actor_key)
    renamed = _renamed_worker(manifest, "Renamed worker")
    update_id = f"safe-update-{worker.actor_key}"
    updated = await _apply_plan(service, renamed, 1, "extra-scopes-unchanged-kept-update", (update_id,))
    assert updated.status == "completed"
    await db_session.refresh(actor)
    assert actor_scopes(actor) == [*preset, "admin", "tasks:write"]

    # Revoking forgets the confirmation: an owner's new grant of admin is asked about again.
    revoked = await _apply_plan(service, renamed, 2, "extra-scopes-unchanged-kept-revoke", (revoke_id,), (revoke_id,))
    assert revoked.status == "completed"
    await db_session.refresh(actor)
    await db_session.refresh(record)
    assert actor_scopes(actor) == preset
    assert json.loads(record.confirmed_privileged_scopes) == []
    await _grant_extras(db_session, actor, "admin")
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=renamed, expected_topology_revision=3))
    assert by_operation(plan, worker.actor_key) == {"update_member", "keep_extra_scopes", "revoke_extra_scopes"}
    assert [(warning.code, warning.scopes) for warning in plan.warnings] == [("privileged_extra_scopes", ("admin",))]


@both_databases
@pytest.mark.asyncio
async def test_a_confirmation_is_forgotten_once_its_scope_is_removed_outside_team_setup(
    db_session: AsyncSession,
) -> None:
    from app.models.agent import AgentTeamTopologyMember

    manifest, service, admin = await _apply_example(db_session, example_payload(), "extra-scopes-outside-removal")
    worker = manifest.workers[0]
    actor = await _worker_actor(db_session, manifest)
    await _grant_extras(db_session, actor, "admin", "tasks:write")
    keep_id = f"keep-extra-scopes-{worker.actor_key}"
    kept = await _apply_plan(service, manifest, 1, "extra-scopes-outside-keep", (keep_id,), (keep_id,))
    assert [(receipt.action_id, receipt.status) for receipt in kept.receipts] == [(keep_id, "applied")]
    record = (await db_session.execute(select(AgentTeamTopologyMember).where(
        AgentTeamTopologyMember.actor_key == worker.actor_key))).scalar_one()

    async def stored() -> list[str]:
        await db_session.commit()
        await db_session.refresh(record)
        return json.loads(record.confirmed_privileged_scopes)

    assert await stored() == ["admin", "tasks:write"]

    # An owner removes admin outside team setup. The next plan forgets its confirmation.
    await _grant_extras(db_session, actor, "tasks:write")
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=1))
    assert by_operation(plan, worker.actor_key) == {"no_change", "revoke_extra_scopes"}
    assert [(warning.code, warning.scopes) for warning in plan.warnings] == [("keep_extra_scopes", ("tasks:write",))]
    assert await stored() == ["tasks:write"]

    # Granted again later, admin is asked about again; the confirmed tasks:write is not.
    await _grant_extras(db_session, actor, "admin", "tasks:write")
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=1))
    by_id = {action.action_id: action for action in plan.actions}
    assert by_id[f"no-change-{worker.actor_key}"].operation == "update_member"
    assert by_id[keep_id].before == {"scopes": ["admin"]}
    assert [(warning.code, warning.scopes) for warning in plan.warnings] == [
        ("keep_extra_scopes", ("tasks:write",)), ("privileged_extra_scopes", ("admin",))]
    assert "actor_scope_mismatch" in await _member_status_blockers(service, admin, manifest, worker.actor_key)

    # An apply forgets them too: tasks:write removed outside team setup, then an unrelated apply.
    await _grant_extras(db_session, actor, "admin")
    controller_id = f"no-change-{manifest.controller.actor_key}"
    await _apply_plan(service, manifest, 1, "extra-scopes-outside-apply", (controller_id,))
    assert await stored() == []
    await _grant_extras(db_session, actor, "tasks:write")
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=1))
    assert [(warning.code, warning.scopes) for warning in plan.warnings] == [
        ("privileged_extra_scopes", ("tasks:write",))]


async def _controller_with_extras(db_session: AsyncSession, manifest: AgentTeamMaster, *extras: str) -> AgentActor:
    from app.schemas.agent_team_setup import ROLE_SCOPE_PRESETS
    actor = (await db_session.execute(
        select(AgentActor).where(AgentActor.name == manifest.controller.actor_name))).scalar_one()
    # Granted on top of the PM preset, work:execute among them, before a PM was refused it.
    actor.scopes = json.dumps([*ROLE_SCOPE_PRESETS["pm-v1"], *extras])
    actor.queue_revision += 1
    await db_session.commit()
    return actor


def _renamed_controller(manifest: AgentTeamMaster, name: str) -> AgentTeamMaster:
    payload = manifest.model_dump(mode="json")
    payload["controller"]["display_name"] = name
    return AgentTeamMaster.model_validate(payload)


@both_databases
@pytest.mark.asyncio
async def test_a_pm_members_work_execute_is_reported_never_offered_for_keeping_and_dropped(
    db_session: AsyncSession,
) -> None:
    from app.models.agent import TaskEvent
    from app.schemas.agent_team_setup import ROLE_SCOPE_PRESETS
    from app.services.agent_service import actor_scopes

    manifest, service, admin = await _apply_example(db_session, example_payload(), "pm-work-execute-update")
    controller = manifest.controller
    actor = await _controller_with_extras(db_session, manifest, "work:execute", "runs:write", "verification:read")
    keep_id = f"keep-extra-scopes-{controller.actor_key}"
    update_id = f"safe-update-{controller.actor_key}"

    renamed = _renamed_controller(manifest, "Renamed controller")
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=renamed, expected_topology_revision=1))
    by_id = {action.action_id: action for action in plan.actions}
    assert by_id[update_id].operation == "update_member"
    # work:execute is never offered for keeping; the other privileged extra is.
    assert by_id[keep_id].before == {"scopes": ["runs:write"]}
    assert by_id[f"revoke-extra-scopes-{controller.actor_key}"].before == {
        "scopes": ["runs:write", "verification:read", "work:execute"]}
    assert [(warning.code, warning.actor_key, warning.scopes) for warning in plan.warnings] == [
        ("keep_extra_scopes", controller.actor_key, ("verification:read",)),
        ("privileged_extra_scopes", controller.actor_key, ("runs:write",)),
        ("pm_holds_work_execute", controller.actor_key, ("work:execute",)),
    ]

    # Keeping the privileged extras confirmed: runs:write stays, work:execute drops and is audited as refused.
    applied = await _apply_plan(service, renamed, 1, "pm-work-execute-update-apply", (update_id, keep_id), (keep_id,))
    assert applied.status == "completed"
    await db_session.refresh(actor)
    assert actor_scopes(actor) == [*ROLE_SCOPE_PRESETS["pm-v1"], "runs:write", "verification:read"]
    assert await _extra_scope_audits(db_session) == [
        ("agent_extra_scopes_kept", ["runs:write", "verification:read"], "update_member"),
        ("agent_extra_scopes_revoked", ["work:execute"], "pm_work_execute_refused"),
    ]
    events = [json.loads(event.payload) for event in (await db_session.scalars(select(TaskEvent).where(
        TaskEvent.event_type == "agent.team_setup_action"))).all()]
    update_event = next(event for event in events if event["action_id"] == update_id)
    assert update_event["dropped_extra_scopes"] == ["work:execute"]


@both_databases
@pytest.mark.asyncio
async def test_a_confirmed_keep_of_a_pm_members_work_execute_is_refused(
    db_session: AsyncSession,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from app.schemas.agent_team_setup import ROLE_SCOPE_PRESETS
    from app.services.agent_service import actor_scopes

    manifest, service, admin = await _apply_example(db_session, example_payload(), "pm-work-execute-keep")
    controller = manifest.controller
    actor = await _controller_with_extras(db_session, manifest, "work:execute")
    keep_id = f"keep-extra-scopes-{controller.actor_key}"
    update_id = f"safe-update-{controller.actor_key}"
    # A plan that offered keeping work:execute, as one computed by a release without the refusal did.
    original = AgentTeamSetupService._extra_scope_plan_items

    def offering_keep(*, manifest, member, member_action, actor, **options):
        return original(manifest=manifest, member=member.model_copy(update={"role": "worker"}),
                        member_action=member_action, actor=actor, **options)

    monkeypatch.setattr(AgentTeamSetupService, "_extra_scope_plan_items", staticmethod(offering_keep))
    renamed = _renamed_controller(manifest, "Renamed controller")
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=renamed, expected_topology_revision=1))
    assert {action.action_id: action.before for action in plan.actions}[keep_id] == {"scopes": ["work:execute"]}

    applied = await _apply_plan(service, renamed, 1, "pm-work-execute-keep-apply", (update_id, keep_id), (keep_id,))
    assert applied.status == "completed"
    await db_session.refresh(actor)
    assert actor_scopes(actor) == list(ROLE_SCOPE_PRESETS["pm-v1"])
    assert await _extra_scope_audits(db_session) == [
        ("agent_extra_scopes_revoked", ["work:execute"], "pm_work_execute_refused")]


@both_databases
@pytest.mark.asyncio
async def test_an_unchanged_pm_member_holding_work_execute_is_reported_and_recovered_by_revoke(
    db_session: AsyncSession,
) -> None:
    from app.schemas.agent_team_setup import ROLE_SCOPE_PRESETS
    from app.services.agent_service import actor_scopes

    manifest, service, admin = await _apply_example(db_session, example_payload(), "pm-work-execute-revoke")
    controller = manifest.controller
    actor = await _controller_with_extras(db_session, manifest, "work:execute")
    revoke_id = f"revoke-extra-scopes-{controller.actor_key}"

    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=1))
    assert [(warning.code, warning.scopes) for warning in plan.warnings] == [("pm_holds_work_execute", ("work:execute",))]
    assert {action.operation for action in plan.actions if action.actor_key == controller.actor_key} == {
        "no_change", "revoke_extra_scopes"}

    revoked = await _apply_plan(service, manifest, 1, "pm-work-execute-revoke-apply", (revoke_id,), (revoke_id,))
    assert revoked.status == "completed"
    await db_session.refresh(actor)
    assert actor_scopes(actor) == list(ROLE_SCOPE_PRESETS["pm-v1"])
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=2))
    assert plan.warnings == ()


@both_databases
@pytest.mark.asyncio
async def test_connect_existing_directory_identity_and_never_provision_from_a_roster(db_session):
    from app.models.agent import AgentModelBinding
    from app.services.operating_teams import initialize_team_policy
    from app.services.agent_profile_catalog_service import AgentProfileCatalogService

    await initialize_team_policy(db_session)
    master = AgentTeamMaster.model_validate(example_payload())
    await _catalog_for(db_session, master)
    sink = CapturingCredentialSink()
    service = AgentTeamSetupService(db_session, credential_sink=sink)
    admin = operator()
    points = await service.starting_points(admin, server_url=master.server_url)
    assert points["existing_actors_only"]
    actors = []
    for revision, spec in enumerate((master.controller, master.workers[0])):
        profile = await AgentProfileCatalogService(db_session).apply_preset(spec.profile_key)
        request = AgentTeamConnectPlanRequest(topology_key=master.topology_key,
            expected_topology_revision=revision, member=spec)
        with pytest.raises(AgentTeamSetupConflictError) as refusal:
            await service.plan_connection(admin, request, server_url=master.server_url)
        assert refusal.value.code == "directory_actor_required"
        actor = AgentActor(name=spec.actor_name, display_name=spec.display_name, role=spec.role, profile_id=profile.id,
                           api_key_hash=hash_api_key(f"standalone-{revision}"), quota_free_local=True)
        db_session.add(actor)
        await db_session.flush()
        for key in spec.model_binding_keys:
            entry = await db_session.scalar(select(AgentModelCatalogEntry).where(AgentModelCatalogEntry.key == key))
            entry.local_first = True
            db_session.add(AgentModelBinding(actor_id=actor.id, model_catalog_id=entry.id,
                                             is_default=key == spec.default_model_binding_key))
        await db_session.commit()
        actors.append(actor.id)
        request = request.model_copy(update={"existing_actor_id": actor.id})
        plan = await service.plan_connection(admin, request, server_url=master.server_url)
        action, = plan.actions
        assert action.operation == "adopt_member" and action.target_actor_id == actor.id
        receipt = await service.apply_connection(admin, AgentTeamConnectApplyRequest(
            **request.model_dump(), plan_digest=plan.plan_digest, confirmed_action_id=action.action_id,
        ), command=AgentPlanningCommandContext(idempotency_key=f"adopt-{revision}", rationale="Connect a registered agent",
            correlation_id=f"adopt-{revision}"), server_url=master.server_url)
        assert receipt.status == "completed" and receipt.receipts[0].target_actor_id == actor.id
        assert (await db_session.scalars(select(AgentActor.id).order_by(AgentActor.id))).all() == actors
        assert actor.api_key_hash == hash_api_key(f"standalone-{revision}")
        assert not sink.keys
    plan = await service.plan(admin, AgentTeamPlanRequest(manifest=master, expected_topology_revision=2))
    assert all(action.operation != "create_member" for action in plan.actions)


# ---------------------------------------------------------------------------------------------------------------------
# Every rule a team setup request can break answers with a code or a schema type a client can read without English.

SETUP_ADMIN_KEY = "isolated-request-rules-key"
SETUP_HEADERS = {
    "Idempotency-Key": "request-rules", "X-Agent-Rationale": "Check one request rule", "X-Correlation-ID": "request-rules",
}
SECRET_SHAPED = "bearer abcdefghijklmnop"


@pytest_asyncio.fixture
async def setup_api(db_session: AsyncSession, monkeypatch) -> AsyncIterator[tuple[httpx.AsyncClient, Any, Any]]:
    """The team setup API on one database, called with the admin key, with a credential sink that only records."""

    from app.services.identity_service import initialize_control_plane
    await initialize_control_plane(db_session)
    await _catalog_for(db_session, AgentTeamMaster.model_validate(example_payload()))
    sink = CapturingCredentialSink()
    service = AgentTeamSetupService(db_session, credential_sink=sink)

    async def request_db():
        async with command_transaction(db_session):
            yield db_session

    monkeypatch.setitem(main_app.dependency_overrides, get_db, request_db)
    monkeypatch.setitem(main_app.dependency_overrides, get_agent_team_setup_service, lambda: service)
    monkeypatch.setattr(get_settings(), "workchord_admin_api_key", SETUP_ADMIN_KEY)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=main_app), base_url="https://test",
        headers={"X-Admin-API-Key": SETUP_ADMIN_KEY},
    ) as client:
        yield client, service, sink


def _request_headers(path: str) -> dict[str, str]:
    """The command headers, and for the onboarding acknowledgement no admin key, which it refuses."""

    return {"X-Admin-API-Key": ""} if path == "onboarding/acknowledge" else SETUP_HEADERS


def _apply_body(manifest: dict[str, Any], **changes: Any) -> dict[str, Any]:
    return {
        "manifest": manifest, "expected_topology_revision": 0, "plan_digest": "0" * 64,
        "approved_action_ids": ["create-worker"], **changes,
    }


def _another(member: dict[str, Any], key: str) -> dict[str, Any]:
    """A copy of a member that shares no unique value with it."""

    return {
        **deepcopy(member), "actor_key": key, "actor_name": key, "runtime_ref": f"runtime://{key}",
        "credential_ref": f"agent-team-secure-sink/{key}",
    }


def _bindings(*keys: str, **changes: Any) -> dict[str, Any]:
    return {"model_binding_keys": list(keys), "default_model_binding_key": keys[0], **changes}


def _tags(*tags: str, key: str = "implementation-default") -> dict[str, Any]:
    return {"declared_tool_tags": {key: list(tags)}}


def _package(member_field: str, value: str) -> dict[str, Any]:
    package = dict(example_payload()["workers"][0]["skill_package"])
    return {"skill_package": {**package, member_field: value}}


# (code, parameters, change to the worker member). A connection sends the same member alone.
MEMBER_RULES: list[tuple[str, dict[str, Any], dict[str, Any]]] = [
    ("entries_not_unique", {"field": "assignment_modes"}, {"assignment_modes": ["execution", "execution"]}),
    ("entries_not_unique", {"field": "model_binding_keys"}, {"model_binding_keys": ["a", "a"]}),
    ("reference_not_bounded", {"field": "runtime_ref"}, {"runtime_ref": "\u00e9" * 600}),
    ("reference_not_parseable", {"field": "runtime_ref"}, {"runtime_ref": "runtime://[worker"}),
    ("reference_not_parseable", {"field": "credential_ref"}, {"credential_ref": "sink://[worker"}),
    ("reference_has_user_information", {"field": "runtime_ref"}, {"runtime_ref": "https://user:word@host/runtime"}),
    ("reference_has_secret_query", {"field": "credential_ref"}, {"credential_ref": "sink/worker?token=1"}),
    ("secret_value_forbidden", {"path": "runtime_ref"}, {"runtime_ref": SECRET_SHAPED}),
    ("secret_value_forbidden", {"path": "display_name"}, {"display_name": SECRET_SHAPED}),
    ("secret_field_forbidden", {"path": "declared_tool_tags.token"}, _bindings("token", **_tags("a", key="token"))),
    ("secret_field_forbidden", {"path": "declared_tool_tags.private_key_pem"},
     _bindings("private_key_pem", **_tags("a", key="private_key_pem"))),
    ("manifest_value_too_long", {"path": "skill_package.version", "maximum": 1_048_576},
     _package("version", "1" * 1_048_577 + ".0.0")),
    ("binding_keys_too_long", {}, {"model_binding_keys": ["a" * 121]}),
    ("binding_keys_unstable", {}, {"model_binding_keys": ["not stable"]}),
    ("binding_keys_unstable", {}, {"model_binding_keys": [""]}),
    ("binding_keys_unstable", {}, {"model_binding_keys": ["  "]}),
    ("tool_tag_keys_unstable", {}, _tags("a", key="Not Stable")),
    ("tool_tags_too_many", {}, _tags(*[f"tag-{index}" for index in range(33)])),
    ("tool_tags_not_unique", {}, _tags("a", "a")),
    ("tool_tags_unstable", {}, _tags("not stable")),
    ("default_binding_undeclared", {}, {"default_model_binding_key": "undeclared"}),
    ("tool_tags_binding_undeclared", {}, _tags("a", key="undeclared")),
    ("role_rule_violated", {"rule": "assignment_mode", "role": "worker"}, {"assignment_modes": ["design_handoff"]}),
    ("role_rule_violated", {"rule": "scope_preset", "role": "worker"}, {"scope_preset": "pm-v1"}),
    ("role_rule_violated", {"rule": "skill_package", "role": "worker"}, _package("name", "workchord-pm")),
]


def _controller_as_worker(manifest: dict[str, Any]) -> None:
    manifest["controller"] = _another(manifest["workers"][0], "second-worker")


def _additional_pm_on_v1(manifest: dict[str, Any]) -> None:
    manifest["additional_pms"] = [_another(manifest["controller"], "second-pm")]


def _additional_pm_is_a_worker(manifest: dict[str, Any]) -> None:
    manifest["schema_version"] = "agent-team-master-v2"
    manifest["additional_pms"] = [_another(manifest["workers"][0], "second-worker")]


def _many_workers(manifest: dict[str, Any], count: int, **changes: Any) -> None:
    manifest["workers"] = [
        {**_another(manifest["workers"][0], f"worker-{index}"), **changes} for index in range(count)
    ]


def _too_many_items(manifest: dict[str, Any]) -> None:
    keys = [f"binding-{index}" for index in range(16)]
    tags = {key: [f"tag-{index}" for index in range(32)] for key in keys}
    _many_workers(manifest, 45, **_bindings(*keys, declared_tool_tags=tags))


# (code, parameters, change to the whole manifest)
MANIFEST_RULES: list[tuple[str, dict[str, Any], Any]] = [
    ("controller_not_pm", {}, _controller_as_worker),
    ("additional_pms_require_v2", {}, _additional_pm_on_v1),
    ("additional_pms_wrong_role", {}, _additional_pm_is_a_worker),
    ("workers_wrong_role", {}, lambda m: m["workers"].append(_another(m["verifiers"][0], "second-verifier"))),
    ("verifiers_wrong_role", {}, lambda m: m["verifiers"].append(_another(m["workers"][0], "second-worker"))),
    ("too_many_members", {"maximum": 128}, lambda m: _many_workers(m, 127)),
    ("team_values_not_unique", {"field": "credential_ref"},
     lambda m: m["workers"][0].update(credential_ref=m["controller"]["credential_ref"])),
    ("workers_below_minimum", {}, lambda m: m["readiness_policy"].update(minimum_execution_workers=2)),
    ("manifest_too_large", {"maximum": 65_536}, lambda m: _many_workers(m, 100, display_name="W" * 250)),
    ("manifest_too_many_items", {"maximum": 20_000}, _too_many_items),
    ("server_feature_invalid", {}, lambda m: m["required_server_features"].append("not a feature")),
    ("entries_not_unique", {"field": "required_server_features"},
     lambda m: m["required_server_features"].append(m["required_server_features"][0])),
    ("server_url_not_absolute", {}, lambda m: m.update(server_url="ftp://server")),
    ("reference_not_parseable", {"field": "server_url"}, lambda m: m.update(server_url="http://[server")),
    ("reference_not_bounded", {"field": "credential_sink_ref"}, lambda m: m.update(credential_sink_ref="\u00e9" * 600)),
]


def _the_one_coded_item(response: httpx.Response, status_code: int = 422) -> dict[str, Any]:
    assert response.status_code == status_code, response.text[:2000]
    detail = response.json()["detail"]
    items = detail if status_code == 422 else detail["errors"]
    assert len(items) == 1, items
    assert "input" not in items[0]
    return items[0]


async def _manifest_refusals(client: httpx.AsyncClient, manifest: dict[str, Any]) -> list[dict[str, Any]]:
    """The item validate, plan and apply give for one manifest, which must be the same one."""

    requests = {
        "validate": ({"manifest": manifest}, None),
        "plan": ({"manifest": manifest, "expected_topology_revision": 0}, None),
        "apply": (_apply_body(manifest), SETUP_HEADERS),
    }
    return [
        _the_one_coded_item(await client.post(f"/api/agent/team-setup/{path}", json=body, headers=headers))
        for path, (body, headers) in requests.items()
    ]


@pytest.mark.parametrize(("code", "params", "change"), MEMBER_RULES)
async def test_a_member_rule_has_one_code_on_validate_plan_apply_and_connect(setup_api, code, params, change) -> None:
    client, _service, _sink = setup_api
    manifest = example_payload()
    manifest["workers"][0].update(deepcopy(change))

    validated, planned, applied = await _manifest_refusals(client, manifest)

    assert validated == planned == applied
    assert (validated["code"], validated["params"]) == (code, params), validated
    assert validated["loc"][:4] == ["body", "manifest", "workers", 0]
    connection = {"topology_key": "a-team", "expected_topology_revision": 1, "member": manifest["workers"][0]}
    confirmed = {**connection, "plan_digest": "0" * 64, "confirmed_action_id": "create-worker"}
    for path, body, headers in (("plan", connection, None), ("apply", confirmed, SETUP_HEADERS)):
        item = _the_one_coded_item(
            await client.post(f"/api/agent/team-setup/connection/{path}", json=body, headers=headers))
        assert item == {**validated, "loc": ["body", "member", *validated["loc"][4:]]}


@pytest.mark.parametrize(("code", "params", "change"), MANIFEST_RULES)
async def test_a_manifest_rule_has_one_code_on_validate_plan_and_apply(setup_api, code, params, change) -> None:
    client, _service, _sink = setup_api
    manifest = example_payload()
    change(manifest)

    validated, planned, applied = await _manifest_refusals(client, manifest)

    assert validated == planned == applied
    assert (validated["code"], validated["params"]) == (code, params), validated
    assert validated["loc"][:2] == ["body", "manifest"]


def _connection(change: dict[str, Any]) -> dict[str, Any]:
    return {"topology_key": "a-team", "expected_topology_revision": 0,
            "member": example_payload()["controller"], **change}


_ACK = {
    "topology_key": "a-team", "topology_revision": 1, "actor_key": "worker", "role": "worker",
    "skill_package": example_payload()["workers"][0]["skill_package"], "profile_revision": "one",
    "model_binding_revisions": {"implementation-default": 1}, "server_features": ["actor-roster-v1"],
    "supported_assignment_modes": ["execution"],
}
_RENAME = "teams/a-team/name"
_ACTIONS = {"approved_action_ids": ["create-worker"]}
# (code, parameters, method, path, body) for the rules of a request beside its manifest. A connection is sent to
# both connection endpoints.
REQUEST_RULES: list[tuple[str, dict[str, Any], str, str, dict[str, Any]]] = [
    ("confirmed_actions_not_approved", {"count": 1}, "POST", "apply",
     _apply_body(example_payload(), **_ACTIONS, confirmed_action_ids=["create-worker", "create-other"])),
    ("entries_not_unique", {"field": "approved_action_ids"}, "POST", "apply",
     _apply_body(example_payload(), approved_action_ids=["create-worker", "create-worker"])),
    ("entries_not_unique", {"field": "confirmed_action_ids"}, "POST", "apply",
     _apply_body(example_payload(), confirmed_action_ids=["create-worker", "create-worker"])),
    ("additional_pms_wrong_role", {}, "POST", "connection",
     _connection({"additional_pm": True, "member": example_payload()["workers"][0]})),
    ("team_name_only_at_creation", {}, "POST", "connection",
     _connection({"expected_topology_revision": 1, "team_display_name": "Delivery"})),
    ("team_name_invalid", {"maximum": 255}, "POST", "connection", _connection({"team_display_name": " "})),
    ("team_name_invalid", {"maximum": 255}, "PUT", _RENAME, {"display_name": "one\ntwo", "expected_name_revision": 1}),
    ("team_name_invalid", {"maximum": 255}, "PUT", _RENAME, {"display_name": "n" * 256, "expected_name_revision": 1}),
    ("binding_revisions_not_positive", {"field": "model_binding_revisions", "minimum": 1}, "POST",
     "onboarding/acknowledge", {**_ACK, "model_binding_revisions": {"implementation-default": 0}}),
    ("entries_not_unique", {"field": "server_features"}, "POST", "onboarding/acknowledge",
     {**_ACK, "server_features": ["actor-roster-v1", "actor-roster-v1"]}),
    ("entries_not_unique", {"field": "supported_assignment_modes"}, "POST", "onboarding/acknowledge",
     {**_ACK, "supported_assignment_modes": ["execution", "execution"]}),
]


@pytest.mark.parametrize(("code", "params", "method", "path", "body"), REQUEST_RULES)
async def test_a_request_rule_has_its_own_code(setup_api, code, params, method, path, body) -> None:
    client, _service, _sink = setup_api
    requests = [(path, body, _request_headers(path))]
    if path == "connection":
        confirmed = {**body, "plan_digest": "0" * 64, "confirmed_action_id": "create-worker"}
        requests = [("connection/plan", body, None), ("connection/apply", confirmed, SETUP_HEADERS)]

    for request_path, request_body, headers in requests:
        item = _the_one_coded_item(await client.request(
            method, f"/api/agent/team-setup/{request_path}", json=request_body, headers=headers))
        assert (item["code"], item["params"]) == (code, params), item


# Rules of the request outside the two tables, each with its own test below.
_OTHER_RULE_CODES = {"agent_team_topology_identity_mismatch", "command_metadata_unsafe", "plan_too_large"}


def test_every_listed_rule_code_has_an_invalid_request() -> None:
    listed: set[str] = set()
    for name in ("agent-team-schema-error-codes.json", "agent-team-request-error-codes.json"):
        listed |= set(json.loads((REPOSITORY_ROOT / "config" / name).read_text(encoding="utf-8"))["codes"])

    assert {rule[0] for rule in (*MEMBER_RULES, *MANIFEST_RULES, *REQUEST_RULES)} | _OTHER_RULE_CODES == listed


def _command_requests(manifest: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    """Each team setup write that takes the command headers."""

    connection = _connection({"plan_digest": "0" * 64, "confirmed_action_id": "create-primary-pm"})
    change = {"previous_instance_id": "one", "acknowledged_instance_id": "two"}
    return [
        ("apply", _apply_body(manifest)),
        ("connection/apply", connection),
        ("members/worker/runtime-identity/acknowledge-change", change),
    ]


@pytest.mark.parametrize(("header", "field"), [
    ("Idempotency-Key", "idempotency_key"), ("X-Agent-Rationale", "rationale"), ("X-Correlation-ID", "correlation_id"),
])
async def test_a_refused_command_header_is_named_by_header_and_rule(setup_api, header, field) -> None:
    client, _service, _sink = setup_api
    maximum = 2000 if header == "X-Agent-Rationale" else 255

    for path, body in _command_requests(example_payload()):
        url = f"/api/agent/team-setup/{path}"
        for value, kind, code in (
            ("tab\tinside", "value_error", "command_metadata_unsafe"),
            ("", "string_too_short", None),
            ("x" * (maximum + 1), "string_too_long", None),
        ):
            response = await client.post(url, json=body, headers={**SETUP_HEADERS, header: value})
            item = _the_one_coded_item(response, 400)
            assert (item["type"], item["loc"], item.get("code")) == (kind, ["header", header], code), item
            assert item.get("params") == ({"field": field} if code else None)
            # The envelope every client read before stays.
            detail = response.json()["detail"]
            assert detail["code"] == "agent_validation_error"
            assert detail["message"].startswith("1 validation error for AgentPlanningCommandContext\n" + field)
        missing = await client.post(url, json=body, headers={k: v for k, v in SETUP_HEADERS.items() if k != header})
        item = _the_one_coded_item(missing)
        assert (item["type"], item["loc"]) == ("missing", ["header", header])


_PLAN = {"manifest": example_payload(), "expected_topology_revision": 0}
# Generic rules of the schema library: the type and the field name the rule, so they carry no code.
GENERIC_RULES: list[tuple[str, str, dict[str, Any], str, list[Any]]] = [
    ("POST", "plan", {**_PLAN, "expected_topology_revision": -1}, "greater_than_equal",
     ["body", "expected_topology_revision"]),
    ("POST", "plan", {**_PLAN, "expected_topology_revision": "many"}, "int_parsing",
     ["body", "expected_topology_revision"]),
    ("POST", "plan", {"manifest": example_payload()}, "missing", ["body", "expected_topology_revision"]),
    ("POST", "plan", {**_PLAN, "unknown_field": 1}, "extra_forbidden", ["body", "unknown_field"]),
    ("POST", "plan", {**_PLAN, "expected_topology_key": "Not Stable"}, "string_pattern_mismatch",
     ["body", "expected_topology_key"]),
    ("POST", "plan", {**_PLAN, "manifest": "text"}, "model_attributes_type", ["body", "manifest"]),
    ("POST", "plan", {**_PLAN, "manifest": {**example_payload(), "schema_version": "v9"}}, "literal_error",
     ["body", "manifest", "schema_version"]),
    ("POST", "apply", _apply_body(example_payload(), approved_action_ids=[]), "too_short",
     ["body", "approved_action_ids"]),
    ("POST", "apply", _apply_body(example_payload(), plan_digest="short"), "string_pattern_mismatch",
     ["body", "plan_digest"]),
    ("POST", "connection/plan", _connection({"existing_actor_id": 0}), "greater_than", ["body", "existing_actor_id"]),
    ("PUT", _RENAME, {"display_name": "Delivery", "expected_name_revision": 0}, "greater_than_equal",
     ["body", "expected_name_revision"]),
    ("POST", "onboarding/acknowledge", {**_ACK, "topology_revision": 0}, "greater_than_equal",
     ["body", "topology_revision"]),
    ("POST", "onboarding/acknowledge", {**_ACK, "model_binding_revisions": {"implementation-default": "one"}},
     "int_parsing", ["body", "model_binding_revisions", "implementation-default"]),
    ("POST", "teams/a-team/removal", {"revision": "short"}, "string_pattern_mismatch", ["body", "revision"]),
]


@pytest.mark.parametrize(("method", "path", "body", "kind", "location"), GENERIC_RULES)
async def test_a_generic_rule_is_read_from_its_type_and_field(setup_api, method, path, body, kind, location) -> None:
    client, _service, _sink = setup_api

    response = await client.request(method, f"/api/agent/team-setup/{path}", json=body, headers=_request_headers(path))

    item = _the_one_coded_item(response)
    assert (item["type"], item["loc"]) == (kind, location), item
    assert "code" not in item


async def test_starting_points_refuses_a_topology_key_by_type_and_field(setup_api) -> None:
    client, _service, _sink = setup_api

    refused = await client.get("/api/agent/team-setup/starting-points", params={"topology_key": "Not Stable"})

    item = _the_one_coded_item(refused)
    assert (item["type"], item["loc"]) == ("string_pattern_mismatch", ["query", "topology_key"])
    for path in ("status", "report", "topology"):
        unknown = await client.get(f"/api/agent/team-setup/{path}", params={"topology_key": "no-such-team"})
        assert unknown.status_code == 200, unknown.text
        assert unknown.json()["topology_state"] == "absent"


def test_a_snapshot_of_another_topology_is_the_identity_mismatch_rule() -> None:
    manifest = AgentTeamMaster.model_validate(example_payload())

    with pytest.raises(ManifestRuleError) as refusal:
        reconcile_agent_team_master(manifest, AgentTeamCurrentSnapshot(topology_key="another-team", revision=0))

    assert refusal.value.code == "agent_team_topology_identity_mismatch"
    assert str(refusal.value) == "Current snapshot belongs to another topology"


async def test_a_plan_for_another_topology_answers_the_identity_mismatch_code(setup_api) -> None:
    client, _service, _sink = setup_api

    refused = await client.post("/api/agent/team-setup/plan", json={**_PLAN, "expected_topology_key": "another-team"})

    assert refused.status_code == 409, refused.text
    assert refused.json()["detail"]["code"] == "agent_team_topology_identity_mismatch"


@both_databases
async def test_a_plan_over_the_size_limit_has_a_code_on_plan_and_apply(setup_api) -> None:
    client, _service, _sink = setup_api
    manifest = example_payload()
    _many_workers(manifest, 90, display_name="W")
    plan = await client.post("/api/agent/team-setup/plan",
                             json={"manifest": manifest, "expected_topology_revision": 0})
    assert plan.status_code == 200, plan.text
    applied = await client.post("/api/agent/team-setup/apply", headers=SETUP_HEADERS, json=_apply_body(
        manifest, plan_digest=plan.json()["plan_digest"],
        approved_action_ids=[action["action_id"] for action in plan.json()["actions"]]))
    assert applied.status_code == 200 and applied.json()["status"] == "completed", applied.text[:2000]
    for member in manifest["workers"]:
        member["display_name"] = "R" * 100

    # The plan of an update holds each member twice, so a manifest within its own limit can exceed the plan's.
    requests = (
        ("plan", {"manifest": manifest, "expected_topology_revision": 1}, None),
        ("apply", _apply_body(manifest, expected_topology_revision=1),
         {**SETUP_HEADERS, "Idempotency-Key": "too-large"}),
    )
    for path, body, headers in requests:
        item = _the_one_coded_item(
            await client.post(f"/api/agent/team-setup/{path}", json=body, headers=headers), 400)
        assert (item["code"], item["params"]) == ("plan_too_large", {"maximum": 131_072}), item


@both_databases
@pytest.mark.parametrize(("shared", "params"), [
    ("runtime_ref", {"field": "runtime_ref"}), ("actor_name", {"field": "actor_name"}),
])
async def test_a_refused_connection_names_the_manifest_rule_it_breaks(setup_api, shared, params) -> None:
    client, _service, _sink = setup_api
    manifest = example_payload()
    plan = (await client.post("/api/agent/team-setup/plan",
                              json={"manifest": manifest, "expected_topology_revision": 0})).json()
    applied = await client.post("/api/agent/team-setup/apply", headers=SETUP_HEADERS, json=_apply_body(
        manifest, plan_digest=plan["plan_digest"],
        approved_action_ids=[action["action_id"] for action in plan["actions"]]))
    assert applied.status_code == 200, applied.text
    member = _another(manifest["workers"][0], "added-worker")
    member[shared] = manifest["controller"][shared]
    connection = {"topology_key": manifest["topology_key"], "expected_topology_revision": 1, "member": member}
    confirmed = {**connection, "plan_digest": "0" * 64, "confirmed_action_id": "create-added-worker"}

    for path, body, headers in (
        ("plan", connection, None),
        ("apply", confirmed, {**SETUP_HEADERS, "Idempotency-Key": "connect-conflict"}),
    ):
        refused = await client.post(f"/api/agent/team-setup/connection/{path}", json=body, headers=headers)
        assert refused.status_code == 409, refused.text
        detail = refused.json()["detail"]
        assert detail["code"] == "agent_team_connect_manifest_conflict"
        assert detail["message"] == "The proposed member cannot be added to this topology"
        item, = detail["errors"]
        assert (item["code"], item["params"], item["loc"]) == ("team_values_not_unique", params, ["manifest"]), item


# Two runtimes this product names elsewhere and one it has never heard of. The setup rules read what a runtime
# declares, never its name.
_RUNTIMES = {"controller": "codex", "workers": "zeta-9000", "verifiers": "claude-code"}


def _mixed_runtime_manifest() -> dict[str, Any]:
    manifest = example_payload()
    manifest["controller"]["runtime_ref"] = f"runtime://{_RUNTIMES['controller']}/primary-pm"
    manifest["workers"][0]["runtime_ref"] = f"runtime://{_RUNTIMES['workers']}/worker"
    manifest["verifiers"][0]["runtime_ref"] = f"runtime://{_RUNTIMES['verifiers']}/independent-verifier"
    return manifest


@pytest.mark.parametrize("runtime", sorted(_RUNTIMES.values()))
async def test_a_missing_member_capability_is_refused_the_same_way_for_every_runtime(setup_api, runtime) -> None:
    client, _service, _sink = setup_api
    manifest = _mixed_runtime_manifest()
    manifest["workers"][0].update(runtime_ref=f"runtime://{runtime}/worker", assignment_modes=["design_handoff"])

    validated, planned, applied = await _manifest_refusals(client, manifest)

    assert validated == planned == applied
    assert (validated["code"], validated["params"]) == (
        "role_rule_violated", {"rule": "assignment_mode", "role": "worker"})


async def test_a_mixed_runtime_manifest_is_valid_and_names_a_feature_the_server_lacks(setup_api) -> None:
    client, _service, _sink = setup_api
    manifest = _mixed_runtime_manifest()

    valid = await client.post("/api/agent/team-setup/validate", json={"manifest": manifest})
    assert valid.status_code == 200 and valid.json()["valid"] is True, valid.text
    plan = await client.post("/api/agent/team-setup/plan",
                             json={"manifest": manifest, "expected_topology_revision": 0})
    assert plan.status_code == 200 and plan.json()["blocker_codes"] == [], plan.text

    manifest["required_server_features"].append("zeta-feature-v9")
    refused = await client.post("/api/agent/team-setup/validate", json={"manifest": manifest})
    assert refused.json()["blocker_codes"] == ["required_server_feature_missing"], refused.text


@both_databases
async def test_a_runtime_without_a_capability_is_told_what_is_missing(setup_api) -> None:
    client, service, sink = setup_api
    manifest = _mixed_runtime_manifest()
    plan = (await client.post("/api/agent/team-setup/plan",
                              json={"manifest": manifest, "expected_topology_revision": 0})).json()
    applied = await client.post("/api/agent/team-setup/apply", headers=SETUP_HEADERS, json=_apply_body(
        manifest, plan_digest=plan["plan_digest"],
        approved_action_ids=[action["action_id"] for action in plan["actions"]]))
    assert applied.status_code == 200, applied.text
    status = await service.status(operator(), topology_key=manifest["topology_key"])
    handoffs = {member.actor_key: member.handoff for member in status.members}

    for member in (manifest["controller"], manifest["workers"][0], manifest["verifiers"][0]):
        handoff = handoffs[member["actor_key"]].model_dump(mode="json")
        acknowledgement = {
            key: handoff[key] for key in (
                "topology_key", "topology_revision", "actor_key", "role", "skill_package", "profile_revision",
                "model_binding_revisions", "supported_assignment_modes", "runtime_instance_id",
            )
        }
        features = [*handoff["required_server_features"], "runtime-instance-identity-v1"]
        for change, code, missing in (
            ({"server_features": [item for item in features if item != "review-provenance-v1"]},
             "agent_team_ack_feature_mismatch", {"missing_server_features": ["review-provenance-v1"]}),
            ({"server_features": features, "supported_assignment_modes": ["design_handoff"]},
             "agent_team_ack_assignment_mode_mismatch", {"missing_assignment_modes": member["assignment_modes"]}),
        ):
            refused = await client.post(
                "/api/agent/team-setup/onboarding/acknowledge", json={**acknowledgement, **change},
                headers={"X-Admin-API-Key": "", "X-Agent-API-Key": sink.keys[member["actor_key"]]},
            )
            assert refused.status_code == 409, refused.text
            detail = refused.json()["detail"]
            assert detail["code"] == code
            assert {key: detail[key] for key in missing} == missing
