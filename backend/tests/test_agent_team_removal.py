"""Removing a damaged team uses its recorded members and held work."""

import json
from datetime import timedelta

import pytest
from sqlalchemy import select

from app.models.agent import (
    AgentActor,
    AgentModelCatalogEntry,
    AgentRun,
    AgentTaskAssignment,
    AgentTeamActionReceipt,
    AgentTeamApplyRun,
    AgentTeamManagedObject,
    AgentTeamTopology,
    AgentTeamTopologyMember,
    TaskEvent,
)
from app.models.task import Task
from app.models.team_member import TeamMemberProfile
from app.schemas.agent_planning import AgentPlanningCommandContext
from app.schemas.agent_team_setup import (
    AgentTeamApplyRequest,
    AgentTeamMaster,
    AgentTeamPlanRequest,
    AgentTeamRuntimeAcknowledgement,
)
from app.services.agent_service import AgentService
from app.services.agent_team_setup_service import AgentTeamSetupConflictError, AgentTeamSetupService, _digest
from app.services.execution_planning_window import PLANNING_ONLY_EDIT, assignment_matches, make_window
from app.services.execution_reconciliation import _ack_at_begin
from app.utils.time import utc_now
from tests.test_agent_team_setup import CapturingCredentialSink, operator
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_managed_authority import client, managed_store  # noqa: F401


ROOT = "/api/agent/team-setup"
ADMIN = {"X-Admin-API-Key": "managed-operator-fixture"}


async def setup_request(service, manifest, revision=0):
    plan = await service.plan(operator(), AgentTeamPlanRequest(
        manifest=manifest, expected_topology_revision=revision, expected_topology_key=manifest.topology_key,
    ))
    return AgentTeamApplyRequest(
        manifest=manifest, expected_topology_revision=revision, plan_digest=plan.plan_digest,
        approved_action_ids=tuple(action.action_id for action in plan.actions),
    )


async def apply(service, request, key):
    return await service.apply(operator(), request, command=AgentPlanningCommandContext(
        idempotency_key=key, rationale="Set up the agent team", correlation_id=key,
    ))


async def template(service, key):
    points = await service.starting_points(operator(), server_url="https://test", topology_key=key)
    return AgentTeamMaster.model_validate(points["template"])


@pytest.mark.parametrize("planning_edit", [False, True])
async def test_removal_of_invalid_team_releases_its_work_and_allows_replacement(
    managed_store, deployed_agent_skill_release, planning_edit,
):
    factory, scenario, tokens, _ = managed_store
    broken, other = "broken-team", "other-team"
    path = f"{ROOT}/teams/{broken}/removal"
    sink = CapturingCredentialSink()
    async with factory() as db:
        db.add(AgentModelCatalogEntry(
            key="general", provider="test", configured_model_alias="general",
            reasoning_tier=2, context_tier="medium", modality_tags=["text"],
            cost_tier="medium", latency_tier="balanced", enabled=True,
        ))
        await db.commit()
        service = AgentTeamSetupService(db, credential_sink=sink)
        first_master = await template(service, broken)
        stale_create = await setup_request(service, await template(service, broken))
        first_request = await setup_request(service, first_master)
        first_receipt = await apply(service, first_request, "seed-broken-team")
        previous_key = sink.keys[first_master.workers[0].actor_key]
        target = await db.scalar(select(AgentTeamTopology).where(AgentTeamTopology.topology_key == broken))
        target.manifest_payload = "{}"
        original_revision = target.revision
        await db.commit()
        repair = await apply(service, await setup_request(service, first_master, original_revision), "repair-manifest")
        assert repair.status == "completed" and repair.resulting_topology_revision == original_revision + 1
        assert (await service.status(operator(), topology_key=broken)).topology_revision == repair.resulting_topology_revision
        previous_plan = await setup_request(service, first_master, repair.resulting_topology_revision)
        other_master = await template(service, other)
        await apply(service, await setup_request(service, other_master), "seed-other-team")
        other_target = await db.scalar(select(AgentTeamTopology).where(AgentTeamTopology.topology_key == other))
        target_ids = set(await db.scalars(
            select(AgentTeamTopologyMember.actor_id).where(AgentTeamTopologyMember.topology_id == target.id)
        ))
        worker = await db.scalar(select(AgentActor).where(AgentActor.name == first_master.workers[0].actor_name))
        other_worker = await db.scalar(select(AgentActor).where(AgentActor.name == other_master.workers[0].actor_name))
        other_verifier = await db.scalar(select(AgentActor).where(AgentActor.name == other_master.verifiers[0].actor_name))
        # A person's profile and a shared role profile both survive removing the team.
        worker.profile_id = scenario.profile
        worker.enabled = other_worker.enabled = other_verifier.enabled = True
        worker.lifecycle_state = other_worker.lifecycle_state = other_verifier.lifecycle_state = "active"
        worker_id, other_worker_id = worker.id, other_worker.id
        other_revision = other_target.revision
        task = await db.get(Task, scenario.tasks["active"])
        task.claimed_by = worker.id
        task.claim_id = "removal-test-claim"
        task.claim_expires_at = utc_now() + timedelta(minutes=5)
        assignment = AgentTaskAssignment(task_id=task.id, actor_id=worker.id, task_version=task.version, state="accepted")
        other_task = await db.get(Task, scenario.tasks["planned"])
        other_assignment = AgentTaskAssignment(task_id=other_task.id, actor_id=other_worker.id, task_version=other_task.version)
        shared_assignment = AgentTaskAssignment(
            task_id=task.id, actor_id=other_verifier.id, task_version=task.version, purpose="verification",
        )
        db.add_all([assignment, other_assignment, shared_assignment])
        await db.flush()
        if planning_edit:
            old_version = task.version
            task.version += 1
            task.execution_planning_window = make_window(
                task, old_version, [shared_assignment], kind=PLANNING_ONLY_EDIT, evidence={},
            )
        assert assignment_matches(task, shared_assignment)
        run = AgentRun(task_id=task.id, actor_id=worker.id, assignment_id=assignment.id)
        db.add(run)
        # A corrupt saved manifest can even contain secret-like text. It must
        # neither block removal nor appear in its preview, audit or response.
        bad_manifest = '{"server_url": "https://demo:fake-secret@test",'
        target.manifest_payload = bad_manifest
        member = await db.scalar(select(AgentTeamTopologyMember).where(AgentTeamTopologyMember.actor_id == worker.id))
        member.desired_member_payload = "{}"
        acknowledgement = AgentTeamRuntimeAcknowledgement(
            topology_key=broken, topology_revision=target.revision, actor_key=member.actor_key,
            role="worker", skill_package=first_master.workers[0].skill_package,
            profile_revision="worker-r1", model_binding_revisions={"general": 1},
            server_features=("agent-team-master-v1",), supported_assignment_modes=("execution",),
        ).stored_content()
        member.runtime_acknowledgement_payload = json.dumps(acknowledgement)
        member.runtime_acknowledgement_digest = _digest(acknowledgement)
        anchor = TaskEvent(
            task_id=None, event_type="agent.team_runtime_acknowledged", actor_type="agent", actor_id=worker.id,
            created_at=run.started_at - timedelta(seconds=1),
            payload=json.dumps({
                "actor_id": worker.id, "actor_key": member.actor_key, "topology_key": broken,
                "topology_revision": target.revision, "runtime_ready": True,
                "acknowledgement_digest": member.runtime_acknowledgement_digest,
            }),
        )
        db.add(anchor)
        await db.commit()
        assignment_id, other_assignment_id, run_id = assignment.id, other_assignment.id, run.id
        shared_assignment_id = shared_assignment.id
        anchor_id = anchor.id
        assert await AgentService(db).authenticate(previous_key, touch=False)

    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0", "Origin": "https://test"}) as nonoperator:
        assert (await nonoperator.get(path)).status_code == 403
        assert (await nonoperator.post(path, json={"revision": "0" * 64})).status_code == 403
    async with client(**ADMIN) as admin:
        status = await admin.get(f"{ROOT}/status", params={"topology_key": broken})
        assert status.status_code == 409 and status.json()["detail"]["code"] == "agent_team_stored_manifest_invalid"
        points = await admin.get(f"{ROOT}/starting-points", params={"topology_key": broken})
        assert points.status_code == 200 and points.json()["current"] is None
        assert {team["topology_key"] for team in (await admin.get(f"{ROOT}/teams")).json()} == {broken, other}
        preview = await admin.get(path)
        assert preview.status_code == 200, preview.text
        assert "fake-secret" not in preview.text
        plan = preview.json()
        assert {agent["actor_id"] for agent in plan["agents"]} == target_ids
        assert (plan["assignments"], plan["runs"], plan["claims"]) == (1, 1, 1)
        # A valid confirmation for one team is stale against a different URL.
        assert (await admin.post(f"{ROOT}/teams/{other}/removal", json={"revision": plan["revision"]})).status_code == 409
        async with factory() as db:
            (await db.get(AgentActor, worker_id)).queue_revision += 1
            await db.commit()
        stale = await admin.post(path, json={"revision": plan["revision"]})
        assert stale.status_code == 409 and stale.json()["detail"]["code"] == "agent_team_removal_stale"
        assert (await admin.get(f"{ROOT}/status", params={"topology_key": broken})).status_code == 409
        confirmation = {"revision": (await admin.get(path)).json()["revision"]}
        removed = await admin.post(path, json=confirmation)
        assert removed.status_code == 204, removed.text
        assert (await admin.post(path, json=confirmation)).status_code == 204
        assert (await admin.get(path)).status_code == 404
        assert [team["topology_key"] for team in (await admin.get(f"{ROOT}/teams")).json()] == [other]

    async with factory() as db:
        assert (await db.get(AgentTaskAssignment, assignment_id)).state == "cancelled"
        run = await db.get(AgentRun, run_id)
        assert run.status != "running"
        assert await _ack_at_begin(db, run, supplied=None) == (acknowledgement, anchor_id)
        task = await db.get(Task, scenario.tasks["active"])
        assert task.claimed_by is None
        assert (await db.get(AgentTaskAssignment, other_assignment_id)).state == "queued"
        shared_assignment = await db.get(AgentTaskAssignment, shared_assignment_id)
        assert shared_assignment.state == "queued" and assignment_matches(task, shared_assignment)
        assert (await db.get(AgentActor, other_worker_id)).enabled
        assert (await db.get(AgentActor, worker_id)).lifecycle_state == "disabled"
        assert await AgentService(db).authenticate(previous_key, touch=False) is None
        assert await db.get(TeamMemberProfile, scenario.profile)
        assert await db.scalar(select(AgentTeamManagedObject.id).where(AgentTeamManagedObject.topology_id == target.id).limit(1)) is None
        previous_run = await db.scalar(select(AgentTeamApplyRun).where(AgentTeamApplyRun.apply_id == first_receipt.apply_id))
        assert previous_run.topology_id is None and previous_run.response_payload
        assert await db.scalar(select(AgentTeamActionReceipt.id).where(AgentTeamActionReceipt.apply_run_id == previous_run.id).limit(1))
        removal = await db.scalar(select(TaskEvent).where(TaskEvent.event_type == "agent.team_removed"))
        assert set(json.loads(removal.payload)["actor_ids"]) == target_ids
        assert "fake-secret" not in removal.payload
        service = AgentTeamSetupService(db, credential_sink=sink)
        with pytest.raises(AgentTeamSetupConflictError) as expired:
            await apply(service, stale_create, "stale-create")
        assert expired.value.code == "agent_team_plan_digest_conflict"
        replacement = await template(service, broken)
        recreated = await apply(service, await setup_request(service, replacement), "recreate-team")
        assert recreated.topology_key == broken and recreated.status == "completed"
        with pytest.raises(AgentTeamSetupConflictError):
            await apply(service, previous_plan, "stale-update")
        assert (await apply(service, first_request, "seed-broken-team")).replayed
        assert (await service.status(operator(), topology_key=other)).topology_revision == other_revision

    async with client(**ADMIN) as admin:
        assert (await admin.post(path, json=confirmation)).status_code == 409


async def test_removal_can_clear_an_empty_invalid_team(managed_store):
    factory, _, _, _ = managed_store
    async with factory() as db:
        db.add(AgentTeamTopology(topology_key="empty-team", manifest_payload="{}", manifest_digest="0" * 64))
        await db.commit()
    path = f"{ROOT}/teams/empty-team/removal"
    async with client(**ADMIN) as admin:
        result = await admin.get(path)
        assert result.status_code == 200, result.text
        assert result.json()["agents"] == []
        assert (await admin.post(path, json={"revision": result.json()["revision"]})).status_code == 204
