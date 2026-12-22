"""An early reviewer check never issues a receipt for dispatch or acceptance."""

from contextlib import contextmanager, nullcontext
from datetime import timedelta
import json

import httpx
import pytest
from sqlalchemy import event, literal, select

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


async def setup(db, team_member_factory, task_factory, monkeypatch, *, managed, extra_reviewer=False):
    monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "shadow")
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "managed" if managed else "trusted_local")
    get_settings.cache_clear()
    if managed:
        await initialize_control_plane(db)
        await db.commit()
    if extra_reviewer:
        from app.schemas.agent_team_setup import AgentTeamMaster
        from app.services.agent_team_setup_service import AgentTeamSetupService
        from tests.test_agent_team_setup_qualification import (
            CapturingCredentialSink, ReadyTopology, apply_manifest, seed_model_catalog, topology_actors, topology_payload,
        )

        payload = topology_payload()
        payload["verifiers"].append({
            **payload["verifiers"][0], "actor_key": "alternate-reviewer", "actor_name": "alternate-reviewer",
            "profile_key": "alternate-reviewer", "runtime_ref": "runtime://alternate-reviewer",
            "credential_ref": "agent-team-secure-sink/alternate-reviewer", "display_name": "Alternate reviewer",
        })
        manifest = AgentTeamMaster.model_validate(payload)
        await seed_model_catalog(db, manifest)
        sink = CapturingCredentialSink()
        service = AgentTeamSetupService(db, credential_sink=sink)
        await apply_manifest(service, manifest, expected_revision=0, key="provision-alternate-reviewer")
        await acknowledge_all(service, manifest, sink.keys)
        team = ReadyTopology(manifest, sink, service, await topology_actors(db, manifest))
    else:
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
    if extra_reviewer:
        await team_member_factory(iteration=iteration, profile=team.actors["alternate-reviewer"].profile)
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


async def formal_preview(db, team, base, *, task=None, implicit_profile=False):
    """Reassess the resolved artifact independently of the earlier recovery check."""
    task = task if task is not None else base.task
    await db.refresh(task)
    assert task.status == "resolved"
    verifier = team.actors[team.manifest.verifiers[0].actor_key]
    routing = AgentRoutingService(db)
    assessment = await routing.create_assessment(
        task.id, base.pm, _assessment_command(task_version=task.version, required_skill_levels=REQUIRED,
                                             review_mode="independent"), _command_context(f"submitted-review-{task.id}"))
    preview = await routing.preview_task_routing(task.id, base.pm, AgentRoutingPreviewCreate(
        purpose="verification", expected_task_version=task.version, assessment_id=assessment.assessment.id,
        reviewer_profile_id=None if implicit_profile else verifier.profile_id, focus_actor_id=verifier.id,
        focus_model_binding_id=default_candidate(verifier).binding.id))
    assert not preview.hard_blocker_codes and any(
        c.actor_id == verifier.id and c.eligible for c in preview.eligible_candidates), preview
    await db.commit()
    return assessment.assessment.id, preview


@pytest.mark.parametrize("outcome", ["agent", "person", "replace", "transfer", "binding-disabled", "binding-revised",
                                     "ordinary-proof"])
@pytest.mark.parametrize("implicit", [False, True])
@DATABASES
async def test_sequential_reviews_share_a_delivery_without_sharing_a_verdict(
    db_session, db_session_factory, actor_factory, profile_factory, team_member_factory, task_factory, monkeypatch, implicit, outcome,
):
    from app.models.task import Task
    from tests.support.merge import record_verified_merge
    from tests.test_delivery_merge_gate import agent_api
    from tests.test_review_provenance_transports import fence

    db = db_session
    if outcome == "transfer":
        await profile_factory(seed_key="alternate-reviewer", assignment_modes=["verification"])
    team, base, worker, reviewer, fields = await setup(
        db, team_member_factory, task_factory, monkeypatch, managed=outcome in {"agent", "ordinary-proof"},
        extra_reviewer=outcome == "transfer")
    pm, executor, verifier = (team.sink.keys[m.actor_key] for m in (
        team.manifest.controller, team.manifest.workers[0], team.manifest.verifiers[0]))
    model = f"runtime-{team.manifest.workers[0].default_model_binding_key}"
    second = base.task
    from app.services import work_metrics

    work_day = second.start_date
    monkeypatch.setattr(work_metrics, "working_today", lambda *args, **kwargs: work_day)
    first = await task_factory(assignee=base.member, project_id=second.project_id, status="planned",
                               start_date=second.start_date, end_date=second.end_date,
                               description=second.description, tags=second.tags, effort_hours=4, priority=1)
    second.effort_hours = 4
    await db.commit()
    fields["assessment_id"] = (await assess(db, base, REQUIRED)).id
    for skill in REQUIRED:
        db.add(TeamMemberProfileSkill(profile_id=reviewer.profile_id, skill_key=skill, skill_name=skill, level=3))
    await db.commit()
    await acknowledge_all(team.service, team.manifest, team.sink.keys)

    async def preflight():
        await db.refresh(second)
        if second.version != fields["expected_task_version"]:
            current = await AgentRoutingService(db).create_assessment(
                second.id, base.pm, _assessment_command(task_version=second.version, required_skill_levels=REQUIRED,
                review_mode="independent"), _command_context(f"reassess-{second.version}"))
            fields["assessment_id"] = current.assessment.id
            await db.commit()
        fields["expected_task_version"] = second.version
        # End the fixture's transaction before the independent API connection
        # performs a read that can lock topology or assignment rows.
        await db.commit()
        return await read("rest", db_session_factory, monkeypatch, second, pm, fields)

    async def request(key, path, body=None, token=None):
        await db.commit()
        async with agent_api("rest", db_session_factory, monkeypatch) as call:
            ok, result = await call(key, "", "POST" if body else "GET", "/api/agent/" + path,
                                    body=body, receipt=token)
            assert ok, result
            return result

    receipts = []
    for task in (first, second):
        check = await preflight()
        assert check["status"] == "eligible", check["blocker_codes"]
        common = dict(task_id=task.id, reviewer_profile_id=reviewer.profile_id)
        await request(pm, "assignments", dict(common, actor_id=worker.id, expected_task_version=task.version),
                      f"assign-{task.id}")
        work = await request(executor, "me/work")
        assert work["state"] == "start_assigned", (work["state"], work["next"]["blocker_codes"], work["recovery_codes"])
        begun = await request(executor, "me/work/begin", dict(assignment_id=work["next"]["assignment"]["id"],
                              queue_revision=work["queue_revision"], model=model), f"begin-{task.id}")
        commit = "https://github.com/example/result/commit/" + "a" * 40
        delivery = {"commit_url": commit} if task is first else {"artifact_links": [commit]}
        submitted = await request(executor, "me/work/submit", dict(fence(begun), summary="Ready for review",
            evidence={"checks": "passed"}, **delivery,
            pr_url="https://github.com/example/result/pull/1"), f"submit-{task.id}")
        version = submitted["task"]["version"]
        if task is second:
            await formal_preview(db, team, base)
        if implicit:
            del common["reviewer_profile_id"]
        review_fields = dict(common, actor_id=reviewer.id, purpose="verification", expected_task_version=version)
        if outcome.startswith("binding-"):
            monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "enforced")
            get_settings.cache_clear()
            assessment_id, preview = await formal_preview(db, team, base, task=task, implicit_profile=implicit)
            binding = default_candidate(reviewer).binding
            review_fields.update(assessment_id=assessment_id, model_binding_id=binding.id,
                                 model_binding_revision=binding.revision, routing_preview_id=preview.preview_id,
                                 routing_preview_digest=preview.preview_digest)
        review = await request(pm, "assignments", review_fields, f"review-{task.id}")
        if outcome.startswith("binding-"):
            assert review["review_selection"] is None and review["model_binding_id"] == binding.id
        elif implicit:
            assert review["reviewer_profile_id"] is None and review["review_selection"] is None
        if task is first:
            assert "current_work_conflict" in (await preflight())["blocker_codes"]
        if task is second:
            await check_mixed_queue(db_session_factory, reviewer.id, receipts[0][1], review["id"], task_factory, db, base)
        item, = (await request(verifier, "me/reviews?limit=1"))["items"]
        assert item["assignment"]["id"] == review["id"]
        payload = dict(assignment_id=review["id"], expected_task_version=version, verdict="pass",
                       evidence={"checks": "verified"})
        result = await request(verifier, "me/reviews/verdict", payload, f"pass-{task.id}")
        assert result == await request(verifier, "me/reviews/verdict", payload, f"pass-{task.id}")
        assert result["task"]["status"] == "resolved"
        receipts.append((task.id, review["id"], result["merge_approval"]["id"]))
        roster = await request(pm, "actors")
        assert not any(row[k] for row in roster for k in ("queued_assignments", "accepted_assignments", "running_runs"))
        if outcome == "ordinary-proof":
            repeated = await request(verifier, "me/reviews/verdict", payload, "repeat-ordinary-pass")
            assert repeated["merge_approval"]["id"] == result["merge_approval"]["id"]
            assert repeated["merge_approval"]["principal_id"] == result["merge_approval"]["principal_id"]
            assert not (await request(verifier, "me/reviews"))["items"]
            await check_held_workload(db_session_factory, reviewer.id, *receipts[0], expect_repeat=True)
            await check_changed_submission(db_session_factory, request, pm, verifier, reviewer.id,
                                           result["merge_approval"], review["id"], monkeypatch)
            await check_closure_collection(db_session_factory, request, pm, verifier, task, worker.id,
                                           reviewer.id, result["merge_approval"], review["id"])
            return
        if outcome.startswith("binding-"):
            from app.schemas.agent_routing import AgentModelBindingDisable, AgentModelBindingUpdate
            from app.services.agent_model_catalog_service import AgentModelCatalogService

            await db.refresh(reviewer)
            async with agent_api("rest", db_session_factory, monkeypatch) as call:
                ok, value = await call(pm, "", "PATCH", f"/api/agent/assignments/{review['id']}",
                    body=dict(queue_rank=5, expected_queue_revision=reviewer.queue_revision), receipt="order-bound-review")
                assert ok, value
            assert not (await request(verifier, "me/reviews"))["items"]
            assert next(row for row in await request(pm, "actors") if row["id"] == reviewer.id)["queued_assignments"] == 0

            admin = await actor_factory(scopes='["admin"]', role="pm")
            await db.commit()
            service = AgentModelCatalogService(db)
            if outcome == "binding-disabled":
                change = await service.disable_binding(binding.id, admin, AgentModelBindingDisable(
                    expected_revision=binding.revision, reconcile_live_assignments=True), command=_command_context("disable-held"))
            else:
                change = await service.update_binding(binding.id, admin, AgentModelBindingUpdate(
                    expected_revision=binding.revision, reconcile_live_assignments=True,
                    tool_tags=[*binding.tool_tags, "compatibility-check"]), command=_command_context("revise-held"))
            assert review["id"] in change.invalidated_assignment_ids
            await db.commit()
            held = await request(verifier, f"me/reviews/{review['id']}/merge-approval")
            assert held["id"] == receipts[0][2] and held["state"] == "pending"
            assert not (await request(verifier, "me/reviews"))["items"]
            from app.models.agent import AgentModelBinding
            from app.services.review_workload import workload_counts
            async with db_session_factory() as audit:
                current_assignment = await audit.get(AgentTaskAssignment, review["id"])
                current_binding = await audit.get(AgentModelBinding, binding.id)
                assert current_assignment.state == "queued"
                assert current_assignment.model_binding_id == current_binding.id
                assert current_assignment.model_binding_revision != current_binding.revision
                counts = [tuple(row) for row in await workload_counts(audit, [reviewer.id])]
                assert counts == [(reviewer.id, "queued", 1)], counts
            # Reconciliation invalidates the member's runtime acknowledgement,
            # so the ready roster excludes it. The full team roster still
            # exposes its genuine retained workload to the PM.
            assert all(item["id"] != reviewer.id for item in await request(pm, "actors"))
            roster = await request(pm, "actors?include_disabled=true")
            row = next(item for item in roster if item["id"] == reviewer.id)
            assert row["queued_assignments"] == 1, (row["queued_assignments"], counts)
            return
        if outcome in {"replace", "transfer"} and task is first:
            from tests.test_agent_runtime_recovery import peer

            # Independent processes must resolve the same durable held receipt
            # and find no work requiring a fresh verdict.
            restarted = [await peer(db_session_factory, verifier, "held_review", assignment_id=review["id"],
                                    routing_mode="shadow") for _ in range(2)]
            assert all(item["ok"] for item in restarted), restarted
            assert restarted[0]["pid"] != restarted[1]["pid"]
            assert all(item["response"]["queue"]["items"] == [] for item in restarted)
            assert all(item["response"]["receipt"]["id"] == receipts[0][2]
                       and item["response"]["receipt"]["state"] == "pending" for item in restarted)

            async def update(fields, token):
                await db.refresh(reviewer)
                queue_revision = reviewer.queue_revision
                await db.commit()
                async with agent_api("rest", db_session_factory, monkeypatch) as call:
                    ok, value = await call(pm, "", "PATCH", f"/api/agent/assignments/{review['id']}",
                                           body=dict(fields, expected_queue_revision=queue_revision),
                                           receipt=token)
                    assert ok, value
                    return value

            await update({"queue_rank": 5}, "order-only")
            assert not (await request(verifier, "me/reviews"))["items"]
            assert (await preflight())["status"] == "eligible"
            if outcome == "transfer":
                replacement = team.actors["alternate-reviewer"]
                other_key = team.sink.keys["alternate-reviewer"]
                update_fields = {"actor_id": replacement.id}
                if not implicit:
                    update_fields["reviewer_profile_id"] = replacement.profile_id
                changed = await update(update_fields, "transfer-review")
                assert changed["id"] == review["id"] and changed["actor_id"] == replacement.id
                assert [item["assignment"]["id"] for item in (await request(other_key, "me/reviews"))["items"]] == [review["id"]]
                old_receipt = await request(verifier, f"me/reviews/{review['id']}/merge-approval")
                assert old_receipt["id"] == receipts[0][2]
                passed = await request(other_key, "me/reviews/verdict", payload, "replacement-pass")
                approval_id = passed["merge_approval"]["id"]
                assert approval_id != old_receipt["id"] and passed["merge_approval"]["actor_id"] == replacement.id
                assert not (await request(other_key, "me/reviews"))["items"]
                await record_verified_merge(db, task.id, head="a" * 40)
                await db.commit()
                async with agent_api("rest", db_session_factory, monkeypatch) as call:
                    close_path = "/api/agent/me/reviews/merge-close"
                    old_close = dict(assignment_id=review["id"], approval_id=old_receipt["id"])
                    for key in (verifier, other_key):
                        ok, _ = await call(key, "", "POST", close_path, body=old_close, receipt="old-approval-close")
                        assert not ok
                    close = dict(assignment_id=review["id"], approval_id=approval_id)
                    ok, closed = await call(other_key, "", "POST", close_path, body=close, receipt="replacement-close")
                    assert ok and closed["review_assignment"]["state"] == "fulfilled", closed
                    ok, replay = await call(other_key, "", "POST", close_path, body=close, receipt="replacement-close")
                    assert ok and replay == closed
                assert (await db.get(Task, task.id, populate_existing=True)).accepted_at
                return
            assert (await update({"state": "cancelled"}, "cancel-old"))["state"] == "cancelled"
            replacement = await request(pm, "assignments", dict(common, actor_id=reviewer.id, purpose="verification",
                                        expected_task_version=version), "new-review")
            assert replacement["id"] != review["id"]
            assert "current_work_conflict" in (await preflight())["blocker_codes"]
            assert [r["assignment"]["id"] for r in (await request(verifier, "me/reviews"))["items"]] == [replacement["id"]]
            assert (await request(verifier, f"me/reviews/{review['id']}/merge-approval"))["id"] == receipts[0][2]
            return
        if outcome == "person" and task is first:
            from app.models.team_member import TeamMemberProfile
            from app.services.merge_approval_service import close_on_verified_merge

            human = TeamMemberProfile(display_name="Coordinator", profile_kind="human")
            db.add(human)
            await db.commit()
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test") as browser:
                assert (await browser.put("/api/auth/local-profile", json={"profile_id": human.id})).is_success
                held = await browser.post(f"/api/tasks/{task.id}/review", json={
                    "expected_version": version, "brief_revision": result["task"]["brief_revision"],
                    "artifact_revision": result["task"]["artifact_revision"], "verdict": "accept", "reason": "Verified"})
                assert held.status_code == 200 and held.json()["merge_approval"]["approver_kind"] == "person"
            own = await request(verifier, f"me/reviews/{review['id']}/merge-approval")
            assert own["id"] == result["merge_approval"]["id"] and own["state"] == "pending"
            assert not (await request(verifier, "me/reviews?limit=1"))["items"]
            assert "current_work_conflict" in (await preflight())["blocker_codes"]
            async with db_session_factory() as audit:
                await record_verified_merge(audit, task.id, head="a" * 40)
                assert await close_on_verified_merge(audit, task.id)
                await audit.commit()
                assert await close_on_verified_merge(audit, task.id) is None
                assert (await audit.get(Task, task.id)).accepted_at
                assert (await audit.get(AgentTaskAssignment, review["id"])).state == "queued"
            assert not (await request(verifier, "me/reviews"))["items"]
            assert next(row for row in await request(pm, "actors") if row["id"] == reviewer.id)["queued_assignments"] == 1
            return
        if task is first:
            await check_held_workload(db_session_factory, reviewer.id, *receipts[0])
    assert not (await request(verifier, "me/reviews"))["items"]
    for task_id, assignment_id, approval_id in receipts:
        pending = await request(verifier, f"me/reviews/{assignment_id}/merge-approval")
        assert pending["id"] == approval_id and not pending["close_ready"]
        await record_verified_merge(db, task_id, head="a" * 40)
    await db.commit()
    for task_id, assignment_id, approval_id in receipts:
        assert not (await request(verifier, "me/reviews"))["items"]
        close = dict(assignment_id=assignment_id, approval_id=approval_id)
        result = await request(verifier, "me/reviews/merge-close", close, f"close-{task_id}")
        assert result == await request(verifier, "me/reviews/merge-close", close, f"close-{task_id}")
        assert result["review_assignment"]["state"] == "fulfilled"
        current = await db.get(Task, task_id, populate_existing=True)
        assert current.accepted_at and not current.claim_id
        for event in ("agent.verification_approval", "agent.verification_verdict"):
            ids = await db.scalars(select(TaskEvent.id).where(TaskEvent.task_id == task_id, TaskEvent.event_type == event))
            assert len(ids.all()) == 1


async def check_held_workload(factory, reviewer_id, task_id, assignment_id, approval_id, *, expect_repeat=False):
    """Mutate one fact per disposable transaction. No stale evidence can release capacity."""
    from app.models.task import Task
    from app.models.agent import AgentActor, AgentIdempotencyRecord
    from app.models.identity import Principal
    from app.models.task_merge_approval import TaskMergeApproval
    from app.query_limits import MAX_BOUNDED_LIST_ITEMS
    from app.services.github_reconciliation_service import GitHubReconciliationService
    from app.services.merge_approval_service import receipt
    from app.services.review_workload import (
        _MAX_APPROVAL_EVENT_BYTES, _MAX_APPROVAL_RESPONSE_BYTES, _bounded_payload, closure_assignments, workload_counts,
    )

    async with factory() as audit:
        assert await audit.scalar(select(_bounded_payload(audit, literal("éé"), 4))) == "éé"
        assert await audit.scalar(select(_bounded_payload(audit, literal("éé"), 3))) is None
        if audit.get_bind().dialect.name == "sqlite":
            assert await audit.scalar(select(_bounded_payload(audit, literal("a\x00bc"), 3))) is None

        async def counts():
            return [tuple(row) for row in await workload_counts(audit, [reviewer_id])]

        assert await counts() == []

        async def original_event():
            return await audit.scalar(select(TaskEvent).where(
                TaskEvent.task_id == task_id, TaskEvent.event_type == "agent.verification_approval",
            ).order_by(TaskEvent.id).limit(1))

        async def original_record():
            return await audit.scalar(select(AgentIdempotencyRecord).where(
                AgentIdempotencyRecord.operation == "verification.verdict",
                AgentIdempotencyRecord.target_id == assignment_id).order_by(AgentIdempotencyRecord.id))

        if expect_repeat:
            events = (await audit.scalars(select(TaskEvent).where(
                TaskEvent.task_id == task_id, TaskEvent.event_type == "agent.verification_approval",
            ).order_by(TaskEvent.id))).all()
            commands = (await audit.scalars(select(AgentIdempotencyRecord).where(
                AgentIdempotencyRecord.operation == "verification.verdict",
                AgentIdempotencyRecord.target_id == assignment_id,
            ).order_by(AgentIdempotencyRecord.id))).all()
            assert len(events) == len(commands) == 2
            assert [event.idempotency_key for event in events] == [command.idempotency_key for command in commands]
            assert events[0].idempotency_key != events[1].idempotency_key
            assert all(event.actor_id == reviewer_id for event in events)
            original, later = [json.loads(event.payload) for event in events]
            assert original["approval_id"] == later["approval_id"] == approval_id
            assert original["authorization_digest"] and later["authorization_digest"] is None
            assert all(json.loads(command.response_payload)["response"]["merge_approval"]["id"] == approval_id
                       for command in commands)
            duplicate_payload = events[1].payload

        # Historical ordinary approvals have no scoped selection or persisted
        # binding. Their existing event and receipt still establish ownership.
        original = await original_event()
        payload = json.loads(original.payload)
        assert payload.pop("authorization_digest")
        original.payload = json.dumps(payload)
        await audit.flush()
        assert await counts() == []
        assert assignment_id in await closure_assignments(audit, [reviewer_id], verdict_queue=True)
        await audit.rollback()

        receipt_fields = {
            "receipt_identity": ("merge_approval", "id", str(approval_id)),
            "receipt_boolean_identity": ("merge_approval", "id", True),
            "receipt_principal": ("merge_approval", "principal_id", "invalid"),
            "receipt_state": ("review_assignment", "state", "cancelled"),
            "receipt_task": ("task", "id", str(task_id)),
        }
        event_fields = {
            "event_identity": ("approval_id", str(approval_id)),
            "event_candidate": ("reviewed_candidate_digest", "invalid"),
            "event_run": ("run_id", "invalid"),
            "event_principal": ("principal_id", "invalid"),
            "event_authorization": ("authorization_digest", None),
        }
        hold_fields = {
            "event_hold_key": ("event", "external_key", "example/result#2"),
            "event_hold_sha": ("event", "submitted_sha", "b" * 40),
            "receipt_hold_key": ("merge_approval", "external_key", "example/result#2"),
            "receipt_hold_sha": ("merge_approval", "submitted_sha", "b" * 40),
            "task_hold_key": ("task", "external_key", "example/result#2"),
            "task_hold_sha": ("task", "submitted_sha", "b" * 40),
            "task_hold_code": ("task", "code", "invalid"),
            "receipt_hold_reason": ("merge_approval", "reason", "invalid"),
            "event_hold_url": ("event", "pull_request", "https://github.com/example/result/pull/2"),
        }
        proof_cases = (*receipt_fields, *event_fields, *hold_fields, "missing", "malformed", "contradictory",
                       "oversized_event", "oversized_receipt")
        for field in ("brief_revision", "artifact_revision", "title", "candidate_digest", "actor_id",
                      "assignment_id", "run_id", "pr_url", "head_sha", "accepted", "newer",
                      "submitted_commit", "submitted_pr", "scope", "grant", "role", "evidence", *proof_cases):
            task = await audit.get(Task, task_id)
            approval = await audit.get(TaskMergeApproval, approval_id)
            run = await audit.get(AgentRun, approval.run_id)
            if field in ("brief_revision", "artifact_revision"):
                setattr(task, field, getattr(task, field) + 1)
            elif field == "title":
                task.title += " changed"
            elif field == "head_sha":
                link, = await GitHubReconciliationService(audit)._pull_links(task_id)
                link.status = "open"
                link.metadata_json = {**(link.metadata_json or {}), "head_sha": "b" * 40}
            elif field == "accepted":
                (await audit.get(AgentTaskAssignment, assignment_id)).state = "accepted"
            elif field in event_fields or field == "oversized_event":
                original = await original_event()
                if field == "oversized_event":
                    original.payload = " " * (_MAX_APPROVAL_EVENT_BYTES + 1)
                else:
                    payload = json.loads(original.payload)
                    key, value = event_fields[field]
                    payload[key] = value
                    original.payload = json.dumps(payload)
            elif field in hold_fields:
                section, key, value = hold_fields[field]
                if section == "event":
                    original = await original_event()
                    data = json.loads(original.payload)
                    data["merge_hold"][key] = value
                    original.payload = json.dumps(data)
                else:
                    record = await original_record()
                    data = json.loads(record.response_payload)
                    data["response"][section]["merge_hold"][key] = value
                    record.response_payload = json.dumps(data)
            elif field in receipt_fields or field in {"missing", "malformed", "contradictory", "oversized_receipt"}:
                record = await original_record()
                if field == "missing":
                    await audit.delete(record)
                elif field == "malformed":
                    record.response_payload = "{"
                elif field == "oversized_receipt":
                    record.response_payload = " " * (_MAX_APPROVAL_RESPONSE_BYTES + 1)
                else:
                    data = json.loads(record.response_payload)
                    section, key, value = receipt_fields.get(field, ("review_assignment", "actor_id", run.actor_id))
                    data["response"][section][key] = value
                    record.response_payload = json.dumps(data)
            elif field == "scope":
                (await audit.get(AgentActor, reviewer_id)).scopes = '["verification:read"]'
            elif field == "grant":
                grant = await audit.scalar(select(ProjectMembership).join(
                    Principal, Principal.id == ProjectMembership.principal_id).where(
                    Principal.agent_actor_id == reviewer_id, ProjectMembership.project_id == task.project_id))
                await audit.delete(grant)
            elif field == "role":
                (await audit.get(AgentActor, reviewer_id)).role = "worker"
            elif field == "evidence":
                approval.evidence = {}
            elif field == "newer":
                audit.add(AgentRun(task_id=task_id, actor_id=run.actor_id, status="succeeded",
                                   commit_url=run.commit_url, pr_url=run.pr_url))
            elif field == "submitted_commit":
                run.commit_url = "https://github.com/example/result/commit/" + "b" * 40
            elif field == "submitted_pr":
                run.pr_url = "https://github.com/example/result/pull/2"
            else:
                setattr(approval, field, dict(actor_id=run.actor_id, assignment_id=run.assignment_id,
                        candidate_digest="0" * 64, pr_url="https://github.com/example/result/pull/2",
                        run_id=None)[field])
            await audit.flush()
            assert await counts() == [(reviewer_id, "accepted" if field == "accepted" else "queued", 1)], field
            if field in proof_cases:
                assert assignment_id in await closure_assignments(audit, [reviewer_id], verdict_queue=True), field
                assert approval.state == "pending"
                current_receipt = await receipt(audit, task, approval)
                assert current_receipt.id == approval_id and current_receipt.state == "pending"
            if field in {"brief_revision", "artifact_revision", "title", "submitted_commit", "submitted_pr"}:
                assert assignment_id not in await closure_assignments(audit, [reviewer_id], verdict_queue=True), field
                current_receipt = await receipt(audit, task, approval)
                assert current_receipt.state == "stale" and not current_receipt.close_ready
                if field.startswith("submitted_"):
                    assert "submission_changed" in current_receipt.stale_reasons
            await audit.rollback()
        assert await counts() == []
        if expect_repeat:
            audit.add_all([TaskEvent(task_id=task_id, actor_type="agent", actor_id=reviewer_id,
                                     event_type="agent.verification_approval", payload=duplicate_payload,
                                     idempotency_key=f"history-cardinality-{index}")
                           for index in range(MAX_BOUNDED_LIST_ITEMS - 2)])
            await audit.flush()
            assert await counts() == []
            assert assignment_id in await closure_assignments(audit, [reviewer_id], verdict_queue=True)
            audit.add(TaskEvent(task_id=task_id, actor_id=reviewer_id, actor_type="agent",
                                event_type="agent.verification_approval", payload=duplicate_payload,
                                idempotency_key="history-cardinality-overflow"))
            await audit.flush()
            assert await counts() == [(reviewer_id, "queued", 1)]
            assert assignment_id in await closure_assignments(audit, [reviewer_id], verdict_queue=True)
            current_receipt = await receipt(audit, await audit.get(Task, task_id),
                                            await audit.get(TaskMergeApproval, approval_id))
            assert current_receipt.id == approval_id and current_receipt.state == "pending"
            await audit.rollback()


async def check_changed_submission(factory, request, pm, verifier, reviewer_id, original, held_id, monkeypatch):
    from tests.test_delivery_merge_gate import agent_api

    for field, changed in (("commit_url", "https://github.com/example/result/commit/" + "b" * 40),
                           ("pr_url", "https://github.com/example/result/pull/2")):
        async with factory() as audit:
            run = await audit.get(AgentRun, original["run_id"])
            previous = getattr(run, field)
            setattr(run, field, changed)
            await audit.commit()
        try:
            roster = await request(pm, "actors")
            assert next(row for row in roster if row["id"] == reviewer_id)["queued_assignments"] == 1
            assert [item["assignment"]["id"] for item in (await request(verifier, "me/reviews"))["items"]] == [held_id]
            current = await request(verifier, f"me/reviews/{held_id}/merge-approval")
            assert current["id"] == original["id"] and current["state"] == "stale"
            assert "submission_changed" in current["stale_reasons"] and not current["close_ready"]
            async with agent_api("rest", factory, monkeypatch) as call:
                ok, _ = await call(verifier, "", "POST", "/api/agent/me/reviews/merge-close", body={
                    "assignment_id": held_id, "approval_id": original["id"],
                }, receipt=f"stale-close-{field}")
                assert not ok
        finally:
            async with factory() as audit:
                run = await audit.get(AgentRun, original["run_id"])
                setattr(run, field, previous)
                await audit.commit()
        assert not (await request(verifier, "me/reviews"))["items"]
        assert (await request(verifier, f"me/reviews/{held_id}/merge-approval"))["state"] == "pending"
        roster = await request(pm, "actors")
        assert next(row for row in roster if row["id"] == reviewer_id)["queued_assignments"] == 0


async def check_closure_collection(factory, request, pm, verifier, task, worker_id, reviewer_id, original, held_id):
    """Independent queue selection continues across bounded capacity proof batches."""
    from app.models.task import Task
    from app.models.task_merge_approval import TaskMergeApproval
    from app.query_limits import MAX_BOUNDED_LIST_ITEMS
    from app.services.execution_planning_window import task_context

    async def seed(number, *, held):
        async with factory() as audit:
            tasks = [Task(title="Review collection fixture", status="resolved", project_id=task.project_id,
                          iteration_id=task.iteration_id, assignee_id=task.assignee_id, effort_hours=1.0)
                     for _ in range(number)]
            audit.add_all(tasks)
            await audit.flush()
            # Seal the actual persisted task representation, including floats
            # and ORM defaults, just as a normal approval does.
            (await audit.scalars(select(Task).where(Task.id.in_([row.id for row in tasks]))
                                 .execution_options(populate_existing=True))).all()
            assignments = [AgentTaskAssignment(task_id=row.id, actor_id=reviewer_id, purpose="verification",
                                               state="queued", task_version=row.version) for row in tasks]
            audit.add_all(assignments)
            await audit.flush()
            if held:
                # Current own receipts are hidden even without sufficient
                # original proof to release capacity.
                runs = [AgentRun(task_id=row.id, actor_id=worker_id, status="succeeded",
                                 pr_url=original["pr_url"], commit_url="https://github.com/example/result/commit/" +
                                 original["commit_sha"]) for row in tasks]
                audit.add_all(runs)
                await audit.flush()
                audit.add_all([TaskMergeApproval(task_id=row.id, assignment_id=assignment.id, actor_id=reviewer_id,
                               principal_id=original["principal_id"], reviewed_task_version=row.version,
                               brief_revision=row.brief_revision, artifact_revision=row.artifact_revision,
                               task_context_digest=task_context(row), run_id=run.id, commit_sha=original["commit_sha"],
                               pr_url=original["pr_url"], hold_reason="unconfirmed", evidence={}, state="pending")
                               for row, assignment, run in zip(tasks, assignments, runs, strict=True)])
            ids = [row.id for row in assignments]
            await audit.commit()
            return ids

    async def check(expected_count, actionable):
        roster = await request(pm, "actors")
        assert next(row for row in roster if row["id"] == reviewer_id)["queued_assignments"] == expected_count
        page = await request(verifier, "me/reviews?limit=1")
        first, = page["items"]
        assert page["pagination"]["has_more"]
        cursor = page["pagination"]["next_cursor"]
        page = await request(verifier, f"me/reviews?limit=1&cursor={cursor}")
        second, = page["items"]
        assert not page["pagination"]["has_more"]
        assert {first["assignment"]["id"], second["assignment"]["id"]} == set(actionable)
        receipt_now = await request(verifier, f"me/reviews/{held_id}/merge-approval")
        assert receipt_now["id"] == original["id"] and receipt_now["state"] == "pending"
        return [first["assignment"]["id"], second["assignment"]["id"]]

    synthetic_holds = await seed(MAX_BOUNDED_LIST_ITEMS - 1, held=True)
    synthetic_receipt = await request(verifier, f"me/reviews/{synthetic_holds[-1]}/merge-approval")
    assert synthetic_receipt["state"] == "pending", synthetic_receipt["stale_reasons"]
    actionable = await seed(2, held=False)
    at_limit_order = await check(MAX_BOUNDED_LIST_ITEMS + 1, actionable)
    overflow, = await seed(1, held=True)
    assert await check(MAX_BOUNDED_LIST_ITEMS + 3, actionable) == at_limit_order
    extra_receipt = await request(verifier, f"me/reviews/{overflow}/merge-approval")
    assert extra_receipt["state"] == "pending" and extra_receipt["assignment_id"] == overflow


async def check_mixed_queue(factory, reviewer_id, held_id, next_id, task_factory, db, base):
    """Keep accepted ownership busy while paging only work still needing a verdict."""
    from app.models.agent import AgentActor
    from app.services.agent_work_service import AgentWorkService
    from app.services.review_workload import workload_counts

    extra = await task_factory(assignee=base.member, project_id=base.task.project_id, status="resolved")
    await db.commit()
    async with factory() as audit:
        actor = await audit.get(AgentActor, reviewer_id)
        held = await audit.get(AgentTaskAssignment, held_id)
        held.state = "accepted"
        later = AgentTaskAssignment(task_id=extra.id, actor_id=reviewer_id, purpose="verification",
                                    state="queued", task_version=extra.version, queue_rank=2000)
        audit.add(later)
        await audit.flush()
        audit.info["authority"] = await IdentityService(audit).actor_context(actor)
        service = AgentWorkService(audit)
        counts = {state: n for _, state, n in await workload_counts(audit, [reviewer_id])}
        assert counts == {"accepted": 1, "queued": 2}
        page = await service.get_reviews(actor, limit=1)
        assert [item.assignment.id for item in page.items] == [next_id]
        assert page.pagination.has_more
        cursor = page.pagination.next_cursor
        page = await service.get_reviews(actor, limit=1, cursor=cursor)
        assert [item.assignment.id for item in page.items] == [later.id]
        assert not page.pagination.has_more
        from app.services.agent_service import AgentConflictError
        from app.models.task_merge_approval import TaskMergeApproval

        audit.info.pop("authority")
        approval = await audit.scalar(select(TaskMergeApproval).where(TaskMergeApproval.assignment_id == held_id))
        approval.artifact_revision += 1
        await audit.flush()
        audit.info["authority"] = await IdentityService(audit).actor_context(actor)
        with pytest.raises(AgentConflictError, match="stale_cursor"):
            await service.get_reviews(actor, limit=1, cursor=cursor)
        await audit.rollback()
