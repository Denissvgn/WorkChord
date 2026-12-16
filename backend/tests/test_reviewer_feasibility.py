"""An early reviewer check never issues a receipt for dispatch or acceptance."""

from contextlib import contextmanager, nullcontext
from datetime import timedelta
import json

import httpx
import pytest
from sqlalchemy import event, select

from app import database, mcp_server
from app.config import get_settings
from app.main import app
from app.models.agent import AgentRun, AgentTaskAssignment, TaskEvent
from app.models.identity import ProjectMembership
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.team_member import TeamMemberProfileSkill
from app.schemas.agent_routing import AgentRoutingPreviewCreate
from app.services.agent_routing_service import AgentRoutingService
from app.services.identity_service import IdentityService, initialize_control_plane
from app.utils.time import utc_now
from tests.test_agent_routing_service import _command_context
from tests.test_agent_routing_wave6_qualification import _assessment_command
from tests.test_agent_team_setup_qualification import (
    acknowledge_all, default_candidate, provision_ready_topology, routing_base,
)
from tests.test_team_pm_dispatch import DATABASES, db_session_factory  # noqa: F401


pytestmark = pytest.mark.usefixtures("deployed_agent_skill_release")
REQUIRED = {"backend-python": 3, "mcp-agent-api": 3}


@pytest.fixture(autouse=True)
def reset_config():
    yield
    get_settings.cache_clear()


@contextmanager
def no_writes(db):
    engine = db.sync_session.get_bind()
    writes = []

    def statement(_conn, _cursor, sql, *_):
        if sql.lstrip().split()[0].upper() in {"INSERT", "UPDATE", "DELETE", "REPLACE"}:
            writes.append(sql[:100])

    event.listen(engine, "before_cursor_execute", statement)
    try:
        yield
    finally:
        event.remove(engine, "before_cursor_execute", statement)
    assert not writes


async def read(transport, factory, monkeypatch, task, key, fields, *, error=None):
    monkeypatch.setattr(database, "async_session_maker", factory)
    monkeypatch.setattr(mcp_server, "_session_factory", factory)
    server = mcp_server.create_mcp_server() if transport == "mcp" else None
    application = mcp_server.MCPAgentKeyMiddleware(server.streamable_http_app()) if server else app
    headers = {"X-Agent-API-Key": key}
    async with server.session_manager.run() if server else nullcontext():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=application),
                                     base_url="http://localhost:8001") as client:
            if server:
                headers["Accept"] = "application/json, text/event-stream"
                result = await client.post("/", headers=headers, json={
                    "jsonrpc": "2.0", "id": 1, "method": "tools/call",
                    "params": {"name": "agent_get_reviewer_feasibility", "arguments": dict(fields, task_id=task.id)},
                })
                envelope = result.json()["result"]
                if error:
                    assert envelope["isError"] and error in envelope["content"][0]["text"], envelope
                    return
                assert not envelope.get("isError"), envelope
                return json.loads(envelope["content"][0]["text"])
            result = await client.get(f"/api/agent/tasks/{task.id}/reviewer-feasibility", headers=headers, params=fields)
            if error:
                assert result.status_code in (403, 404, 409) and error in result.text, result.text
                return
            assert result.is_success, result.text
            return result.json()


async def setup(db, team_member_factory, task_factory, monkeypatch, *, managed):
    monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "shadow")
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "managed" if managed else "trusted_local")
    get_settings.cache_clear()
    if managed:
        await initialize_control_plane(db)
        await db.commit()
    team = await provision_ready_topology(db)
    worker_key = team.manifest.workers[0].actor_key
    worker = team.actors[worker_key]
    reviewer = team.actors[team.manifest.verifiers[0].actor_key]
    base = await routing_base(db, topology=team, actor_key=worker_key, team_member_factory=team_member_factory,
                              task_factory=task_factory, title="Prepare one reviewed delivery")
    project = Project(name="Scoped delivery")
    db.add(project)
    await db.flush()
    iteration = await db.get(Iteration, base.task.iteration_id)
    iteration.project_id = base.task.project_id = project.id
    await team_member_factory(iteration=iteration, profile=reviewer.profile)
    if managed:
        for actor in team.actors.values():
            identity = await IdentityService(db).actor_context(actor)
            db.add(ProjectMembership(principal_id=identity.principal_id, project_id=project.id,
                                     role={"pm": "manager", "worker": "executor", "verifier": "reviewer"}[actor.role]))
    await db.commit()
    fields = dict(expected_task_version=base.task.version, executor_actor_id=worker.id,
                  executor_binding_id=default_candidate(worker).binding.id,
                  reviewer_profile_id=reviewer.profile_id, reviewer_binding_id=default_candidate(reviewer).binding.id)
    return team, base, worker, reviewer, fields


async def assess(db, base, skills):
    return (await AgentRoutingService(db).create_assessment(
        base.task.id, base.pm, _assessment_command(task_version=base.task.version, required_skill_levels=skills,
                                                  review_mode="independent"),
        _command_context("assess-before-review"))).assessment


@pytest.mark.parametrize("managed", [False, True])
@DATABASES
async def test_preflight_skill_gaps_and_fresh_reads_never_authorize_review(
    db_session, db_session_factory, team_member_factory, task_factory, monkeypatch, managed,
):
    db = db_session
    team, base, worker, reviewer, fields = await setup(
        db, team_member_factory, task_factory, monkeypatch, managed=managed)
    key = team.sink.keys[team.manifest.controller.actor_key]

    async def parity(**extra):
        with no_writes(db):
            args = (db_session_factory, monkeypatch, base.task, key, dict(fields, **extra))
            rest = await read("rest", *args)
            assert rest == await read("mcp", *args)
        assert not any(k in rest for k in ("preview_id", "candidate", "review_evidence_id"))
        return rest

    empty = await parity()
    monkeypatch.setattr(database, "async_session_maker", db_session_factory)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001") as client:
        for path in ("/api/auth/me", "/api/agent/capabilities"):
            res = await client.get(path, headers={"X-Agent-API-Key": key})
            assert res.is_success and "reviewer-feasibility-v1" in res.json()["features"]
        with no_writes(db):
            refused = await client.get(f"/api/agent/tasks/{base.task.id}/reviewer-feasibility",
                                       params=fields, headers={"X-Admin-API-Key": "rejected-operator"})
            assert refused.status_code == 401
    assert empty["status"] == "insufficient" and empty["blocker_codes"] == ["assessment_missing"]
    assessment = await assess(db, base, REQUIRED)
    fields["assessment_id"] = assessment.id
    unavailable = await parity(reviewer_binding_id=9876543)
    assert unavailable["reviewer_actor_id"] is None and not unavailable["observed_skill_levels"]
    first = await parity()
    assert first["required_skill_levels"] == REQUIRED and first["observed_skill_levels"] == dict.fromkeys(REQUIRED, 0)
    assert "required_skill_missing" in first["blocker_codes"]
    assert first["status"] == "blocked" and first["responsible_role"] == "operator"
    for skill in REQUIRED:
        db.add(TeamMemberProfileSkill(profile_id=reviewer.profile_id, skill_key=skill, skill_name=skill, level=3))
        await db.commit()
        current = await parity()
        assert "runtime_acknowledgement_stale" in current["blocker_codes"]
        if skill == "backend-python":
            assert "required_skill_missing" in current["blocker_codes"]
    await acknowledge_all(team.service, team.manifest, team.sink.keys)
    eligible = await parity()
    assert eligible["status"] == "eligible" and eligible["next_step_code"] == "verify", eligible
    assert eligible["revisions"]["reviewer_profile"] != first["revisions"]["reviewer_profile"]
    # A healthy preflight must not let an unsubmitted task into formal verification.
    formal = await AgentRoutingService(db)._build_preview(
        task=await AgentRoutingService(db).task_service.get_by_id(base.task.id), generated_at=utc_now(),
        requesting_actor_id=base.pm.id, data=AgentRoutingPreviewCreate(
            purpose="verification", expected_task_version=base.task.version, assessment_id=assessment.id,
            reviewer_profile_id=reviewer.profile_id))
    assert "task_status_incompatible" in formal.hard_blocker_codes
    for via in ("rest", "mcp"):
        await read(via, db_session_factory, monkeypatch, base.task, key,
                   dict(fields, expected_task_version=base.task.version + 1), error="version")
        await read(via, db_session_factory, monkeypatch, base.task, team.sink.keys[team.manifest.workers[0].actor_key],
                   fields, error="permission")
    reviewer.last_seen_at = utc_now() - timedelta(days=1)
    await db.commit()
    stale = await parity()
    assert stale["status"] == "blocked" and "runtime_stale" in stale["blocker_codes"]

    # A later submission can have a contributor the earlier read could not know.
    reviewer.last_seen_at = utc_now()
    assignment = AgentTaskAssignment(task_id=base.task.id, task_version=base.task.version, actor_id=worker.id,
                                     team_member_id=base.task.assignee_id, state="fulfilled", queue_class="rework")
    db.add(assignment)
    await db.flush()
    base.task.status = "resolved"
    db.add(AgentRun(task_id=base.task.id, actor_id=worker.id, assignment_id=assignment.id, claim_generation=2,
                    status="succeeded", ended_at=utc_now(), execution_provenance={
                        "actor_id": worker.id, "profile_id": worker.profile_id,
                        "profile_revision": f"p{worker.profile_id}-original", "terminal_profile_id": reviewer.profile_id}))
    await db.commit()
    current = await AgentRoutingService(db)._build_preview(
        task=await AgentRoutingService(db).task_service.get_by_id(base.task.id), generated_at=utc_now(),
        requesting_actor_id=base.pm.id, data=AgentRoutingPreviewCreate(
            purpose="verification", expected_task_version=base.task.version, assessment_id=assessment.id,
            reviewer_profile_id=reviewer.profile_id))
    refusal = next(item for item in current.exclusions if item.actor_id == reviewer.id)
    assert "verification_profile_not_independent" in refusal.hard_blocker_codes


async def released_run(db, base, worker):
    task = base.task
    task.status = "active"
    assignment = AgentTaskAssignment(task_id=task.id, task_version=task.version, actor_id=worker.id,
                                     team_member_id=task.assignee_id, state="cancelled")
    db.add(assignment)
    await db.flush()
    run = AgentRun(task_id=task.id, actor_id=worker.id, assignment_id=assignment.id, claim_generation=1,
                   status="canceled", ended_at=utc_now())
    db.add(run)
    await db.flush()
    publisher = default_candidate(worker).catalog.publisher_key
    seal = dict(source="sealed_worker_checkpoint", output_state="retained", actor_id=worker.id,
                assignment_id=assignment.id, run_id=run.id, claim_generation=1)
    run.execution_provenance = dict(actor_id=worker.id, profile_id=worker.profile_id,
        profile_revision=f"p{worker.profile_id}-original", terminal_profile_id=worker.profile_id,
        publisher_key=publisher, interruption_checkpoint=seal,
        terminal_model=dict(source="sealed_worker_checkpoint", output_state="retained", publisher_key=publisher))
    db.add(TaskEvent(event_type="agent.recovery_released", actor_type="agent", actor_id=base.pm.id,
                     task_id=task.id, payload=json.dumps({"cancelled_run_ids": [run.id]})))
    await db.commit()
    return run


@DATABASES
async def test_released_work_rechecks_known_contributors_and_policy(
    db_session, db_session_factory, team_member_factory, task_factory, monkeypatch,
):
    db = db_session
    team, base, worker, reviewer, fields = await setup(
        db, team_member_factory, task_factory, monkeypatch, managed=True)
    key = team.sink.keys[team.manifest.controller.actor_key]

    async def parity():
        with no_writes(db):
            args = (db_session_factory, monkeypatch, base.task, key, fields)
            answer = await read("rest", *args)
            assert answer == await read("mcp", *args)
        return answer

    await assess(db, base, REQUIRED)
    default_candidate(worker).catalog.publisher_key = "shared"
    default_candidate(reviewer).catalog.publisher_key = "shared"
    run = await released_run(db, base, worker)
    missing = await parity()
    assert missing["next_step_code"] == "skills" and missing["required_skill_levels"] == REQUIRED
    for skill in REQUIRED:
        db.add(TeamMemberProfileSkill(profile_id=reviewer.profile_id, skill_key=skill, skill_name=skill, level=3))
    await db.commit()
    await acknowledge_all(team.service, team.manifest, team.sink.keys)
    ready = await parity()
    assert ready["status"] == "eligible", ready

    assignment = await db.get(AgentTaskAssignment, run.assignment_id)
    assignment.reviewer_profile_id = worker.profile_id
    await db.commit()
    assert "reviewer_profile_not_independent" in (await parity())["blocker_codes"]
    assignment.reviewer_profile_id = reviewer.profile_id
    project = await db.get(Project, base.task.project_id)
    project.require_different_review_publisher = True
    await db.commit()
    blocked = await parity()
    assert "verification_publisher_not_independent" in blocked["blocker_codes"], blocked
    assert blocked["next_step_code"] == "independence" and blocked["different_publisher_required"]

    project.require_different_review_publisher = False
    run.execution_provenance = dict(run.execution_provenance, terminal_profile_id=reviewer.profile_id)
    await db.commit()
    changed = await parity()
    assert "verification_profile_not_independent" in changed["blocker_codes"], changed
    assert changed["revisions"]["contributors"] != ready["revisions"]["contributors"]

    run.execution_provenance = dict(run.execution_provenance, terminal_profile_id=None)
    await db.commit()
    unknown = await parity()
    assert unknown["status"] == "insufficient" and "verification_independence_unverifiable" in unknown["blocker_codes"]

    run.execution_provenance = dict(run.execution_provenance, terminal_profile_id=worker.profile_id)
    commit = "https://github.com/org/repo/commit/" + "f" * 40
    record = dict(schema="manual-provenance-v1", version=1, head_commit_url=commit, commit_urls=[commit],
                  executor={"kind": "human", "principal_id": 1, "profile_ids": [reviewer.profile_id]})
    db.add(TaskEvent(event_type="manual_provenance_recorded", task_id=base.task.id, actor_type="user",
                     payload=json.dumps(record)))
    await db.commit()
    assert "verification_profile_not_independent" in (await parity())["blocker_codes"]

    run.execution_provenance = dict(run.execution_provenance, interruption_checkpoint={})
    await db.commit()
    assert (await parity())["blocker_codes"] == ["task_status_incompatible"]


@DATABASES
async def test_project_visibility_weakness_binding_and_stale_assessment(
    db_session, db_session_factory, team_member_factory, task_factory, monkeypatch,
):
    db = db_session
    team, base, worker, reviewer, fields = await setup(
        db, team_member_factory, task_factory, monkeypatch, managed=True)
    key = team.sink.keys[team.manifest.controller.actor_key]

    async def check(**overrides):
        with no_writes(db):
            return await read("rest", db_session_factory, monkeypatch, base.task, key, dict(fields, **overrides))

    assessment = await assess(db, base, REQUIRED)
    fields["assessment_id"] = assessment.id
    identity = await IdentityService(db).actor_context(reviewer)
    grant = await db.scalar(select(ProjectMembership).where(ProjectMembership.principal_id == identity.principal_id))
    hidden = Project(name="Another project")
    db.add(hidden)
    await db.flush()
    grant.project_id = hidden.id
    await db.commit()
    unavailable = await check()
    assert unavailable["reviewer_actor_id"] is None and unavailable["observed_skill_levels"] == {}
    assert unavailable["blocker_codes"] == (await check(reviewer_binding_id=999999))["blocker_codes"] == ["reviewer_unavailable"]
    grant.project_id = base.task.project_id
    pm = await IdentityService(db).actor_context(base.pm)
    manager = await db.get(ProjectMembership, (pm.principal_id, base.task.project_id))
    manager.role = "viewer"
    await db.commit()
    scoped = await check()
    assert scoped["reviewer_actor_id"] is None and not scoped["observed_skill_levels"]
    manager.role = "manager"

    for skill in REQUIRED:
        db.add(TeamMemberProfileSkill(profile_id=reviewer.profile_id, skill_key=skill, skill_name=skill, level=3,
                                      is_weakness=skill == "backend-python"))
    await db.commit()
    await acknowledge_all(team.service, team.manifest, team.sink.keys)
    weak = await check()
    assert "required_skill_blocking_weakness" in weak["blocker_codes"]
    binding = default_candidate(reviewer).binding
    binding.enabled = binding.is_default = False
    await db.commit()
    inactive = await check()
    assert "model_binding_disabled" in inactive["blocker_codes"], inactive
    base.task.version += 1
    await db.commit()
    stale = await check(expected_task_version=base.task.version)
    assert stale["status"] == "insufficient" and stale["blocker_codes"] == ["assessment_stale"]


@DATABASES
async def test_bound_team_quota_revision_is_stable_and_tracks_coverage(
    db_session, db_session_factory, team_member_factory, task_factory, monkeypatch,
):
    from app.models.operating_teams import OperatingTeam, OperatingTeamMember
    from tests.test_quota_planning import _account

    db = db_session
    team, base, worker, reviewer, fields = await setup(
        db, team_member_factory, task_factory, monkeypatch, managed=True)
    key = team.sink.keys[team.manifest.controller.actor_key]
    account = await _account(db)
    roster = OperatingTeam(name="Delivery")
    db.add(roster)
    await db.flush()
    project = await db.get(Project, base.task.project_id)
    project.team_override_id = roster.id
    for actor in team.actors.values():
        db.add(OperatingTeamMember(team_id=roster.id, agent_id=actor.id))
        actor.supplier_account_id = account.id
    for skill in REQUIRED:
        db.add(TeamMemberProfileSkill(profile_id=reviewer.profile_id, skill_key=skill, skill_name=skill, level=3))
    await db.commit()
    await acknowledge_all(team.service, team.manifest, team.sink.keys)
    fields["assessment_id"] = (await assess(db, base, REQUIRED)).id

    async def parity():
        with no_writes(db):
            args = (db_session_factory, monkeypatch, base.task, key, fields)
            answer = await read("rest", *args)
            assert answer == await read("mcp", *args)
        return answer

    initial = await parity()
    assert initial["status"] == "eligible", initial
    assert len(initial["revisions"]["quota"]) == 64
    for actor in (worker, reviewer):
        actor.quota_revision += 1
        await db.commit()
        changed = await parity()
        assert changed["status"] == "eligible", changed
        assert changed["revisions"]["quota"] != initial["revisions"]["quota"]
        initial = changed
    reviewer.supplier_account_opt_out = True
    reviewer.supplier_account_id = None
    await db.commit()
    blocked = await parity()
    assert blocked["status"] == "blocked" and "quota_unavailable" in blocked["blocker_codes"]


async def review_before_recovery(db, call, team, base, worker, pm_key, pending, *, qualify):
    """Use a real project PM read, including the runner's second-read fence."""
    from urllib.parse import urlencode

    from app.cli.reviewer_preflight import check_reviewer
    from app.schemas.team import TeamMemberProfileSkillCreate
    from app.services.team_service import TeamService

    task = base.task
    reviewer = team.actors[team.manifest.verifiers[0].actor_key]
    await db.refresh(task)
    assert task.version == pending["task"]["version"]
    fields = dict(executor_actor_id=worker.id, executor_binding_id=default_candidate(worker).binding.id,
                  reviewer_profile_id=reviewer.profile_id, reviewer_binding_id=default_candidate(reviewer).binding.id)

    async def current_assessment():
        receipt = await AgentRoutingService(db).create_assessment(
            task.id, base.pm, _assessment_command(task_version=task.version, required_skill_levels=REQUIRED,
                                                 review_mode="independent"),
            _command_context(f"assess-released-{task.version}"))
        fields.update(expected_task_version=task.version, assessment_id=receipt.assessment.id)

    async def preflight(confirm=None):
        with no_writes(db):
            reply = await call("agent_get_reviewer_feasibility",
                               f"/api/agent/tasks/{task.id}/reviewer-feasibility?" + urlencode(fields),
                               pm_key, task_id=task.id, tool_args=fields)
        return check_reviewer(lambda _: reply, task.id, **fields, confirm=confirm)

    await current_assessment()
    if qualify:
        first = await preflight()
        assert first["status"] == "blocked" and first["observed_skill_levels"] == dict.fromkeys(REQUIRED, 0), first
        for skill in REQUIRED:
            revisions = dict((await db.execute(select(Iteration.id, Iteration.revision))).all())
            await TeamService(db).add_profile_skill(reviewer.profile_id, TeamMemberProfileSkillCreate(
                skill_key=skill, skill_name=skill, level=3, expected_revisions=revisions))
            await db.refresh(task)
            fields.update(expected_task_version=task.version)
            stale = await preflight()
            assert "assessment_stale" in stale["blocker_codes"], stale
        await acknowledge_all(team.service, team.manifest, team.sink.keys)
        await current_assessment()
        refreshed, = (await call("agent_list_recovery_tasks", "/api/agent/recovery", pm_key))["items"]
        assert refreshed["task"]["version"] == pending["task"]["version"] + 2
        assert refreshed["task"]["retained_work"] == pending["task"]["retained_work"]
        assert not refreshed["live_assignments"] and not refreshed["running_run_ids"] and not refreshed["claim_present"]
        pending = refreshed
    selection = await preflight()
    assert selection["status"] == "eligible", (task.start_date, task.end_date, selection)
    assert await preflight(selection["fingerprint"]) == selection
    return pending


async def formal_preview(db, team, base):
    """Reassess the resolved artifact independently of the earlier recovery check."""
    await db.refresh(base.task)
    assert base.task.status == "resolved"
    verifier = team.actors[team.manifest.verifiers[0].actor_key]
    routing = AgentRoutingService(db)
    assessment = await routing.create_assessment(
        base.task.id, base.pm, _assessment_command(task_version=base.task.version, required_skill_levels=REQUIRED,
                                                  review_mode="independent"), _command_context("submitted-review"))
    preview = await routing.preview_task_routing(base.task.id, base.pm, AgentRoutingPreviewCreate(
        purpose="verification", expected_task_version=base.task.version, assessment_id=assessment.assessment.id,
        reviewer_profile_id=verifier.profile_id, focus_actor_id=verifier.id,
        focus_model_binding_id=default_candidate(verifier).binding.id))
    assert not preview.hard_blocker_codes and any(
        c.actor_id == verifier.id and c.eligible for c in preview.eligible_candidates), preview
    await db.commit()
