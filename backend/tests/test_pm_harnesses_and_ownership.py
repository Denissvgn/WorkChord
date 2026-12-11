"""Verify PM session fencing and project delegation through both transports."""

import asyncio
import json
import secrets
from datetime import timedelta

import httpx
import pytest
from sqlalchemy import select, text

from app import database
from app.authority import AuthorityError
from app.commands import command_transaction
from app.config import get_settings
from app.main import app
from app.models.agent import AgentActor, AgentTaskAssignment, AgentTeamTopology, AgentTeamTopologyMember
from app.models.identity import CommandAudit, ProjectMembership, WorkspaceMembership
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.team_member import TeamMemberProfile
from app.schemas.agent_planning import AgentPlanningCommandContext
from app.schemas.agent_team_setup import AgentTeamConnectApplyRequest, AgentTeamConnectPlanRequest
from app.services.agent_service import hash_api_key
from app.services.agent_team_setup_service import AgentTeamSetupService
from app.services.agent_work_service import AgentWorkService
from app.services.identity_service import IdentityService, initialize_control_plane
from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX, PMHarnessService
from app.services.pm_ownership_service import assignment_pm_at_issue, lock_pm_team
from app.utils.time import utc_now
from tests.test_agent_team_setup import operator
from tests.test_agent_team_setup_qualification import acknowledge_member, provision_ready_topology, routing_base
from tests.test_team_pm_dispatch import assignment_api, db_session_factory

pytestmark = pytest.mark.usefixtures("deployed_agent_skill_release")
DATABASES = [
    pytest.param("sqlite", marks=pytest.mark.sqlite),
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.allow_network]),
]
ADMIN = {"X-Admin-API-Key": "local-pm-harness-test-operator"}


async def setup(monkeypatch, db, factory, auth_mode, tmp_path):
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", auth_mode)
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", ADMIN["X-Admin-API-Key"])
    monkeypatch.setenv("AGENT_TEAM_CREDENTIAL_SINK_DIR", str(tmp_path))
    monkeypatch.setenv("AGENT_TEAM_CREDENTIAL_SINK_REF", "agent-team-secure-sink")
    monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "shadow")
    monkeypatch.setattr(database, "async_session_maker", factory)
    tmp_path.chmod(0o700)
    get_settings.cache_clear()
    await initialize_control_plane(db)
    await db.commit()
    return await provision_ready_topology(db)


async def create_project(db, name, actors, task, auth_mode):
    project = Project(name=name)
    db.add(project)
    await db.flush()
    iteration = await db.get(Iteration, task.iteration_id)
    iteration.project_id = task.project_id = project.id
    if auth_mode == "managed":
        for actor in actors:
            principal = await IdentityService(db).actor_context(actor)
            if await db.get(WorkspaceMembership, principal.principal_id) is None:
                db.add(WorkspaceMembership(principal_id=principal.principal_id, role="member"))
            db.add(ProjectMembership(principal_id=principal.principal_id, project_id=project.id, role="manager"))
    await db.commit()
    return project


def assignment(team, base):
    worker = team.actors[team.manifest.workers[0].actor_key]
    return {"task_id": base.task.id, "actor_id": worker.id, "purpose": "execution",
            "expected_task_version": base.task.version, "team_member_id": base.member.id,
            "reviewer_profile_id": team.actors[team.manifest.verifiers[0].actor_key].profile_id}


def headers(key):
    return {"X-Agent-API-Key": key}


def new_key(prefix):
    return prefix + secrets.token_hex(32)


async def attach_installation(client, pm, key, model, tmp_path, kind):
    payload = {"label": kind, "kind": kind, "runtime_ref": f"runtime://{kind}/desk",
               "model_binding_key": model, "supplier_account_id": None}
    path = f"/api/agent/actors/{pm.id}/pm-harnesses"
    secret_label = new_key(SESSION_PREFIX)
    redacted = await client.post(path, headers=ADMIN, json={**payload, "label": secret_label})
    assert redacted.status_code == 422 and secret_label not in redacted.text
    incompatible = await client.post(path, headers=ADMIN, json={**payload, "supplier_account_id": 1})
    assert incompatible.status_code == 409, incompatible.text
    assert incompatible.json()["detail"]["code"] == "pm_harness_supplier_account_mismatch"
    attached = await client.post(path, headers=ADMIN, json=payload)
    assert attached.status_code == 201, attached.text
    handoff = attached.json()
    replay = await client.post(path, headers=ADMIN, json=payload)
    assert replay.status_code == 201 and replay.json() == handoff, replay.text
    file_path = tmp_path / handoff["credential_filename"]
    assert file_path.stat().st_mode & 0o077 == 0
    grant = json.loads(file_path.read_text())["api_key"]
    path = f"/api/agent/me/pm-harnesses/{handoff['installation_id']}"
    credential = new_key(INSTALLATION_PREFIX)
    payload = {"grant": grant, "credential": credential, "handoff_digest": handoff["handoff_digest"]}
    refused = await client.post(path + "/enroll", json={**payload, "grant": "copied-key-without-grant"}, headers=headers(key))
    assert refused.status_code == 409, refused.text
    enrolled = await client.post(path + "/enroll", json=payload, headers=headers(key))
    assert enrolled.status_code == 200 and enrolled.json()["current"], enrolled.text
    assert grant not in enrolled.text and credential not in enrolled.text
    assert (await client.post(path + "/enroll", headers=headers(key), json=payload)).json() == enrolled.json()
    return handoff["installation_id"], credential


async def activate(client, installation, expected, token):
    identifier, credential = installation
    return await client.post(f"/api/agent/me/pm-harnesses/{identifier}/activate",
        headers={"Authorization": f"Bearer {credential}"}, json={"expected_generation": expected, "credential": token})


@pytest.mark.parametrize("db_session_factory", DATABASES, indirect=True)
@pytest.mark.parametrize("transport", ["rest", "mcp"])
@pytest.mark.parametrize("auth_mode", ["trusted_local", "managed"])
async def test_shared_pm_harness_fences_takeover_and_replays_original_receipt(
    db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, transport, auth_mode,
):
    team = await setup(monkeypatch, db_session, db_session_factory, auth_mode, tmp_path)
    base = await routing_base(db_session, topology=team, actor_key=team.manifest.workers[0].actor_key,
                              team_member_factory=team_member_factory, task_factory=task_factory, title="Release tools")
    pm, key = base.pm, team.sink.keys[team.manifest.controller.actor_key]
    await create_project(db_session, "Release tools", (pm,), base.task, auth_mode)
    binding = team.manifest.controller.default_model_binding_key
    path = f"/api/agent/actors/{pm.id}/pm-harnesses"
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001") as client:
        codex = await attach_installation(client, pm, key, binding, tmp_path, "codex")
        claude = await attach_installation(client, pm, key, binding, tmp_path, "claude-code")
        first_token, second_token = new_key(SESSION_PREFIX), new_key(SESSION_PREFIX)
        activated = await activate(client, codex, 0, first_token)
        assert activated.status_code == 200, activated.text
        assert (await activate(client, codex, 0, first_token)).json() == activated.json()
        now = utc_now()
        quota = await client.post("/api/agent/supplier-quota/measurements", headers=headers(first_token), json={
            "observed_at": now.isoformat(), "harness": "codex",
            "windows": [{"key": "weekly", "used_percent": "20", "resets_at": (now + timedelta(days=3)).isoformat()}],
        })
        assert quota.status_code == 200, quota.text
        measurement = quota.json()
        assert measurement["reason"] == "supplier_account_not_set"
        assert measurement["next_step"]["kind"] == "assign_supplier_account"
        assert not measurement["quota_recorded"]
        assert not measurement["account_created"]
        assert measurement["account"] is None

        payload = assignment(team, base)
        async with assignment_api(transport, db_session_factory, monkeypatch) as send:
            await send(key, payload, "old-key", error="pm_harness_session_required")
            await send(claude[1], payload, "standby", error="pm_harness_writer_changed")
            write_entered, takeover_entered, finish_write = asyncio.Event(), asyncio.Event(), asyncio.Event()
            create_assignment = AgentWorkService.create_assignment
            take_control = PMHarnessService.activate

            async def paused_assignment(self, *args, **kwargs):
                assert self.db.info["pm_writer"].generation == 1
                write_entered.set()
                await finish_write.wait()
                return await create_assignment(self, *args, **kwargs)

            async def observed_takeover(self, *args, **kwargs):
                takeover_entered.set()
                return await take_control(self, *args, **kwargs)

            with monkeypatch.context() as race:
                race.setattr(AgentWorkService, "create_assignment", paused_assignment)
                race.setattr(PMHarnessService, "activate", observed_takeover)
                async with asyncio.TaskGroup() as pending:
                    write = pending.create_task(send(first_token, payload, "dispatch"))
                    await asyncio.wait_for(write_entered.wait(), timeout=10)
                    takeover = pending.create_task(activate(client, claude, 1, second_token))
                    try:
                        await asyncio.wait_for(takeover_entered.wait(), timeout=10)
                        completed, _ = await asyncio.wait([takeover], timeout=0.1)
                        assert not completed, "Takeover must wait for the already-authorized writer to commit"
                    finally:
                        finish_write.set()
                original, result = write.result(), takeover.result()
            assert result.status_code == 200 and result.json()["generation"] == 2, result.text
            await send(first_token, payload, "dispatch", error="pm_harness_writer_changed")
            assert await send(second_token, payload, "dispatch") == original
            assert original["assigned_by_actor_id"] == pm.id

        results = await asyncio.gather(
            activate(client, codex, 2, new_key(SESSION_PREFIX)),
            activate(client, claude, 2, new_key(SESSION_PREFIX)),
        )
        assert sorted(result.status_code for result in results) == [200, 409], [result.text for result in results]
        winner = next(result.json()["installation_id"] for result in results if result.status_code == 200)
        standby = claude if winner == codex[0] else codex
        response = await client.delete(f"{path}/{standby[0]}", headers=ADMIN)
        assert response.status_code == 204, response.text
        status = (await client.get(path, headers=ADMIN)).json()
        assert status["active_installation_id"] == winner and status["generation"] == 3
        assert (await client.get("/api/agent/me/pm-harnesses", headers=headers(standby[1]))).status_code == 401

        async with db_session_factory() as db:
            events = (await db.scalars(select(CommandAudit).where(CommandAudit.action == "agent_task_assignments:edit"))).all()
            assert [(event.details["pm_installation_id"], event.details["pm_session_generation"]) for event in events] == [(codex[0], 1)]
            current = await db.get(AgentActor, pm.id)
            profile = await db.get(TeamMemberProfile, current.profile_id)
            member = await db.scalar(select(AgentTeamTopologyMember).where(AgentTeamTopologyMember.actor_id == pm.id))
            profile.updated_at += timedelta(seconds=1)
            member.lifecycle_state = "connected"
            await db.commit()
        status = (await client.get(path, headers=ADMIN)).json()
        assert status["active_installation_id"] is None and status["sessions_required"]
        fresh = await attach_installation(client, pm, key, binding, tmp_path, "pi")
        confirmed = await activate(client, fresh, 3, new_key(SESSION_PREFIX))
        assert confirmed.status_code == 200 and confirmed.json()["generation"] == 4, confirmed.text
        status = (await client.get(path, headers=ADMIN)).json()
        assert status["active_installation_id"] == fresh[0]

        async with db_session_factory() as db:
            current = await db.get(AgentActor, pm.id)
            current.api_key_hash = hash_api_key("rotated-pm-key")
            await db.commit()
        assert (await client.get("/api/agent/me/pm-harnesses", headers=headers(fresh[1]))).status_code == 401
        status = (await client.get(path, headers=ADMIN)).json()
        assert status["active_installation_id"] is None and status["sessions_required"]


@pytest.mark.parametrize("db_session_factory", DATABASES, indirect=True)
@pytest.mark.parametrize("transport", ["rest", "mcp"])
@pytest.mark.parametrize("auth_mode", ["trusted_local", "managed"])
async def test_additional_pm_dispatch_is_scoped_and_assignment_provenance_survives_transfer(
    db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, transport, auth_mode,
):
    team = await setup(monkeypatch, db_session, db_session_factory, auth_mode, tmp_path)
    main = team.manifest.controller
    peer_spec = main.model_copy(update={"actor_key": "secondary-pm", "actor_name": "workchord-secondary-pm",
        "display_name": "Secondary PM", "runtime_ref": "runtime://secondary-pm",
        "credential_ref": "agent-team-secure-sink/secondary-pm"})
    before = await team.service.status(operator(), topology_key=team.manifest.topology_key)
    request = AgentTeamConnectPlanRequest(topology_key=team.manifest.topology_key,
        expected_topology_revision=before.topology_revision, member=peer_spec, additional_pm=True)
    server_url = team.manifest.server_url
    plan = await team.service.plan_connection(operator(), request, server_url=server_url)
    applied = await team.service.apply_connection(operator(), AgentTeamConnectApplyRequest(
        **request.model_dump(), plan_digest=plan.plan_digest, confirmed_action_id=plan.actions[0].action_id,
    ), command=AgentPlanningCommandContext(idempotency_key="connect-secondary-pm", rationale="Add a project delegate",
                                           correlation_id="delegate"), server_url=server_url)
    assert applied.receipts[0].status == "applied"
    stored = (await team.service.starting_points(operator(), server_url=server_url, topology_key=request.topology_key))["current"]
    assert stored["schema_version"] == "agent-team-master-v2" and stored["controller"]["actor_key"] == main.actor_key
    assert [pm["actor_key"] for pm in stored["additional_pms"]] == [peer_spec.actor_key]
    assert (await team.service.status(operator(), topology_key=request.topology_key)).runtime_ready
    peer_key = team.sink.keys[peer_spec.actor_key]
    await acknowledge_member(team.service, topology_key=request.topology_key, actor_key=peer_spec.actor_key, api_key=peer_key)
    peer = await db_session.get(AgentActor, applied.receipts[0].target_actor_id)
    base = await routing_base(db_session, topology=team, actor_key=team.manifest.workers[0].actor_key,
                              team_member_factory=team_member_factory, task_factory=task_factory, title="Delegated release")
    project = await create_project(db_session, "Release", (base.pm, peer), base.task, auth_mode)
    other = await routing_base(db_session, topology=team, actor_key=team.manifest.workers[0].actor_key,
                               team_member_factory=team_member_factory, task_factory=task_factory, title="Team platform")
    await create_project(db_session, "Platform", (base.pm, peer), other.task, auth_mode)
    path = f"/api/agent/team-setup/teams/{request.topology_key}/project-owners/{project.id}"
    ownership_basis = {"expected_topology_revision": applied.resulting_topology_revision}
    primary_key = team.sink.keys[main.actor_key]
    payload = assignment(team, base)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001") as client:
        async with assignment_api(transport, db_session_factory, monkeypatch) as send:
            await send(peer_key, payload, "before", error="pm_project_owner_required", error_status=403)
            response = await client.put(path, headers=ADMIN, json={**ownership_basis, "actor_key": peer_spec.actor_key, "expected_revision": 0})
            assert response.status_code == 200 and response.json()["revision"] == 1, response.text
            await send(primary_key, payload, "wrong-owner", error="pm_project_owner_required", error_status=403)
            await send(peer_key, assignment(team, other), "different-project", error="pm_project_owner_required", error_status=403)
            created, platform = await asyncio.gather(
                send(peer_key, payload, "dispatch-delegated"),
                send(primary_key, assignment(team, other), "dispatch-default"),
            )
            assert created["assigned_by_actor_id"] == peer.id
            assert platform["assigned_by_actor_id"] == base.pm.id and platform["actor_id"] == created["actor_id"]
            response = await client.put(path, headers=ADMIN, json={**ownership_basis, "actor_key": None, "expected_revision": 0})
            assert response.status_code == 409, response.text
            response = await client.put(path, headers=ADMIN, json={**ownership_basis, "actor_key": None, "expected_revision": 1})
            assert response.status_code == 200 and response.json()["revision"] == 2, response.text
            worker = await db_session.get(AgentActor, created["actor_id"], populate_existing=True)
            move = {"expected_queue_revision": worker.queue_revision, "queue_rank": 60}
            await send(peer_key, move, "past-owner", assignment_id=created["id"], error="pm_project_owner_required", error_status=403)
            assert (await send(primary_key, move, "new-owner", assignment_id=created["id"]))["queue_rank"] == 60

        if transport == "rest":
            response = await client.put(f"/api/agent/team-setup/teams/{request.topology_key}/primary-pm",
                headers=ADMIN, json={"actor_key": peer_spec.actor_key,
                                     "expected_topology_revision": applied.resulting_topology_revision})
            assert response.status_code == 200, response.text
    async with db_session_factory() as db:
        row = await db.get(AgentTaskAssignment, created["id"])
        boundary = await AgentTeamSetupService(db).membership_boundary(row.actor_id, project_id=project.id)
        primary_id = peer.id if transport == "rest" else base.pm.id
        assert (await db.scalar(select(AgentTeamTopology.primary_actor_id))) == primary_id
        assert row.pm_authority["owner_revision"] == 1
        assert boundary.responsible_pm(project.id) == primary_id
        assert await assignment_pm_at_issue(db, row, project.id, boundary) == peer.id



@pytest.mark.sqlite
async def test_busy_sqlite_pm_team_returns_a_retryable_conflict(db_session_factory):
    async with db_session_factory() as writer, db_session_factory() as contender:
        await writer.execute(text("BEGIN IMMEDIATE"))
        await contender.execute(text("PRAGMA busy_timeout=0"))
        with pytest.raises(AuthorityError) as refused:
            async with command_transaction(contender):
                await lock_pm_team(contender, topology_key="release-team")
        assert refused.value.status == 409
        assert refused.value.code == "pm_team_busy"

        await writer.rollback()
        async with command_transaction(contender):
            assert await lock_pm_team(contender, topology_key="release-team") is None
