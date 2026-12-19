"""Exercise the PM generation fence and independent role clients against disposable queues."""

import asyncio
from contextlib import AsyncExitStack
from copy import deepcopy
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
import json

import httpx
import pytest
from sqlalchemy import select

from app.cli.iteration_coordinator import Connection, Pause, Scope, Writer, activate, coordinate, host, tick
from app.cli.iteration_publish import build_parser
from app.cli.iteration_queue import Runtime
from app.main import app
from app.models.agent import AgentTaskAssignment
from app.models.calendar import Calendar
from app.models.iteration import Iteration
from app.models.operating_teams import OperatingTeam, OperatingTeamMember
from app.schemas.agent_team_setup import AgentTeamRuntimeAcknowledgement
from app.schemas.task_brief import BriefCriterion, TaskBrief
from app.schemas.task_routing import RoutingReviewer, RoutingRung, TaskRouting
from app.services.agent_routing_policy import ROUTING_POLICY_VERSION
from app.services.agent_team_setup_service import AgentTeamTopologyMember
from app.services.task_brief_service import TaskBriefService
from tests.test_agent_team_setup_qualification import default_candidate
from tests.test_pm_harnesses_and_ownership import (
    ADMIN, DATABASES, attach_installation, create_project, routing_base, setup,
)
from tests.test_reviewer_feasibility import assess
from tests.test_team_pm_dispatch import db_session_factory

pytestmark = pytest.mark.usefixtures("deployed_agent_skill_release")


@pytest.mark.parametrize("db_session_factory", DATABASES, indirect=True)
@pytest.mark.parametrize("kinds", [
    ("pi", "claude-code", "antigravity"),
    ("claude-code", "pi", "codex"),
    ("antigravity", "external-queue", "pi"),
    ("codex", "antigravity", "claude-code"),
    ("remote", "remote", "remote"),
])
async def test_independent_queues(db_session, db_session_factory, team_member_factory, task_factory,
                                  tmp_path, monkeypatch, kinds):
    team = await setup(monkeypatch, db_session, db_session_factory, "trusted_local", tmp_path)
    controller = team.manifest.controller
    worker, verifier = team.manifest.workers[0], team.manifest.verifiers[0]
    pm, owner, qa = (team.actors[x.actor_key] for x in (controller, worker, verifier))
    base = await routing_base(db_session, topology=team, actor_key=worker.actor_key,
                              team_member_factory=team_member_factory, task_factory=task_factory, title="Update guide")
    task = base.task
    project = await create_project(db_session, "Guides", (pm,), task, "trusted_local")
    task.effort_hours = 4
    await TaskBriefService(db_session).apply_brief(task, TaskBrief(
        goal="Update guide", scope="Check instructions", verification="Repeat the example",
        acceptance_criteria=[BriefCriterion(id="example", text="The example is reproducible")]), enforce=False)
    await db_session.commit()
    async with AsyncExitStack() as stack:
        async def new_client():
            return await stack.enter_async_context(httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001"))

        client = await new_client()
        async def installation(kind):
            identifier, credential = await attach_installation(
                client, pm, team.sink.keys[controller.actor_key], controller.default_model_binding_key, tmp_path, kind)
            return Scope(project.id, task.iteration_id, pm.id, identifier), Connection(client, credential)

        first, second = await installation("standby"), await installation(kinds[0])
        writer = await activate(*first, 0)
        await writer.check(datetime.now(timezone.utc))
        with pytest.raises(Pause):
            await activate(*second, 1)
        replacement = await activate(*second, 1, handover=True)
        with pytest.raises(Pause):
            await writer.check(datetime.now(timezone.utc))

        async def runtime(spec, kind):
            return Runtime(Connection(await new_client(), team.sink.keys[spec.actor_key]), team.actors[spec.actor_key].id,
                           project.id, task.iteration_id, "runtime-" + spec.default_model_binding_key, kind)

        executor, reviewer = await runtime(worker, kinds[1]), await runtime(verifier, kinds[2])
        command = dict(task_id=task.id, actor_id=owner.id, expected_task_version=task.version,
                       purpose="execution", team_member_id=base.member.id, reviewer_profile_id=qa.profile_id)
        with pytest.raises(Pause):
            await writer.session.call("/agent/assignments", command, key="expired-owner")
        # Isolate scheduling/telemetry inputs from the real assignment, writer and role transactions.
        async def route(version, review):
            _, views, signal, _, _ = workspace()
            scoped = replacement.scope
            selected = views["/tasks/31"]
            selected.update(id=task.id, project_id=project.id, iteration_id=task.iteration_id,
                            version=version, status="resolved" if review else "planned",
                            assignee={"id": base.member.id})
            selected["routing_check"]["assignee_profile_id"] = owner.profile_id
            selected["brief"]["routing"]["reviewer"]["profile_id"] = qa.profile_id
            owners = [pm, owner, qa]
            signals = {}
            for i, current in enumerate(owners):
                row = views["/agent/actors"][i]
                signals[current.id] = dict(signal[row["id"]], actor_id=current.id)
                row.update(id=current.id, profile_id=current.profile_id)
                views["/agent/team-setup/status"]["members"][i]["actor_id"] = current.id
            eligibility = views["/agent/tasks/31/reviewer-feasibility"]
            eligibility.update(task_id=task.id, task_version=version, executor_actor_id=owner.id,
                               reviewer_actor_id=qa.id, reviewer_profile_id=qa.profile_id)
            eligibility["revisions"]["task"] = str(version)
            opts = views["/agent/tasks/31/routing-preview"]
            opts.update(task_id=task.id, current_task_version=version, assessment_task_version=version,
                        reviewer_profile_id=qa.profile_id, purpose="verification" if review else "execution")
            opts["eligible_candidates"][0].update(actor_id=qa.id if review else owner.id,
                                                   profile_id=qa.profile_id if review else owner.profile_id,
                                                   model_binding_id=47 if review else 46)
            plan = views["/agent/planning/iterations/9/readiness"]
            plan["iteration_id"] = task.iteration_id
            assessment = views["/agent/planning/tasks/31/routing-assessment"]
            assessment["assessment"].update(task_id=task.id, task_version=version)

            class Inputs:
                async def call(self, path, body=None, **options):
                    if path in ("/agent/assignments", "/agent/me/pm-harnesses"):
                        return await replacement.session.call(path, body, **options)
                    if path.startswith("/supplier-capacity?"):
                        return {"agents": [signals[int(path.split("=")[-1])]]}
                    if path.startswith("/projects/"):
                        return dict(views["/projects/4"], id=project.id)
                    if path == f"/iterations/{scoped.iteration}":
                        return dict(views["/iterations/9"], project_id=project.id, id=scoped.iteration)
                    if path.endswith("/approvals"):
                        return dict(task_id=task.id, waiting_on=[])
                    name = path.split("?")[0].replace(f"/tasks/{task.id}", "/tasks/31")
                    return views[name.replace(f"/iterations/{scoped.iteration}/", "/iterations/9/")]

            pm_binding = controller.default_model_binding_key
            views["/agent/actors"][0]["eligible_model_bindings"][0]["model_catalog_key"] = pm_binding
            views["/agent/team-setup/status"]["members"][0]["binding_revisions"] = {pm_binding: 1}
            signals[pm.id]["catalog_key"] = pm_binding

            return await tick(replace(replacement, session=Inputs()))

        assigned = await route(task.version, False)
        assert assigned["actor"] == owner.id
        with pytest.raises(Pause):
            await replace(executor, project=project.id + 1).begin()
        with pytest.raises(Pause):
            await replace(executor, kind=kinds[2]).review()
        competitors = await asyncio.gather(executor.begin(), replace(executor, kind="remote").begin(),
                                           return_exceptions=True)
        attempt, = [r for r in competitors if not isinstance(r, BaseException)]
        assert sum(isinstance(r, Pause) for r in competitors) == 1
        with pytest.raises(Pause):
            await replace(executor, kind="other").begin()
        renewed = await attempt.renew()
        for index in range(2):
            version = await renewed.submit(summary="Revised instructions", evidence={"revision": index},
                criteria=[dict(criterion_id="example", criterion_revision=1,
                               state="completed", evidence="Repeated example")])
            routed = await route(version, True)
            assert routed["actor"] == qa.id and routed["purpose"] == "verification"
            review = await reviewer.review()
            assert review.submission["evidence"]["revision"] == index
            if index == 0:
                with pytest.raises(Pause, match="check_original_worker"):
                    await review.decide("reject", reason="Missing a step", evidence={"issue": "missing command"},
                                        return_to=pm.id)
                rejected = await review.decide("reject", reason="Missing a step",
                    evidence={"issue": "missing command"}, return_to=owner.id)
                assert rejected["task"]["status"] == "active"
                assert rejected["rework_assignment"]["actor_id"] == owner.id
                stale = review
                renewed = await (await runtime(worker, "remote")).begin()
                assert "missing command" in str(renewed.context["timeline"])
                assert renewed.context["task"]["brief"]["acceptance_criteria"][0]["id"] == "example"
                reviewer = await runtime(verifier, "remote")
                replacement = await activate(*first, replacement.generation, handover=True)
            else:
                with pytest.raises(Pause):
                    await replace(review, version=stale.version).decide(
                        "pass", reason="Old revision", evidence={"revision": 0})
                accepted = await review.decide("pass", reason="Reproduced", evidence={"revision": 1})
                assert accepted["task"]["is_accepted"] and accepted["task"]["status"] == "closed"
        races = await asyncio.gather(
            *(activate(*installation, replacement.generation, handover=True) for installation in (first, second)),
            return_exceptions=True)
        winner, = [r for r in races if not isinstance(r, BaseException)]
        assert sum(isinstance(r, Pause) for r in races) == 1
        await winner.check(datetime.now(timezone.utc))
        with pytest.raises(Pause, match="writer_changed"):
            await winner.check(winner.expiry)


def coordinator_args(tmp_path, monkeypatch, scope, credential, *, origin="https://service.test",
                     generation=0, handover=False):
    profile = tmp_path / "host.toml"
    profile.write_text(f'''base_url = "{origin}"
secret_refs = {{ writer = "PM_INSTALLATION" }}
authorized_stages = ["plan", "execute", "verify"]
requested_stages = ["plan", "execute", "verify"]
[dispatch]
project_id = {scope.project}
iteration_id = {scope.iteration}
[coordinator]
actor_id = {scope.pm}
installation_id = "{scope.installation}"
secret_ref = "writer"
''')
    monkeypatch.setenv("PM_INSTALLATION", credential)
    args = ["coordinate", "--instance-profile", str(profile), "--expected-generation", str(generation)]
    return build_parser().parse_args(args + (["--handover"] if handover else []))


async def acknowledge_runtimes(client, team, *specs):
    pm_key = team.sink.keys[team.manifest.controller.actor_key]
    for spec in specs:
        status = await Connection(client, pm_key).call("/agent/team-setup/status")
        handoff = next(row["handoff"] for row in status["members"] if row["actor_key"] == spec.actor_key)
        ack = AgentTeamRuntimeAcknowledgement(
            topology_key=handoff["topology_key"], topology_revision=handoff["topology_revision"],
            actor_key=spec.actor_key, role=spec.role, skill_package=handoff["skill_package"],
            profile_revision=handoff["profile_revision"], model_binding_revisions=handoff["model_binding_revisions"],
            server_features=handoff["required_server_features"], runtime_instance_id=handoff["runtime_instance_id"],
            supported_assignment_modes=handoff["supported_assignment_modes"],
            expected_previous_acknowledgement_digest=handoff["previous_acknowledgement_digest"],
        )
        await Connection(client, team.sink.keys[spec.actor_key]).call(
            "/agent/team-setup/onboarding/acknowledge", ack.model_dump(mode="json"))


async def routed_task_workspace(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch):
    team = await setup(monkeypatch, db_session, db_session_factory, "trusted_local", tmp_path)
    controller = team.manifest.controller
    worker, verifier = team.manifest.workers[0], team.manifest.verifiers[0]
    pm, owner, qa = (team.actors[spec.actor_key] for spec in (controller, worker, verifier))
    base = await routing_base(db_session, topology=team, actor_key=worker.actor_key,
                              team_member_factory=team_member_factory, task_factory=task_factory,
                              title="Update guide", skill_key="code")
    task = base.task
    project = await create_project(db_session, "Guides", (pm,), task, "trusted_local")
    project.status = "active"
    iteration = await db_session.get(Iteration, task.iteration_id)
    calendar = await db_session.get(Calendar, iteration.calendar_id)
    today = datetime.now(timezone.utc).date()
    calendar.year = today.year
    iteration.start_date, iteration.end_date = date(today.year, 1, 1), date(today.year, 12, 31)
    task.start_date = task.end_date = today
    task.effort_hours = 8
    await team_member_factory(iteration=iteration, profile=qa.profile)
    parent = await task_factory(iteration=iteration, project_id=project.id, is_summary=True)
    task.parent_id = parent.id
    await TaskBriefService(db_session).apply_brief(task, TaskBrief(
        goal="Update guide", scope="Check instructions", verification="Repeat the example",
        acceptance_criteria=[BriefCriterion(id="example", text="The example is reproducible")],
        routing=TaskRouting(first_rung=RoutingRung(catalog_key=worker.default_model_binding_key),
                            reviewer=RoutingReviewer(catalog_key=verifier.default_model_binding_key,
                                                     profile_id=qa.profile_id))), enforce=False)
    await db_session.commit()
    await assess(db_session, base, {})
    return team, base.task, project, iteration


@pytest.mark.sqlite
@pytest.mark.parametrize("role, issue_code", [
    ("worker", "assignee_models_unknown"),
    ("verifier", "reviewer_has_no_verifier"),
])
async def test_routing_hold_after_withdrawing_project_team_eligibility(
    db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, role, issue_code,
):
    team, task, project, iteration = await routed_task_workspace(
        db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch)
    controller = team.manifest.controller
    worker, verifier = team.manifest.workers[0], team.manifest.verifiers[0]
    pm, owner, qa = (team.actors[spec.actor_key] for spec in (controller, worker, verifier))
    affected = owner if role == "worker" else qa
    service = httpx.ASGITransport(app=app)
    dispatch_requests = []

    async def serve(request):
        if request.method != "GET" and (request.url.path.startswith("/api/agent/assignments")
                                        or request.url.path.endswith("/routing-preview")):
            dispatch_requests.append(request.url.path)
        return await service.handle_async_request(request)

    async with httpx.AsyncClient(base_url="http://localhost:8001", transport=httpx.MockTransport(serve)) as client:
        await acknowledge_runtimes(client, team, worker, verifier)
        installation, credential = await attach_installation(
            client, pm, team.sink.keys[controller.actor_key], controller.default_model_binding_key, tmp_path, "host")
        writer = await activate(Scope(project.id, iteration.id, pm.id, installation),
                                Connection(client, credential), 0)
        roster = OperatingTeam(name="Scoped team")
        db_session.add(roster)
        await db_session.flush()
        project.team_override_id = roster.id
        entries = {actor.id: OperatingTeamMember(team_id=roster.id, agent_id=actor.id) for actor in (pm, owner, qa)}
        db_session.add_all(entries.values())
        await db_session.commit()
        path = f"/tasks/{task.id}"
        before = await writer.session.call(path)
        assert before["agent_readiness"]["start_ready"]
        assert before["routing_check"]["consistent"] and not before["routing_check"]["issues"]

        await db_session.delete(entries[affected.id])
        await db_session.commit()
        after = await writer.session.call(path)
        assert after["version"] == before["version"] and after["agent_readiness"]["start_ready"]
        assert [issue["code"] for issue in after["routing_check"]["issues"]] == [issue_code]
        status = await writer.session.call("/agent/team-setup/status")
        assert status["runtime_ready"]
        member = next(row for row in status["members"] if row["actor_id"] == affected.id)
        assert member["last_seen_at"]

        with pytest.raises(Pause, match="^check_routing_eligibility$") as denied:
            await tick(writer)
        hold = denied.value
        assert (hold.task, hold.owner, hold.codes) == (task.id, role, [issue_code])
        assert datetime.fromisoformat(hold.contact) == datetime.fromisoformat(member["last_seen_at"])
        assert all(text in hold.corrective_action for text in ("project access", "operating team", "enabled binding"))

    assert not dispatch_requests
    assert await db_session.scalar(select(AgentTaskAssignment.id).where(AgentTaskAssignment.task_id == task.id)) is None


@pytest.mark.sqlite
async def test_handoff_dispatch_with_real_readiness_and_revoked_grant(
    db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, capsys,
):
    team, task, project, iteration = await routed_task_workspace(
        db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch)
    controller = team.manifest.controller
    worker, verifier = team.manifest.workers[0], team.manifest.verifiers[0]
    pm, owner, qa = (team.actors[spec.actor_key] for spec in (controller, worker, verifier))

    origin = "http://localhost:8001"
    client_class = httpx.AsyncClient

    def api_client():
        return client_class(base_url=origin, transport=httpx.ASGITransport(app=app))

    pm_key = team.sink.keys[controller.actor_key]
    async with api_client() as initiator:
        await acknowledge_runtimes(initiator, team, worker, verifier)

        primary_id, primary_key = await attach_installation(
            initiator, pm, pm_key, controller.default_model_binding_key, tmp_path, "desktop")
        host_id, host_key = await attach_installation(
            initiator, pm, pm_key, controller.default_model_binding_key, tmp_path, "host")
        writer = await activate(Scope(project.id, iteration.id, pm.id, primary_id),
                                Connection(initiator, primary_key), 0)
        status = await writer.session.call("/agent/team-setup/status")
        members = {row["actor_id"]: row for row in status["members"]}
        assert status["runtime_ready"] and members[pm.id]["pm_harness_sessions_required"] is True
        assert members[pm.id]["runtime_identity"]["state"] == "unknown"
        assert all(members[actor.id]["runtime_identity"]["state"] == "current" for actor in (owner, qa))

        original_scopes = json.loads(qa.scopes)
        assert "verification:write" in original_scopes
        response = await initiator.patch(f"/api/agent/actors/{qa.id}", headers=ADMIN,
                                         json={"scopes": [s for s in original_scopes if s != "verification:write"]})
        assert response.is_success, response.text
        caps = await writer.session.call("/agent/capabilities")
        assert caps["model_aware_routing"]["effective_mode"] == "off"
        assert "model-aware-routing-v1" not in caps["features"]
        status = await writer.session.call("/agent/team-setup/status")
        reviewer = next(row for row in status["members"] if row["actor_id"] == qa.id)
        assert not reviewer["runtime_ready"] and "actor_scope_mismatch" in reviewer["blocker_codes"]
        assert reviewer["last_seen_at"]

    assignment_requests = []
    service = httpx.ASGITransport(app=app)
    forecast_at = datetime.now(timezone.utc).isoformat()

    async def serve(request):
        path = request.url.path
        if path == "/api/agent/assignments" and request.method == "POST":
            assignment_requests.append(json.loads(request.content))
        response = await service.handle_async_request(request)
        if not response.is_success:
            return response
        if path == f"/api/agent/planning/iterations/{iteration.id}/readiness":
            await response.aread()
            plan = response.json()
            # Keep the actual plan, schedule and closure fields while isolating the planning signals.
            plan.update(checkpoints_done=6, risk_count=0, supplier_quota_issues=[])
            return httpx.Response(200, json=plan)
        if path == "/api/supplier-capacity":
            await response.aread()
            forecast = response.json()
            row, = forecast["agents"]
            row.update(account_id=3, account_kind="subscription", status="available", available_units="14", windows=[
                dict(stale=False, remaining="14", reset_pending=False, observed_at=forecast_at),
            ])
            return httpx.Response(200, json=forecast)
        return response

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(serve), **kw))
    scope = Scope(project.id, iteration.id, pm.id, host_id)
    args = coordinator_args(tmp_path, monkeypatch, scope, host_key, origin=origin, generation=1, handover=True)
    args.once = True
    assert await host(args) == 2
    hold = json.loads(capsys.readouterr().out)
    assert hold["action"] == "hold" and hold["reason"] == "actor_scope_mismatch"
    assert hold["owner"] == "verifier" and hold["blocker_codes"] == ["actor_scope_mismatch"]
    assert datetime.fromisoformat(hold["last_contact"]) == datetime.fromisoformat(reviewer["last_seen_at"])
    assert not assignment_requests

    async with api_client() as operator:
        restored = await operator.patch(f"/api/agent/actors/{qa.id}", headers=ADMIN, json={"scopes": original_scopes})
        assert restored.is_success, restored.text
    args.expected_generation = 2
    assert await host(args) == 0
    receipt = json.loads(capsys.readouterr().out)
    assert (receipt["task"], receipt["actor"], receipt["generation"]) == (task.id, owner.id, 3)
    assert len(assignment_requests) == 1 and assignment_requests[0]["reviewer_profile_id"] == qa.profile_id
    async with api_client() as client:
        executor = Runtime(Connection(client, team.sink.keys[worker.actor_key]), owner.id, project.id,
                           iteration.id, default_candidate(owner).catalog.configured_model_alias, "remote")
        attempt = await executor.begin()
        assert attempt is not None
        assert attempt.receipt["assignment"]["id"] == receipt["assignment"]
        assert attempt.receipt["task"]["status"] == "active"


@pytest.mark.sqlite
async def test_team_status_distinguishes_unconfigured_member_from_stale_runtime(
    db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch,
):
    team = await setup(monkeypatch, db_session, db_session_factory, "trusted_local", tmp_path)
    controller = team.manifest.controller
    worker, verifier = team.manifest.workers[0], team.manifest.verifiers[0]
    pm, reviewer = (team.actors[spec.actor_key] for spec in (controller, verifier))
    base = await routing_base(db_session, topology=team, actor_key=worker.actor_key,
                              team_member_factory=team_member_factory, task_factory=task_factory,
                              title="Update guide", skill_key="code")
    project = await create_project(db_session, "Guides", (pm,), base.task, "trusted_local")
    service = httpx.ASGITransport(app=app)
    assignment_requests = []

    async def serve(request):
        if request.method == "POST" and request.url.path == "/api/agent/assignments":
            assignment_requests.append(request.url.path)
        return await service.handle_async_request(request)

    async with httpx.AsyncClient(base_url="http://localhost:8001", transport=httpx.MockTransport(serve)) as client:
        await acknowledge_runtimes(client, team, worker, verifier)
        installation, credential = await attach_installation(
            client, pm, team.sink.keys[controller.actor_key], controller.default_model_binding_key, tmp_path, "host")
        scope = Scope(project.id, base.task.iteration_id, pm.id, installation)
        writer = await activate(scope, Connection(client, credential), 0)
        status = await writer.session.call("/agent/team-setup/status")
        assert status["runtime_ready"]

        reviewer.last_seen_at = datetime.now(timezone.utc) - timedelta(days=1)
        await db_session.commit()
        status = await writer.session.call("/agent/team-setup/status")
        row = next(row for row in status["members"] if row["actor_key"] == verifier.actor_key)
        assert row["configured"] and row["connection_state"] == "stale"
        assert row["blocker_codes"] == ["runtime_stale"]
        with pytest.raises(Pause, match="^reconnect_runtime$") as stale:
            await tick(writer)
        assert stale.value.owner == "verifier"
        assert datetime.fromisoformat(stale.value.contact) == datetime.fromisoformat(row["last_seen_at"])
        assert stale.value.codes == ["runtime_stale"]
        assert not assignment_requests

        member_record = await db_session.scalar(
            select(AgentTeamTopologyMember).where(AgentTeamTopologyMember.actor == reviewer))
        assert member_record is not None
        await db_session.delete(member_record)
        await db_session.commit()
        status = await writer.session.call("/agent/team-setup/status")
        row = next(row for row in status["members"] if row["actor_key"] == verifier.actor_key)
        assert not row["configured"] and row["actor_id"] is None and row["last_seen_at"] is None
        assert row["blocker_codes"] == ["member_not_configured"]
        with pytest.raises(Pause, match="^check_registered_actor$") as missing:
            await tick(writer)
        assert missing.value.owner == "verifier" and missing.value.contact is None
        assert missing.value.codes == ["member_not_configured"]
        assert "registered actor" in missing.value.corrective_action
        assert not assignment_requests


def workspace():
    from app.cli.reviewer_preflight import REVISIONS

    when = datetime.now(timezone.utc)
    scope = Scope(4, 9, 15, "1" * 32)
    team = dict(runtime_ready=True, topology_key="delivery", topology_revision=2, members=[])
    actors = []
    capacity_rows = {}
    for actor, role, scopes in [(15, "pm", ["planning:read", "assignments:write"]),
                                (16, "worker", ["work:execute", "runs:write"]),
                                (17, "verifier", ["verification:read", "verification:write"])]:
        team["members"].append(dict(actor_id=actor, role=role, profile_key=f"{role}-profile", last_seen_at=when.isoformat(),
            runtime_ready=True, acknowledgement_state="current",
            runtime_identity={"state": "unknown" if role == "pm" else "current"},
            pm_harness_sessions_required=role == "pm", blocker_codes=[],
            binding_revisions={role: 1}))
        actors.append(dict(id=actor, role=role, profile_id=actor + 10, scopes=scopes, enabled=True,
            topology_revision=2, topology_key="delivery", project_access=True, running_runs=0, queue_revision=1,
            queued_assignments=0, accepted_assignments=0, eligible_model_bindings=[
                dict(id=actor + 30, revision=1, selectable=True, is_default=True, model_catalog_key=role,
                     model_catalog_id=actor)]))
        capacity_rows[actor] = dict(actor_id=actor, catalog_key=role, catalog_entry_id=actor,
            available_units="14", account_id=3, status="available", account_kind="subscription", windows=[
                dict(stale=False, remaining="14", reset_pending=False, observed_at=when.isoformat())])
    task = dict(id=31, version=5, project_id=4, iteration_id=9, status="planned", priority=1,
                blocked_reason=None, effective_is_deferred=False, children=[], is_composite=False,
                claimed_by=None, agent_working=False,
                delivery_holds=[], accepted_awaiting_merge=False,
                agent_readiness=dict(start_ready=True, blocker_codes=[]),
                start_date="2024-01-01", assignee={"id": 13},
                brief=dict(routing=dict(first_rung=dict(catalog_key="worker"),
                                        reviewer=dict(profile_id=27, catalog_key="verifier"))),
                routing_check=dict(consistent=True, issues=[], assignee_profile_id=26))
    revisions = dict.fromkeys(REVISIONS, "current")
    revisions.update(task="5", assessment="8", rollout="shadow", topology="2", policy=ROUTING_POLICY_VERSION,
                     executor_binding="1", executor_queue="1", reviewer_binding="1", reviewer_queue="1",
                     team="a" * 64, publisher_policy="False")
    views = {
        "/agent/capabilities": dict(actor=actors[0], features=["reviewer-feasibility-v1", "model-aware-routing-v1"],
                                    model_aware_routing=dict(configured_mode="shadow", effective_mode="shadow",
                                                             blocker_codes=[])),
        "/iterations/9": dict(id=9, project_id=4, start_date="2024-01-01", end_date="2099-01-01", closed_on=None),
        "/projects/4": dict(id=4, status="active", timezone="UTC", team_revision=revisions["team"],
                            require_different_review_publisher=False),
        "/iterations/9/tasks": [task], "/tasks/31": task, "/agent/team-setup/status": team,
        "/agent/actors": actors, "/tasks/31/approvals": dict(task_id=31, waiting_on=[]),
        "/agent/me/pm-harnesses": dict(active_installation_id=None, generation=0, sessions_required=False, installations=[
            dict(id=scope.installation, current=True, model_binding_key="pm")]),
        "/agent/planning/iterations/9/readiness": dict(iteration_id=9, closure=dict(closed_on=None, revision=1),
            checkpoints_done=6, risk_count=0, has_schedule=True, inverted_dependencies=[], supplier_quota_issues=[]),
        "/agent/planning/tasks/31/routing-assessment": dict(state="current", assessment=dict(
            id=8, task_id=31, task_version=5, policy_conformant=True, review_mode="independent")),
        "/agent/tasks/31/reviewer-feasibility": dict(status="eligible", task_id=31, task_version=5,
            executor_actor_id=16, executor_binding_id=46, reviewer_profile_id=27, reviewer_binding_id=47,
            reviewer_actor_id=17, assessment_id=8, required_skill_levels={"python": 3},
            observed_skill_levels={"python": 4}, blocker_codes=[], different_publisher_required=False,
            revisions=revisions),
        "/agent/tasks/31/routing-preview": dict(task_id=31, purpose="execution", assessment_id=8,
            generated_at=when.isoformat(), expires_at="2099-01-01T00:00:00Z",
            current_task_version=5, assessment_task_version=5, reviewer_profile_id=27, review_mode="independent",
            policy_version=ROUTING_POLICY_VERSION, topology_key="delivery", topology_revision=2, exclusions=[],
            hard_blocker_codes=[], eligible_candidates=[dict(actor_id=16, profile_id=26, model_binding_id=46,
                                                             eligible=True, model_binding_revision=1,
                                                             actor_queue_revision=1, hard_blocker_codes=[])]),
    }
    dispatched = []

    def respond(request):
        path = request.url.path.removeprefix("/api")
        if path.endswith("/activate"):
            state = views["/agent/me/pm-harnesses"]
            state.update(active_installation_id=scope.installation, generation=1, sessions_required=True,
                         expires_at="2099-01-01T00:00:00Z")
            return httpx.Response(200, json=dict(installation_id=scope.installation, generation=1,
                                                 expires_at=state["expires_at"]))
        if path == "/supplier-capacity":
            return httpx.Response(200, json=dict(agents=[capacity_rows[int(request.url.params["actor_id"])]]))
        if path == "/agent/assignments":
            dispatched.append(json.loads(request.content))
            return httpx.Response(201, json=dict(id=19, **dispatched[-1]))
        return httpx.Response(200, json=views[path])

    return scope, views, capacity_rows, dispatched, respond


@pytest.mark.parametrize("kind", ["claude-code", "pi", "antigravity", "codex", "remote-queue"])
async def test_profile_only_host_after_client_shutdown(kind, tmp_path, monkeypatch, capsys):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    for row in views["/agent/team-setup/status"]["members"]:
        row["kind"] = kind
    task = views["/iterations/9/tasks"].pop()
    async def introduce_work(_):
        views["/iterations/9/tasks"].append(task)
    args = coordinator_args(tmp_path, monkeypatch, scope, INSTALLATION_PREFIX + "c" * 64)
    monkeypatch.setenv("PATH", "")
    original = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: original(transport=httpx.MockTransport(respond), **kw))
    async def next_poll(interval):
        await introduce_work(interval)
        args.once = True
    monkeypatch.setattr(asyncio, "sleep", next_poll)
    assert await host(args) == 0
    waiting, trace = capsys.readouterr().out.splitlines()
    assert json.loads(waiting)["action"] == "waiting"
    assert "wcpm-" not in trace and "PM_INSTALLATION" not in trace
    receipt = json.loads(trace)
    assert (receipt["pm"], receipt["task"], receipt["actor"], receipt["generation"]) == (15, 31, 16, 1)
    assert len(dispatched) == 1 and dispatched[0]["reviewer_profile_id"] == 27


@pytest.mark.parametrize("blocker", [
    {"blocked_reason": "Waiting on a decision"}, {"canceled_at": "2020-01-01T00:00:00Z"},
    {"effective_is_deferred": True}, {"status": "postponed"}, {"status": "closed"}, {"project_id": 5},
    {"min_start_date": "2098-01-01"}, {"agent_working": True}, {"accepted_awaiting_merge": True},
    {"agent_readiness": {"blocker_codes": ["leaf", "dependencies"]}},
])
async def test_nested_selection_skips_unavailable_ancestors(blocker):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    leaf = views["/tasks/31"]
    hidden = dict(leaf, id=1, priority=0)
    unavailable = dict(leaf, id=2, is_composite=True, children=[hidden])
    unavailable.update(blocker)
    inner = dict(leaf, id=3, is_composite=True, children=[leaf])
    root = dict(leaf, id=4, status="active", is_composite=True, children=[unavailable, inner])
    views["/iterations/9/tasks"] = [root]
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        assert (await tick(writer))["task"] == leaf["id"]
    assert [command["task_id"] for command in dispatched] == [leaf["id"]]


@pytest.mark.parametrize("issue, reason, role", [
    ("pm_flag", "reconnect_runtime", "pm"),
    ("pm_unready", "reconnect_runtime", "pm"),
    ("multiple_unready", "reconnect_runtime", "worker"),
    ("pm_stale", "reconnect_runtime", "pm"),
    ("pm_permission", "check_role_access", "pm"),
    ("pm_binding", "verify_binding", "pm"),
    ("pm_team_scope", "actor_scope_mismatch", "pm"),
    ("worker_identity", "reconnect_runtime", "worker"),
    ("reviewer_identity", "reconnect_runtime", "verifier"),
    ("installation", "check_installation", "operator"),
    ("duplicate_installation", "check_installation", "operator"),
    ("session_not_required", "writer_changed", "operator"),
    ("session_expiry", "writer_changed", "operator"),
    ("binding_blocker", "verify_binding", "worker"),
    ("recovered_topology", "check_routing_contract", "operator"),
    ("enforced_rollout", "check_routing_contract", "operator"),
])
async def test_dispatch_requires_current_role_and_writer_evidence(issue, reason, role):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    harnesses = views["/agent/me/pm-harnesses"]
    team = views["/agent/team-setup/status"]
    pm, worker, reviewer = team["members"]
    pm_actor = views["/agent/actors"][0]
    seen = datetime.fromisoformat(pm["last_seen_at"])
    pm["last_seen_at"] = (seen - timedelta(seconds=30)).isoformat()
    harnesses["installations"][0]["last_seen_at"] = seen.isoformat()
    if issue == "pm_flag":
        pm.pop("pm_harness_sessions_required")
        pm["runtime_identity"]["state"] = "current"
    elif issue == "pm_unready":
        team["runtime_ready"] = pm["runtime_ready"] = False
    elif issue == "multiple_unready":
        team["runtime_ready"] = pm["runtime_ready"] = worker["runtime_ready"] = False
        pm["last_seen_at"] = None
    elif issue == "pm_stale":
        pm["last_seen_at"] = "2020-01-01T00:00:00Z"
    elif issue == "pm_permission":
        pm_actor["scopes"].remove("planning:read")
    elif issue == "pm_binding":
        pm_actor["eligible_model_bindings"].clear()
    elif issue == "pm_team_scope":
        team["runtime_ready"] = pm["runtime_ready"] = False
        pm["blocker_codes"] = ["actor_scope_mismatch"]
    elif issue == "worker_identity":
        worker["runtime_identity"]["state"] = "unknown"
    elif issue == "reviewer_identity":
        reviewer["runtime_identity"]["state"] = "unknown"
    elif issue in ("binding_blocker", "recovered_topology"):
        caps = views["/agent/capabilities"]
        caps["model_aware_routing"].update(effective_mode="off", blocker_codes=["model_aware_routing_topology_not_ready"])
        caps["features"].remove("model-aware-routing-v1")
        if issue == "binding_blocker":
            team["runtime_ready"] = worker["runtime_ready"] = False
            worker["blocker_codes"] = ["default_model_binding_mismatch", "unexpected_detail"]
    elif issue == "enforced_rollout":
        views["/agent/capabilities"]["model_aware_routing"].update(
            configured_mode="enforced", effective_mode="enforced")
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        if issue == "installation":
            harnesses["installations"][0]["current"] = False
        elif issue == "duplicate_installation":
            harnesses["installations"].append(dict(harnesses["installations"][0], current=False))
        elif issue == "session_not_required":
            harnesses["sessions_required"] = False
        elif issue == "session_expiry":
            harnesses["expires_at"] = "2098-01-01T00:00:00Z"
        with pytest.raises(Pause, match=reason) as denied:
            await tick(writer)
        assert denied.value.owner == role
        if issue == "binding_blocker":
            assert denied.value.contact and denied.value.codes == ["default_model_binding_mismatch"]
        if issue == "multiple_unready":
            assert denied.value.task == views["/tasks/31"]["id"]
            assert denied.value.contact == worker["last_seen_at"]
        if issue in {"pm_permission", "pm_binding", "pm_team_scope"}:
            assert denied.value.contact == seen.isoformat()
        if issue == "pm_stale":
            assert denied.value.contact == datetime.fromisoformat(pm["last_seen_at"]).isoformat()
        if issue in {"recovered_topology", "enforced_rollout"}:
            hold = denied.value
            assert (hold.contact, hold.task, hold.codes, hold.role_details) == (seen.isoformat(), None, [], {})
            guidance = "restore the server's model-aware-routing-v1" if issue == "recovered_topology" else (
                "restore effective shadow mode"
            )
            assert guidance in hold.corrective_action
    assert not dispatched


@pytest.mark.parametrize("gated", [False, True])
@pytest.mark.parametrize("role, blocker, reason, action", [
    ("worker", "member_not_configured", "check_registered_actor", "registered actor"),
    ("verifier", "member_not_configured", "check_registered_actor", "registered actor"),
    ("worker", "actor_role_mismatch", "check_team_membership", "role and profile"),
    ("verifier", "actor_profile_mismatch", "check_team_membership", "role and profile"),
    ("worker", "actor_not_active", "check_role_access", "actor is active"),
    ("worker", "model_binding_missing_or_disabled", "verify_binding", "model binding"),
    ("verifier", "credential_not_delivered", "check_role_credentials", "credential delivery"),
    ("worker", "credential_delivery_uncertain", "check_role_credentials", "credential delivery"),
    ("worker", "stored_contract_outdated", "check_team_contract", "current role contract"),
    ("verifier", "runtime_instance_not_issued", "configure_runtime", "issue a runtime instance"),
    ("verifier", "runtime_stale", "reconnect_runtime", "Reconnect"),
    ("worker", "runtime_unobserved", "reconnect_runtime", "Reconnect"),
    ("worker", "runtime_acknowledgement_stale", "reconnect_runtime", "acknowledgement"),
])
async def test_team_status_reports_specific_blocker(gated, role, blocker, reason, action):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    caps = views["/agent/capabilities"]
    if gated:
        caps["model_aware_routing"].update(
            effective_mode="off", blocker_codes=["model_aware_routing_topology_not_ready"])
        caps["features"].remove("model-aware-routing-v1")
    team = views["/agent/team-setup/status"]
    row = next(row for row in team["members"] if row["role"] == role)
    team["runtime_ready"] = row["runtime_ready"] = False
    row["blocker_codes"] = [blocker, "private service detail"]
    if blocker == "member_not_configured":
        actors = views["/agent/actors"]
        actors.remove(next(actor for actor in actors if actor["id"] == row["actor_id"]))
        row.update(actor_id=None, configured=False, last_seen_at=None)
        other = next(row for row in team["members"] if row["role"] not in ("pm", role))
        other.update(runtime_ready=False, blocker_codes=["runtime_stale", "private service detail"],
                     last_seen_at="2020-01-01T00:00:00+00:00")
    elif blocker == "runtime_unobserved":
        row["last_seen_at"] = None
    elif blocker == "runtime_stale":
        row["last_seen_at"] = "2020-01-01T00:00:00+00:00"

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await tick(writer)
    assert denied.value.owner == role and denied.value.contact == row["last_seen_at"]
    assert denied.value.codes == [blocker]
    assert action in denied.value.corrective_action
    if blocker == "member_not_configured":
        details = denied.value.role_details
        assert details.keys() == {other["role"]}
        detail = details[other["role"]]
        assert (detail["last_contact"], detail["blocker_codes"]) == (other["last_seen_at"], ["runtime_stale"])
        assert "Reconnect the role's runtime" in detail["corrective_action"]
        assert "private service detail" not in json.dumps(details)
    else:
        assert not denied.value.role_details
    assert not dispatched


@pytest.mark.parametrize("gated", [False, True])
@pytest.mark.parametrize("evidence", [
    "verified", "missing_with_contact", "ambiguous_role", "duplicate_row", "conflicting_actor_id",
    "conflicting_actor_key", "actor_role_mismatch", "invalid_contact",
])
async def test_mixed_team_status_reports_only_verified_contacts(gated, evidence, tmp_path, monkeypatch, capsys):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    if gated:
        caps = views["/agent/capabilities"]
        caps["model_aware_routing"].update(
            effective_mode="off", blocker_codes=["model_aware_routing_topology_not_ready"])
        caps["features"].remove("model-aware-routing-v1")
    team = views["/agent/team-setup/status"]
    team["runtime_ready"] = False
    pm, worker, verifier = team["members"]
    private = "private service detail"
    pm_contact = "2020-01-01T00:00:01+00:00"
    worker_contact = "2020-01-01T00:00:00+00:00"
    unverified_contact = "2020-01-01T00:00:02+00:00"
    pm.update(runtime_ready=False, last_seen_at=pm_contact, blocker_codes=["runtime_acknowledgement_stale", private])
    worker.update(runtime_ready=False, last_seen_at=worker_contact, blocker_codes=["runtime_stale", private],
                  actor_key="execution-actor", corrective_action=private, handoff={"credential": private})
    verifier.update(runtime_ready=False, configured=False, actor_id=None, last_seen_at=None,
                    blocker_codes=["member_not_configured", private])
    if evidence == "missing_with_contact":
        verifier.update(actor_id=17, last_seen_at=unverified_contact)
    elif evidence == "ambiguous_role":
        team["members"].append(dict(worker, actor_id=18, actor_key="another-worker", last_seen_at=unverified_contact))
    elif evidence == "duplicate_row":
        team["members"].append(dict(worker))
    elif evidence == "conflicting_actor_id":
        team["members"].append(dict(worker, role="verifier", actor_key="another-verifier", runtime_ready=True))
    elif evidence == "conflicting_actor_key":
        team["members"].append(dict(worker, role="verifier", actor_id=18, runtime_ready=True))
    elif evidence == "actor_role_mismatch":
        worker["blocker_codes"].append("actor_role_mismatch")
    elif evidence == "invalid_contact":
        worker["last_seen_at"] = private

    calls = []

    def trace(request):
        calls.append((request.method, request.url.path))
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    assert (hold["action"], hold["owner"], hold["reason"]) == ("hold", "verifier", "check_registered_actor")
    assert hold["task"] == (None if gated else views["/tasks/31"]["id"])
    assert (hold["last_contact"], hold["blocker_codes"]) == (None, ["member_not_configured"])
    assert "registered actor" in hold["corrective_action"]
    expected = {"pm": (pm_contact, "runtime_acknowledgement_stale")}
    hidden = [private, credential, SESSION_PREFIX, worker["actor_key"], unverified_contact]
    if evidence in {"verified", "missing_with_contact"}:
        expected["worker"] = (worker_contact, "runtime_stale")
    else:
        hidden.append(worker_contact)
    details = hold["role_details"]
    assert details.keys() == expected.keys()
    for role, (contact, code) in expected.items():
        detail = details[role]
        assert set(detail) == {"last_contact", "blocker_codes", "corrective_action"}
        assert (detail["last_contact"], detail["blocker_codes"]) == (contact, [code])
        assert "Reconnect the role's runtime" in detail["corrective_action"]
    assert all(value not in output.out + output.err for value in hidden)
    team_read = ("GET", "/api/agent/team-setup/status")
    assert calls[-1] == team_read and calls.count(team_read) == 1
    assert [path for method, path in calls if method != "GET"] == [
        f"/api/agent/me/pm-harnesses/{scope.installation}/activate",
    ]
    assert not dispatched


@pytest.mark.parametrize("issue", ["stale", "missing_scope", "missing_status", "scope", "busy", "approval", "capacity", "quota", "binding",
                                    "routing", "expired", "conflict", "plan", "unavailable", "eligibility"])
async def test_hold_before_dispatch(issue):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, signal, dispatched, respond = workspace()
    workers = views["/agent/actors"]
    if issue == "stale":
        views["/agent/team-setup/status"]["members"][1]["last_seen_at"] = "2020-01-01T01:00:00Z"
    elif issue == "missing_status":
        signal[16].pop("status")
    elif issue == "missing_scope":
        workers[1].pop("scopes")
    elif issue == "scope":
        workers[-1]["scopes"] = []
    elif issue == "busy":
        workers[1]["running_runs"] = 1
    elif issue == "approval":
        views["/tasks/31/approvals"]["waiting_on"] = [28]
    elif issue == "capacity":
        signal[16]["actor_id"] = 17
    elif issue == "quota":
        signal[16]["windows"][0]["remaining"] = "0"
    elif issue == "binding":
        workers[1]["eligible_model_bindings"][0]["revision"] += 1
    elif issue == "routing":
        exclude_routing_candidate(views["/agent/tasks/31/routing-preview"], workers[1], "model_tool_missing", "sensitive")
    elif issue == "expired":
        views["/agent/tasks/31/routing-preview"]["expires_at"] = "2020-01-01T01:00:00Z"
    elif issue == "conflict":
        workers[-1]["id"] = workers[1]["id"]
    elif issue == "plan":
        views["/agent/planning/iterations/9/readiness"]["checkpoints_done"] = 4
    elif issue == "unavailable":
        signal[17]["windows"] = []
    elif issue == "eligibility":
        views["/agent/tasks/31/reviewer-feasibility"]["observed_skill_levels"]["python"] = 2
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause) as denied:
            await tick(writer)
        if issue == "routing":
            assert denied.value.codes == ["model_tool_missing"]
        if issue == "expired":
            assert str(denied.value) == "refresh_routing_preview"
            assert (denied.value.owner, denied.value.contact, denied.value.codes) == ("pm", None, [])
        if issue in {"missing_scope", "missing_status"}:
            assert denied.value.owner == "worker" and denied.value.contact
        if issue == "stale":
            assert denied.value.owner == "worker" and denied.value.contact.startswith("2020")
    assert not dispatched


def add_earlier_leaf(views, task_id):
    task = dict(deepcopy(views["/tasks/31"]), id=task_id)
    views[f"/tasks/{task_id}"] = task
    views["/iterations/9/tasks"].append(task)
    for template in (
        "/tasks/{}/approvals", "/agent/planning/tasks/{}/routing-assessment",
        "/agent/tasks/{}/reviewer-feasibility", "/agent/tasks/{}/routing-preview",
    ):
        reply = deepcopy(views[template.format(31)])
        reply.get("assessment", reply)["task_id"] = task_id
        views[template.format(task_id)] = reply
    return task


@pytest.mark.parametrize("case", ["verified", "pending", "ambiguous_first_pm"])
async def test_selected_pm_permission_hold_uses_attributable_writer_contact(case, tmp_path, monkeypatch, capsys):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 30)
    later = views["/tasks/31"]
    harness_path = "/agent/me/pm-harnesses"
    installation, = views[harness_path]["installations"]
    pm, *_ = views["/agent/team-setup/status"]["members"]
    actors = views["/agent/actors"]
    actors[0]["scopes"].remove("planning:read")
    seen = datetime.fromisoformat(pm["last_seen_at"]) - timedelta(seconds=30)
    team_contact, first, latest = [(seen + timedelta(seconds=i)).isoformat() for i in range(3)]
    pm["last_seen_at"] = team_contact
    installation["last_seen_at"] = team_contact
    private = "private service detail"
    installation["detail"] = private
    if case == "pending":
        later["brief"]["routing"]["first_rung"] = None
        later["routing_check"]["issues"] = [dict(code="first_rung_missing", field="first_rung", severity="warning")]

    task_reads, writer_reads, writes = [], [], []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        if path in ("/tasks/30", "/tasks/31"):
            task_reads.append(path)
            if path == "/tasks/30":
                installation["last_seen_at"] = first
            elif case == "pending":
                pm["last_seen_at"] = latest
            else:
                installation["last_seen_at"] = latest
        if path == harness_path:
            writer_reads.append(installation["last_seen_at"])
        if request.method != "GET":
            writes.append(path)
        if path == "/agent/actors" and task_reads == ["/tasks/30"] and case == "ambiguous_first_pm":
            return httpx.Response(200, json=[*actors, dict(actors[0], profile_id=28)])
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    expected_contact = {"verified": latest, "pending": first, "ambiguous_first_pm": team_contact}[case]
    assert (hold["action"], hold["task"], hold["owner"], hold["reason"], hold["last_contact"]) == (
        "hold", earlier["id"], "pm", "check_role_access", expected_contact,
    )
    assert hold["blocker_codes"] == [] and "required scopes" in hold["corrective_action"]
    hidden = (private, credential, SESSION_PREFIX, team_contact, first, latest)
    assert all(value not in output.out + output.err for value in hidden if value != expected_contact)
    assert task_reads == ["/tasks/30", "/tasks/31"]
    assert writer_reads == [team_contact, team_contact, first] + ([] if case == "pending" else [latest])
    assert writes == [f"{harness_path}/{scope.installation}/activate"]
    assert not dispatched


def exclude_routing_candidate(preview, actor, *codes):
    binding, = actor["eligible_model_bindings"]
    preview.update(eligible_candidates=[], hard_blocker_codes=["no_eligible_candidate"], exclusions=[dict(
        actor_id=actor["id"], profile_id=actor["profile_id"], model_binding_id=binding["id"],
        model_binding_revision=binding["revision"], actor_queue_revision=actor["queue_revision"],
        eligible=False, hard_blocker_codes=list(codes))])
    return preview["exclusions"][0]


@pytest.mark.parametrize("code, field, severity, role, reason", [
    ("assignee_models_unknown", "assignee", "warning", "worker", "check_routing_eligibility"),
    ("first_rung_not_assignee_model", "first_rung", "conflict", "worker", "verify_binding"),
    ("first_rung_missing", "first_rung", "warning", "worker", "complete_role_routing"),
    ("catalog_entry_unavailable", "first_rung", "warning", "worker", "check_routing_catalog"),
    ("catalog_entry_unavailable", "escalation", "warning", "worker", "check_routing_catalog"),
    ("catalog_entry_unavailable", "reviewer", "warning", "verifier", "check_routing_catalog"),
    ("reviewer_has_no_verifier", "reviewer", "conflict", "verifier", "check_routing_eligibility"),
    ("reviewer_profile_lacks_model", "reviewer", "warning", "verifier", "check_routing_eligibility"),
    ("reviewer_missing", "reviewer", "warning", "verifier", "complete_role_routing"),
    ("reviewer_profile_is_assignee_profile", "reviewer", "conflict", "verifier", "independent_review_required"),
    ("reviewer_is_first_rung", "reviewer", "warning", "verifier", "check_routing_independence"),
    ("reviewer_publisher_unknown", "reviewer", "conflict", "verifier", "check_routing_independence"),
    ("reviewer_shares_assignee_publisher", "reviewer", "conflict", "verifier", "check_routing_independence"),
    ("reviewer_shares_escalation_publisher", "reviewer", "warning", "verifier", "check_routing_independence"),
    ("contributor_publishers_unknown", "reviewer", "warning", "verifier", "check_routing_independence"),
    ("suggested_first_rung_lower", "first_rung", "warning", "worker", "check_routing_model"),
    ("suggested_first_rung_missing_qualifications", "first_rung", "warning", "worker", "check_routing_model"),
])
async def test_routing_issues_hold_the_planned_role(code, field, severity, role, reason):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    task, = views[f"/iterations/{scope.iteration}/tasks"]
    team = views["/agent/team-setup/status"]
    row = next(member for member in team["members"] if member["role"] == role)
    route = task["brief"]["routing"]
    if code == "first_rung_not_assignee_model":
        worker = next(actor for actor in views["/agent/actors"] if actor["role"] == "worker")
        worker["eligible_model_bindings"] = [dict(worker["eligible_model_bindings"][0], model_catalog_key="other")]
    elif code == "first_rung_missing":
        route["first_rung"] = None
    elif code == "reviewer_missing":
        route["reviewer"] = None
    elif code == "reviewer_profile_is_assignee_profile":
        verifier = next(actor for actor in views["/agent/actors"] if actor["role"] == "verifier")
        route["reviewer"]["profile_id"] = verifier["profile_id"] = task["routing_check"]["assignee_profile_id"]
    message = "private service detail"
    task["routing_check"].update(consistent=severity == "warning", issues=[
        dict(code="private issue", field=field, severity=severity, message=message),
        dict(code=code, field=field, severity=severity, message=message, catalog_key="private catalog"),
    ], suggested_reviewer=dict(profile_id=scope.pm), suggestion=dict(reviewer=dict(profile_id=scope.pm)))
    dispatch_reads = []

    def trace(request):
        path = request.url.path
        if path.endswith("/routing-preview") or path == "/api/supplier-capacity":
            dispatch_reads.append(path)
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await tick(writer)
    hold = denied.value
    assert (hold.task, hold.owner, hold.codes) == (task["id"], role, [code])
    expected_contact = None if field == "escalation" or code == "reviewer_missing" else row["last_seen_at"]
    assert hold.contact == expected_contact
    assert hold.corrective_action and "private" not in hold.corrective_action
    assert not dispatch_reads and not dispatched


@pytest.mark.parametrize("earlier_code, field, code", [
    ("first_rung_missing", "first_rung", "reviewer_profile_lacks_model"),
    ("suggested_first_rung_lower", "first_rung", "reviewer_profile_lacks_model"),
    ("reviewer_is_first_rung", "reviewer", "reviewer_has_no_verifier"),
])
@pytest.mark.parametrize("ambiguous_verifier", [False, True])
async def test_mixed_routing_issues_prefer_verifier_eligibility(earlier_code, field, code, ambiguous_verifier):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    task, = views[f"/iterations/{scope.iteration}/tasks"]
    route = task["brief"]["routing"]
    actors = views["/agent/actors"]
    if earlier_code == "first_rung_missing":
        route["first_rung"] = None
    elif earlier_code == "reviewer_is_first_rung":
        # With publisher policy off, the server emits the shared-model warning first.
        route["reviewer"]["catalog_key"] = route["first_rung"]["catalog_key"]
        actors[-1]["eligible_model_bindings"].clear()
    task["routing_check"].update(routing=deepcopy(route), issues=[
        dict(code=earlier_code, field=field, severity="warning", message="private service detail"),
        dict(code=code, field="reviewer", severity="warning", message="private service detail"),
    ])
    _, worker, verifier = views["/agent/team-setup/status"]["members"]
    verifier["last_seen_at"] = (datetime.fromisoformat(worker["last_seen_at"]) - timedelta(seconds=30)).isoformat()
    if ambiguous_verifier:
        actors.append(dict(actors[-1], id=actors[-1]["id"] + 1))

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match="^check_routing_eligibility$") as denied:
            await tick(writer)
    hold = denied.value
    assert (hold.task, hold.owner, hold.codes) == (task["id"], "verifier", [code])
    assert hold.contact == (None if ambiguous_verifier else verifier["last_seen_at"])
    assert "active registered actor with project access" in hold.corrective_action
    assert "private service detail" not in hold.corrective_action
    if field == "first_rung":
        assert hold.role_details.keys() == ({"worker"} if ambiguous_verifier else {"worker", "verifier"})
        assert hold.role_details["worker"]["last_contact"] == worker["last_seen_at"]
        assert hold.role_details["worker"]["blocker_codes"] == [earlier_code]
    else:
        assert not hold.role_details
    assert not dispatched


@pytest.mark.parametrize("verifier_evidence", ["verified", "ambiguous", "missing", "access_denied"])
async def test_mixed_routing_preserves_verified_contacts_without_extra_reads(verifier_evidence):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    task = views["/tasks/31"]
    actors = views["/agent/actors"]
    pm, worker, verifier = views["/agent/team-setup/status"]["members"]
    now = datetime.fromisoformat(pm["last_seen_at"])
    for seconds, row in enumerate((worker, verifier), start=1):
        row["last_seen_at"] = (now - timedelta(seconds=seconds)).isoformat()
    if verifier_evidence == "ambiguous":
        actors.append(dict(actors[-1], id=actors[-1]["id"] + 1))
    elif verifier_evidence == "missing":
        actors.pop()
    worker_code, verifier_code = "first_rung_not_assignee_model", "reviewer_profile_lacks_model"
    task["brief"]["routing"]["first_rung"]["catalog_key"] = "other-execution-model"
    private = "private service detail"
    task["routing_check"].update(consistent=False, issues=[
        dict(code=worker_code, field="first_rung", severity="conflict", message=private),
        dict(code=verifier_code, field="reviewer", severity="warning", message=private),
        dict(code="catalog_entry_unavailable", field="escalation", severity="warning"),
        dict(code=private, field="reviewer", severity="warning"),
    ])
    reads, writes = [], []

    def trace(request):
        path = request.url.path
        if request.method != "GET":
            writes.append(path)
        if path in {"/api/agent/team-setup/status", "/api/agent/actors", "/api/supplier-capacity"} or (
            path.startswith("/api/team-member-profiles/")
        ):
            reads.append(path)
        if verifier_evidence == "access_denied" and path == "/api/agent/actors":
            return httpx.Response(403, json={"detail": private})
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        reason = "check_access" if verifier_evidence == "access_denied" else "verify_binding"
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await tick(writer)
    hold = denied.value
    assert hold.task == task["id"]
    if verifier_evidence == "access_denied":
        assert (hold.owner, hold.contact) == ("pm", pm["last_seen_at"])
        assert not hold.codes and not hold.role_details
    else:
        assert (hold.owner, hold.contact, hold.codes) == ("worker", worker["last_seen_at"], [worker_code])
        expected = {"worker": (worker, worker_code, "planned model binding, alias and revision")}
        if verifier_evidence == "verified":
            expected["verifier"] = (verifier, verifier_code, "active registered actor with project access")
        assert hold.role_details.keys() == expected.keys()
        for role, (row, code, guidance) in expected.items():
            detail = hold.role_details[role]
            assert (detail["last_contact"], detail["blocker_codes"]) == (row["last_seen_at"], [code])
            assert guidance in detail["corrective_action"]
            assert private not in detail["corrective_action"]
    assert reads == ["/api/agent/team-setup/status", "/api/agent/actors"]
    assert writes == [f"/api/agent/me/pm-harnesses/{scope.installation}/activate"]
    assert not dispatched


@pytest.mark.parametrize("case", [
    "ambiguous_actor", "duplicate_actor_id", "ambiguous_team", "wrong_team_role", "malformed_contact",
    "unknown_profile", "malformed_profile", "unknown_code", "unknown_field", "wrong_field", "invalid_severity",
    "malformed_issue", "malformed_issues", "inconsistent_without_issues", "wrong_check_task", "wrong_check_assignee",
    "wrong_check_route", "wrong_task", "stale_task", "out_of_scope",
])
async def test_routing_hold_requires_unambiguous_evidence_for_contact(case):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    picked, = views[f"/iterations/{scope.iteration}/tasks"]
    path = f"/tasks/{picked['id']}"
    task = views[path] = deepcopy(picked)
    check = task["routing_check"]
    code = "reviewer_profile_lacks_model"
    issue = dict(code=code, field="reviewer", severity="warning", message="private response detail")
    check.update(task_id=task["id"], assignee_id=task["assignee"]["id"], consistent=True, issues=[issue])
    actors = views["/agent/actors"]
    members = views["/agent/team-setup/status"]["members"]
    verifier = next(actor for actor in actors if actor["role"] == "verifier")
    row = next(member for member in members if member["role"] == "verifier")
    if case == "ambiguous_actor":
        actors.append(dict(verifier, id=max(actor["id"] for actor in actors) + 1))
    elif case == "duplicate_actor_id":
        actors.append(dict(verifier, role="worker"))
    elif case == "ambiguous_team":
        members.append(dict(row))
    elif case == "wrong_team_role":
        row["role"] = "worker"
    elif case == "malformed_contact":
        row["last_seen_at"] = {"message": "private response detail"}
    elif case in ("unknown_profile", "malformed_profile"):
        task["brief"]["routing"]["reviewer"]["profile_id"] = None if case == "unknown_profile" else True
    elif case == "unknown_code":
        issue["code"] = "private code"
    elif case == "unknown_field":
        issue["field"] = {"private": "field"}
    elif case == "wrong_field":
        issue["field"] = "first_rung"
    elif case == "invalid_severity":
        issue["severity"] = "private severity"
    elif case == "malformed_issue":
        check["issues"] = ["private issue"]
    elif case == "malformed_issues":
        check["issues"] = issue
    elif case == "inconsistent_without_issues":
        check.update(consistent=False, issues=[])
    elif case == "wrong_check_task":
        check["task_id"] += 1
    elif case == "wrong_check_assignee":
        check["assignee_id"] += 1
    elif case == "wrong_check_route":
        check["routing"] = deepcopy(task["brief"]["routing"])
        check["routing"]["reviewer"]["profile_id"] = scope.pm
    elif case == "wrong_task":
        task["id"] += 1
    elif case == "stale_task":
        task["version"] -= 1
    elif case == "out_of_scope":
        task["project_id"] += 1

    looked_up_role = case in {
        "ambiguous_actor", "duplicate_actor_id", "ambiguous_team", "wrong_team_role", "malformed_contact",
    }
    role_known = looked_up_role or case in ("unknown_profile", "malformed_profile")
    lookups = []

    def trace(request):
        path = request.url.path
        if path in ("/api/agent/team-setup/status", "/api/agent/actors") or path.startswith("/api/team-member-profiles/"):
            lookups.append(path)
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        reason = "check_routing_eligibility" if role_known else "refresh_task"
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await tick(writer)
    hold = denied.value
    assert (hold.task, hold.owner, hold.contact) == (picked["id"], "verifier" if role_known else "pm", None)
    assert hold.codes == ([code] if role_known else [])
    assert bool(hold.corrective_action) == role_known
    assert lookups == (["/api/agent/team-setup/status", "/api/agent/actors"] if looked_up_role else [])
    assert not dispatched


@pytest.mark.parametrize("code, field", [
    ("assignee_models_unknown", "assignee"),
    ("reviewer_is_first_rung", "reviewer"),
    ("contributor_publishers_unknown", "reviewer"),
])
async def test_routing_warning_blocks_affected_task_and_leaves_other_work_eligible(code, field):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    ready, = views[f"/iterations/{scope.iteration}/tasks"]
    held = add_earlier_leaf(views, ready["id"] - 1)
    held["routing_check"]["issues"] = [dict(code=code, field=field, severity="warning")]

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        assert (await tick(writer))["task"] == ready["id"]

    assert [command["task_id"] for command in dispatched] == [ready["id"]]


@pytest.mark.parametrize("earlier_code, field", [
    ("first_rung_missing", "first_rung"),
    ("suggested_first_rung_lower", "first_rung"),
    ("catalog_entry_unavailable", "first_rung"),
    ("reviewer_is_first_rung", "reviewer"),
    ("contributor_publishers_unknown", "reviewer"),
])
@pytest.mark.parametrize("issue, role, reason, code, action", [
    ("stale", "worker", "reconnect_runtime", None, "Reconnect"),
    ("permission", "worker", "check_role_access", None, "required scopes"),
    ("scope_mismatch", "worker", "actor_scope_mismatch", "actor_scope_mismatch", "required scopes"),
    ("profile", "verifier", "check_registered_actor", None, "planned profile"),
    ("eligibility", "verifier", "check_routing_eligibility", "reviewer_has_no_verifier", "active registered actor"),
    ("binding", "worker", "verify_binding", None, "planned model binding"),
    ("tool", "worker", "review_routing_preview", "model_tool_missing", "required tools"),
    ("reviewer", "verifier", "check_independent_reviewer", "required_skill_level_insufficient", "independence"),
    ("review_routing", "verifier", "review_routing_preview", "model_tool_missing", "required tools"),
    ("shared_profile", "verifier", "independent_review_required", None, "independent of the PM and worker"),
    ("publisher_conflict", "verifier", "check_routing_independence", "reviewer_shares_assignee_publisher", "publisher"),
])
async def test_host_prefers_actionable_role_hold_to_routing_advisories(
    earlier_code, field, issue, role, reason, code, action, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    candidate = add_earlier_leaf(views, 30)
    earlier = add_earlier_leaf(views, 29)
    later = views["/tasks/31"]
    _, worker, reviewer = views["/agent/team-setup/status"]["members"]
    _, worker_actor, reviewer_actor = views["/agent/actors"]
    private_detail = "private service detail"
    reviewer["last_seen_at"] = (datetime.fromisoformat(worker["last_seen_at"]) - timedelta(seconds=30)).isoformat()
    if issue == "stale":
        worker["last_seen_at"] = "2020-01-01T01:00:00+00:00"
    elif issue == "permission":
        worker_actor["scopes"].remove("work:execute")
    elif issue == "scope_mismatch":
        worker["blocker_codes"] = [code, private_detail]
    elif issue == "profile":
        views["/agent/actors"].remove(reviewer_actor)
        profile_id = reviewer_actor["profile_id"]
        views[f"/team-member-profiles/{profile_id}"] = dict(id=profile_id, seed_key=reviewer["profile_key"])
    elif issue == "eligibility":
        reviewer_actor["eligible_model_bindings"].clear()
        for task in (candidate, later):
            route = task["brief"]["routing"]
            route["reviewer"]["catalog_key"] = route["first_rung"]["catalog_key"]
            task["routing_check"]["issues"] = [
                dict(code="reviewer_is_first_rung", field="reviewer", severity="warning", message=private_detail),
                dict(code=code, field="reviewer", severity="warning", message=private_detail),
            ]
    elif issue == "publisher_conflict":
        for task in (candidate, later):
            task["routing_check"].update(consistent=False, issues=[
                dict(code=code, field="reviewer", severity="conflict", message=private_detail),
            ])
    elif issue == "binding":
        worker_actor["eligible_model_bindings"].clear()
    elif issue == "shared_profile":
        reviewer_actor["profile_id"] = worker_actor["profile_id"]
        for task in (earlier, candidate, later):
            task["brief"]["routing"]["reviewer"]["profile_id"] = reviewer_actor["profile_id"]
    elif issue == "reviewer":
        for task in (candidate, later):
            views[f"/agent/tasks/{task['id']}/reviewer-feasibility"].update(
                status="blocked", observed_skill_levels={"python": 2},
                blocker_codes=[code, private_detail], next_step=private_detail)
    else:
        if issue == "review_routing":
            earlier["status"] = candidate["status"] = later["status"] = "resolved"
        for task in (candidate, later):
            preview = views[f"/agent/tasks/{task['id']}/routing-preview"]
            if issue == "review_routing":
                preview["purpose"] = "verification"
            exclude_routing_candidate(preview, reviewer_actor if issue == "review_routing" else worker_actor,
                                      code, private_detail)

    route = earlier["brief"]["routing"]
    if earlier_code == "first_rung_missing":
        route["first_rung"] = None
    elif earlier_code == "reviewer_is_first_rung":
        route["reviewer"]["catalog_key"] = route["first_rung"]["catalog_key"]
    earlier["routing_check"].update(routing=deepcopy(route), issues=[
        dict(code=earlier_code, field=field, severity="warning", message=private_detail),
    ])

    task_paths = [f"/api/tasks/{task['id']}" for task in (earlier, candidate, later)]
    task_reads = []
    write_paths = []

    def trace(request):
        path = request.url.path
        if path in task_paths:
            task_reads.append(path)
        if request.method != "GET" and not path.endswith("/routing-preview"):
            write_paths.append(path)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == 2
    output = capsys.readouterr().out
    hold = json.loads(output)
    assert (hold["action"], hold["task"], hold["owner"], hold["reason"]) == ("hold", candidate["id"], role, reason)
    assert hold["last_contact"] == (worker if role == "worker" else reviewer)["last_seen_at"]
    assert hold["blocker_codes"] == ([code] if code else [])
    assert action in hold["corrective_action"]
    assert all(value not in output for value in (private_detail, credential, "wcpm-", "PM_INSTALLATION"))
    assert task_reads == task_paths
    assert write_paths == [f"/api/agent/me/pm-harnesses/{scope.installation}/activate"]
    assert not dispatched


@pytest.mark.parametrize("missing, role", [
    ("verifier_profile", "verifier"),
    ("verifier_profile", "worker"),
    ("verifier_without_holder_or_profile", "worker"),
    ("worker_profile", "verifier"),
    ("unlinked_assignee", "worker"),
    ("worker_catalog", "verifier"),
    ("verifier_catalog", "worker"),
    ("ambiguous_verifier_with_missing_first_rung", "verifier"),
])
@pytest.mark.parametrize("later_eligible", [False, True])
async def test_incomplete_routing_yields_to_current_eligibility(
    missing, role, later_eligible, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 29)
    candidate = add_earlier_leaf(views, 30)
    later = views["/tasks/31"]
    members = views["/agent/team-setup/status"]["members"]
    pm, worker, verifier = members
    now = datetime.fromisoformat(pm["last_seen_at"])
    verifier["last_seen_at"] = (now - timedelta(seconds=10)).isoformat()
    private = "private routing eligibility detail"

    route = earlier["brief"]["routing"]
    if missing == "ambiguous_verifier_with_missing_first_rung":
        route["first_rung"] = None
        route["reviewer"]["profile_id"] = 28
        actors = views["/agent/actors"]
        verifier_actor = actors[-1]
        actors.extend(dict(verifier_actor, id=actor_id, profile_id=28, eligible_model_bindings=[])
                      for actor_id in (18, 19))
        earlier["routing_check"]["issues"] = [
            dict(code="first_rung_missing", field="first_rung", severity="warning", message=private),
            dict(code="reviewer_profile_lacks_model", field="reviewer", severity="warning", message=private),
        ]
    elif missing in {"verifier_profile", "verifier_without_holder_or_profile"}:
        del route["reviewer"]["profile_id"]
        if missing == "verifier_without_holder_or_profile":
            route["reviewer"]["catalog_key"] = "other-review-model"
            earlier["routing_check"]["issues"] = [
                dict(code="reviewer_has_no_verifier", field="reviewer", severity="warning", message=private),
            ]
    elif missing in {"worker_profile", "unlinked_assignee"}:
        earlier["routing_check"]["assignee_profile_id"] = None
        if missing == "unlinked_assignee":
            earlier["routing_check"]["issues"] = [
                dict(code="assignee_models_unknown", field="assignee", severity="warning", message=private),
            ]
    else:
        field = "first_rung" if missing == "worker_catalog" else "reviewer"
        del route[field]["catalog_key"]
    earlier["routing_check"]["routing"] = deepcopy(route)

    if role == "worker":
        actors = views["/agent/actors"]
        alternate = dict(actors[1], id=18, profile_id=28, eligible_model_bindings=[])
        actors.append(alternate)
        affected = dict(worker, actor_id=alternate["id"], profile_key="alternate-worker-profile",
                        last_seen_at=(now - timedelta(seconds=20)).isoformat())
        members.append(affected)
        code, field = "assignee_models_unknown", "assignee"
    else:
        affected = verifier
        code, field = "reviewer_has_no_verifier", "reviewer"
    for task in (candidate,) if later_eligible else (candidate, later):
        if role == "worker":
            task["assignee"] = {"id": 14}
            task["routing_check"]["assignee_profile_id"] = alternate["profile_id"]
        else:
            task["brief"]["routing"]["reviewer"]["catalog_key"] = "other-review-model"
        task["routing_check"]["issues"] = [dict(code=code, field=field, severity="warning", message=private)]

    task_paths = [f"/api/tasks/{task['id']}" for task in (earlier, candidate, later)]
    task_reads, writes = [], []

    def trace(request):
        path = request.url.path
        if path in task_paths:
            task_reads.append(path)
        if request.method != "GET" and not path.endswith("/routing-preview"):
            writes.append(path)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == (0 if later_eligible else 2)
    output = capsys.readouterr()
    result = json.loads(output.out)
    assert all(value not in output.out + output.err for value in (private, credential, SESSION_PREFIX))
    assert task_reads == task_paths * (2 if later_eligible else 1)
    assert writes == [f"/api/agent/me/pm-harnesses/{scope.installation}/activate"] + (
        ["/api/agent/assignments"] if later_eligible else [])
    assert [command["task_id"] for command in dispatched] == ([later["id"]] if later_eligible else [])
    if later_eligible:
        assert (result["action"], result["task"]) == ("assigned", later["id"])
    else:
        assert (result["action"], result["task"], result["owner"], result["reason"]) == (
            "hold", candidate["id"], role, "check_routing_eligibility")
        assert (result["last_contact"], result["blocker_codes"]) == (affected["last_seen_at"], [code])
        assert "active registered actor with project access" in result["corrective_action"]


@pytest.mark.parametrize("earlier_issue", [
    "expired_preview", "expired_exclusion", "expired_verification", "wrong_preview_purpose", "wrong_preview_topology",
    "wrong_preview_actor", "stale_preview_binding", "stale_preview_queue", "generic_preview",
    "task_preview_blocker", "global_model_blocker", "unknown_preview_blocker",
    "insufficient_reviewer", "wrong_reviewer_actor", "wrong_executor_binding", "stale_reviewer_queue",
    "unsupported_executor_skill_blocker", "task_reviewer_blocker",
    "unknown_reviewer_blocker",
])
async def test_host_prefers_current_role_failure_to_unusable_routing_evidence(
    earlier_issue, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 29)
    add_earlier_leaf(views, 30)
    _, worker_actor, verifier_actor = views["/agent/actors"]
    _, worker, verifier = views["/agent/team-setup/status"]["members"]
    verifier["last_seen_at"] = (datetime.fromisoformat(worker["last_seen_at"]) - timedelta(seconds=30)).isoformat()
    private = "private service detail"
    skill = "required_skill_level_insufficient"
    expect_reviewer = earlier_issue in {
        "expired_preview", "expired_exclusion", "expired_verification", "wrong_preview_purpose", "wrong_preview_topology",
        "wrong_preview_actor", "stale_preview_binding", "stale_preview_queue", "generic_preview",
        "task_preview_blocker", "global_model_blocker", "unknown_preview_blocker",
    }
    if expect_reviewer:
        preview = views["/agent/tasks/29/routing-preview"]
        if earlier_issue == "expired_preview":
            preview["expires_at"] = "2020-01-01T00:00:00Z"
        elif earlier_issue == "global_model_blocker":
            preview["hard_blocker_codes"] = ["model_tool_missing"]
        elif earlier_issue == "expired_verification":
            earlier["status"] = "resolved"
            preview.update(purpose="verification", expires_at="2020-01-01T00:00:00Z")
            exclude_routing_candidate(preview, verifier_actor, "model_tool_missing", private)
        else:
            exclusion = exclude_routing_candidate(preview, worker_actor, "model_tool_missing", private)
            if earlier_issue == "expired_exclusion":
                preview["expires_at"] = "2020-01-01T00:00:00Z"
            elif earlier_issue == "wrong_preview_purpose":
                preview["purpose"] = "verification"
            elif earlier_issue == "wrong_preview_topology":
                preview["topology_revision"] += 1
            elif earlier_issue == "wrong_preview_actor":
                exclude_routing_candidate(preview, verifier_actor, "model_tool_missing", private)
            elif earlier_issue == "stale_preview_binding":
                exclusion["model_binding_revision"] += 1
            elif earlier_issue == "stale_preview_queue":
                exclusion["actor_queue_revision"] += 1
            elif earlier_issue == "generic_preview":
                preview["exclusions"] = []
            elif earlier_issue == "task_preview_blocker":
                preview["hard_blocker_codes"].append("task_blocked")
                exclusion["hard_blocker_codes"] = ["task_blocked", private]
            elif earlier_issue == "unknown_preview_blocker":
                exclusion["hard_blocker_codes"] = [private]
        for tid in (30, 31):
            views[f"/agent/tasks/{tid}/reviewer-feasibility"].update(
                status="blocked", observed_skill_levels={"python": 2}, blocker_codes=[skill, private], next_step=private)
        reason, role, contact, code, action = (
            "check_independent_reviewer", "verifier", verifier["last_seen_at"], skill, "independence")
    else:
        reply = views["/agent/tasks/29/reviewer-feasibility"]
        reply.update(status="blocked", observed_skill_levels={"python": 2}, blocker_codes=[skill, private],
                     responsible_role=private, next_step=private)
        if earlier_issue == "insufficient_reviewer":
            reply.update(status="insufficient", assessment_id=None, blocker_codes=["assessment_stale", private])
        elif earlier_issue == "wrong_reviewer_actor":
            reply["reviewer_actor_id"] = worker_actor["id"]
        elif earlier_issue == "wrong_executor_binding":
            reply["executor_binding_id"] += 1
        elif earlier_issue == "stale_reviewer_queue":
            reply["revisions"]["reviewer_queue"] = "2"
        else:
            code = {"unsupported_executor_skill_blocker": "executor_required_skill_unrecognized",
                    "task_reviewer_blocker": "task_blocked",
                    "unknown_reviewer_blocker": private}[earlier_issue]
            reply["blocker_codes"] = [code, private]
        for tid in (30, 31):
            exclude_routing_candidate(views[f"/agent/tasks/{tid}/routing-preview"], worker_actor,
                                      "model_tool_missing", private)
        reason, role, contact, code, action = (
            "review_routing_preview", "worker", worker["last_seen_at"], "model_tool_missing", "required tools")

    task_reads = []
    credential = INSTALLATION_PREFIX + "c" * 64

    def trace(request):
        if request.url.path.startswith("/api/tasks/") and request.url.path.rsplit("/", 1)[-1].isdigit():
            task_reads.append(request.url.path)
        return respond(request)

    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    assert (hold["action"], hold["task"], hold["owner"], hold["reason"]) == ("hold", 30, role, reason)
    assert (hold["last_contact"], hold["blocker_codes"]) == (contact, [code])
    assert action in hold["corrective_action"]
    other_contact = worker["last_seen_at"] if expect_reviewer else verifier["last_seen_at"]
    assert all(value not in output.out + output.err for value in (private, other_contact, credential, SESSION_PREFIX))
    assert task_reads == ["/api/tasks/29", "/api/tasks/30", "/api/tasks/31"]
    assert not dispatched


@pytest.mark.parametrize("code, earlier_blockers, later_eligible", [
    ("executor_required_skill_missing", (), False),
    ("executor_required_skill_level_insufficient", (), False),
    ("executor_required_skill_blocking_weakness", (), False),
    ("executor_required_skill_level_insufficient", (), True),
    ("executor_required_skill_missing", ("verification_profile_not_independent", "model_tool_missing"), False),
    ("executor_required_skill_missing", ("verification_profile_not_independent", "model_tool_missing"), True),
])
async def test_executor_skill_hold_outranks_weaker_diagnostics(
    code, earlier_blockers, later_eligible, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 29)
    add_earlier_leaf(views, 30)
    _, worker, verifier = views["/agent/team-setup/status"]["members"]
    worker_contact = worker["last_seen_at"]
    verifier["last_seen_at"] = (datetime.fromisoformat(worker_contact) - timedelta(seconds=30)).isoformat()
    private = "private service detail"
    if earlier_blockers:
        views["/agent/tasks/29/reviewer-feasibility"].update(
            status="blocked", blocker_codes=[*earlier_blockers, private], next_step=private)
    else:
        earlier["routing_check"]["issues"] = [dict(code="first_rung_missing", field="first_rung", severity="warning")]
    for tid in (30,) if later_eligible else (30, 31):
        views[f"/agent/tasks/{tid}/reviewer-feasibility"].update(
            status="blocked", blocker_codes=[code, private], responsible_role="verifier", next_step=private)

    task_reads, assignment_attempts = [], []

    def trace(request):
        path = request.url.path
        if path in {"/api/tasks/29", "/api/tasks/30", "/api/tasks/31"}:
            task_reads.append(path)
        if path == "/api/agent/assignments":
            assignment_attempts.append(path)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == (0 if later_eligible else 2)
    output = capsys.readouterr()
    result = json.loads(output.out)
    assert task_reads == ["/api/tasks/29", "/api/tasks/30", "/api/tasks/31"] * (2 if later_eligible else 1)
    assert len(assignment_attempts) == (1 if later_eligible else 0)
    assert all(value not in output.out + output.err for value in (
        private, credential, SESSION_PREFIX, verifier["last_seen_at"],
    ))
    if later_eligible:
        assert (result["action"], result["task"]) == ("assigned", 31)
        assert [command["task_id"] for command in dispatched] == [31]
    else:
        assert (result["action"], result["task"], result["owner"], result["reason"]) == (
            "hold", 30, "worker", "check_executor_skills")
        assert (result["last_contact"], result["blocker_codes"]) == (worker_contact, [code])
        assert "select a worker with the required skills" in result["corrective_action"]
        assert not dispatched


@pytest.mark.parametrize("codes, contacted_role, priority", [
    (("model_tool_missing", "verification_profile_not_independent"), "verifier", (5, False)),
    (("model_tool_missing", "required_skill_missing", "vacation_conflict"), "verifier", (5, True)),
    (("model_binding_missing", "planned_model_changed"), "worker", (5, True)),
    (("executor_required_skill_missing", "verification_profile_not_independent"), "verifier", (5, False)),
    (("executor_required_skill_missing", "verification_profile_not_independent"), "worker", (5, True)),
    (("planned_model_changed", "verification_profile_not_independent"), "verifier", (5, False)),
    (("required_skill_missing", "planned_model_changed"), "worker", (5, True)),
    (("verification_profile_not_independent", "workload_limit_exceeded"), "verifier", (3, True)),
    (("workload_limit_exceeded", "vacation_conflict"), "worker", (1, False)),
])
def test_mixed_feasibility_priority_uses_contact_for_primary_blocker_class(codes, contacted_role, priority):
    from app.cli.iteration_coordinator import _feasibility_hold, _hold_priority

    contact = "2026-01-01T00:00:00+00:00"
    roles = {role: (None, None, contact if role == contacted_role else None) for role in ("worker", "verifier")}
    hold = _feasibility_hold(codes, roles)

    assert _hold_priority(hold) == priority
    if contacted_role == "verifier" and "verification_profile_not_independent" in codes:
        detail = hold.role_details["verifier"]
        assert detail["last_contact"] == contact
        assert "verification_profile_not_independent" in detail["blocker_codes"]


def early_feasibility_reply(views, task_id, code):
    reply = views[f"/agent/tasks/{task_id}/reviewer-feasibility"]
    revisions = {key: reply["revisions"][key] for key in ("task", "policy", "team", "assessment")}
    status = "insufficient" if code == "reviewer_inputs_unavailable" else "blocked"
    resolved = code in {"model_binding_missing", "reviewer_inputs_unavailable"}
    reply.update(status=status, reviewer_actor_id=reply["reviewer_actor_id"] if resolved else None,
                 observed_skill_levels={}, revisions=revisions, blocker_codes=[code],
                 responsible_role="operator", next_step_code="runtime",
                 next_step="private service guidance")
    return reply


@pytest.mark.parametrize("code, reason, role, contact_role, guidance, conflict", [
    ("executor_unavailable", "check_routing_eligibility", "worker", "worker", "operating team", False),
    ("reviewer_unavailable", "check_routing_eligibility", "verifier", "verifier", "operating team", False),
    ("actor_topology_incompatible", "check_pm_project_responsibility", "pm", "pm", "project responsibility", False),
    ("model_binding_missing", "check_pair_capabilities", "pm", None, "Reconcile each model binding", False),
    ("reviewer_inputs_unavailable", "check_pair_capabilities", "pm", None, "actor eligibility", False),
    ("actor_topology_incompatible", "check_pm_project_responsibility", "pm", "pm", "membership", True),
    ("model_binding_missing", "check_pair_capabilities", "pm", None, "proposed actor", True),
    ("reviewer_inputs_unavailable", "check_pair_capabilities", "pm", None, "both proposed roles", True),
])
@pytest.mark.parametrize("later_eligible", [False, True])
async def test_early_feasibility_hold_outranks_routing_issues(
    code, reason, role, contact_role, guidance, conflict, later_eligible, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 29)
    add_earlier_leaf(views, 30)
    if conflict:
        earlier["routing_check"].update(consistent=False, issues=[
            dict(code="first_rung_not_assignee_model", field="first_rung", severity="conflict")])
    else:
        earlier["brief"]["routing"]["first_rung"] = None
        earlier["routing_check"]["issues"] = [dict(code="first_rung_missing", field="first_rung", severity="warning")]
    members = views["/agent/team-setup/status"]["members"]
    now = datetime.fromisoformat(members[0]["last_seen_at"])
    for seconds, row in enumerate(members, start=30):
        row["last_seen_at"] = (now - timedelta(seconds=seconds)).isoformat()
    writer_path = "/agent/me/pm-harnesses"
    installation, = views[writer_path]["installations"]
    writer_contact = (now - timedelta(seconds=29)).isoformat()
    contact = next((row["last_seen_at"] for row in members if row["role"] == contact_role), None)
    if contact_role == "pm":
        contact = writer_contact
    for tid in (30,) if later_eligible else (30, 31):
        early_feasibility_reply(views, tid, code)
    pm_denial = code == "actor_topology_incompatible"
    assigns = later_eligible and not pm_denial

    task_reads, feasibility_reads, previews, writes = [], [], [], []

    def trace(request):
        path = request.url.path
        if path in {"/api/tasks/29", "/api/tasks/30", "/api/tasks/31"}:
            task_reads.append(path)
        if path == f"/api{writer_path}" and task_reads[-1:] == ["/api/tasks/30"]:
            installation["last_seen_at"] = writer_contact
        if path.endswith("/reviewer-feasibility"):
            feasibility_reads.append(path)
        if path.endswith("/routing-preview"):
            previews.append(path)
        elif request.method != "GET":
            writes.append(path)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == (0 if assigns else 2)
    output = capsys.readouterr()
    result = json.loads(output.out)
    passes = 2 if assigns else 1
    tasks_read = (29, 30) if pm_denial else (29, 30, 31)
    assert task_reads == [f"/api/tasks/{tid}" for tid in tasks_read] * passes
    assert feasibility_reads == [f"/api/agent/tasks/{tid}/reviewer-feasibility" for tid in tasks_read[1:]] * passes
    assert previews == ["/api/agent/tasks/31/routing-preview"] * (2 if assigns else 0)
    assert writes == [f"/api/agent/me/pm-harnesses/{scope.installation}/activate"] + (
        ["/api/agent/assignments"] if assigns else [])
    hidden = ["private service guidance", credential, SESSION_PREFIX]
    hidden.extend(seen for seen in [writer_contact, *(row["last_seen_at"] for row in members)]
                  if assigns or seen != contact)
    assert all(value not in output.out + output.err for value in hidden)
    if assigns:
        assert (result["action"], result["task"]) == ("assigned", 31)
        assert [command["task_id"] for command in dispatched] == [31]
    else:
        assert (result["action"], result["task"], result["owner"], result["reason"]) == (
            "hold", 30, role, reason)
        assert (result["last_contact"], result["blocker_codes"]) == (contact, [code])
        assert guidance in result["corrective_action"]
        if role in {"worker", "verifier"}:
            assert all(text in result["corrective_action"] for text in ("project access", "enabled binding"))
        assert not dispatched


@pytest.mark.parametrize("code, section, field, value", [("reviewer_unavailable", *change) for change in (
    ("reply", "task_id", 30),
    ("reply", "task_version", 4),
    ("reply", "assessment_id", 9),
    ("reply", "executor_actor_id", 17),
    ("reply", "executor_binding_id", 47),
    ("reply", "reviewer_profile_id", 26),
    ("reply", "reviewer_binding_id", 46),
    ("reply", "reviewer_actor_id", 17),
    ("reply", "reviewer_actor_id", None),
    ("reply", "different_publisher_required", True),
    ("reply", "status", "eligible"),
    ("reply", "blocker_codes", ["executor_unavailable", "reviewer_unavailable"]),
    ("revisions", "task", "4"),
    ("revisions", "assessment", "9"),
    ("revisions", "policy", "stale"),
    ("revisions", "team", "stale"),
    ("revisions", "team", None),
    ("revisions", "reviewer_binding", "stale"),
)] + [
    ("actor_topology_incompatible", "reply", "reviewer_actor_id", 17),
    ("actor_topology_incompatible", "reply", "different_publisher_required", True),
    ("actor_topology_incompatible", "revisions", "team", "stale"),
    ("model_binding_missing", "reply", "reviewer_actor_id", 16),
    ("model_binding_missing", "reply", "reviewer_binding_id", 46),
    ("model_binding_missing", "revisions", "assessment", "9"),
    ("model_binding_missing", "reply", "blocker_codes", ["quota_unavailable"]),
    ("reviewer_inputs_unavailable", "reply", "reviewer_actor_id", None),
    ("reviewer_inputs_unavailable", "reply", "status", "blocked"),
    ("reviewer_inputs_unavailable", "revisions", "rollout", "shadow"),
])
async def test_early_feasibility_hold_requires_matching_evidence(code, section, field, value):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    reply = early_feasibility_reply(views, 31, code)
    record = reply if section == "reply" else reply["revisions"]
    if value is None:
        del record[field]
    else:
        record[field] = value
    if value == "eligible":
        reply["blocker_codes"] = []
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match="^refresh_reviewer_feasibility$") as denied:
            await tick(writer)
    assert (denied.value.task, denied.value.owner, denied.value.contact, denied.value.codes) == (31, "pm", None, [])
    assert not dispatched


@pytest.mark.parametrize("status, code", [
    ("blocked", "task_status_incompatible"),
    ("insufficient", "assessment_missing"),
    ("insufficient", "assessment_stale"),
    ("insufficient", "assessment_low_confidence"),
])
async def test_feasibility_denial_before_assessment_requires_refresh(status, code):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    reply = early_feasibility_reply(views, 31, code)
    reply.update(status=status, assessment_id=None, required_skill_levels={})
    del reply["revisions"]["assessment"]
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match="^refresh_reviewer_feasibility$") as denied:
            await tick(writer)
    assert (denied.value.task, denied.value.owner, denied.value.contact, denied.value.codes) == (31, "pm", None, [])
    assert not dispatched


@pytest.mark.parametrize("codes, routing_issue, field, expected_details", [
    (["model_tool_missing"], "first_rung_missing", "first_rung", {}),
    (["model_tool_missing", "planned_model_changed"], "first_rung_missing", "first_rung",
     {"worker": ["planned_model_changed"]}),
    (["actor_profile_missing"], "first_rung_missing", "first_rung", {}),
    (["actor_topology_incompatible"], "first_rung_not_assignee_model", "first_rung", {}),
    (["model_binding_missing"], "reviewer_profile_lacks_model", "reviewer", {}),
    (["model_binding_disabled"], "reviewer_profile_lacks_model", "reviewer", {}),
    (["runtime_acknowledgement_stale"], "reviewer_profile_lacks_model", "reviewer", {}),
    (["executor_required_skill_missing", "required_skill_missing"], "reviewer_profile_lacks_model", "reviewer",
     {"worker": ["executor_required_skill_missing"], "verifier": ["required_skill_missing"]}),
    pytest.param(["executor_required_skill_missing", "required_skill_missing"], "model_tool_missing", None,
                 {"worker": ["executor_required_skill_missing"], "verifier": ["required_skill_missing"]},
                 id="earlier-anonymous-pair-hold"),
    (["executor_required_skill_missing", "verification_profile_not_independent"], "reviewer_profile_lacks_model",
     "reviewer", {"worker": ["executor_required_skill_missing"], "verifier": ["verification_profile_not_independent"]}),
    (["verification_profile_not_independent", "model_tool_missing"], "reviewer_profile_lacks_model", "reviewer",
     {"verifier": ["verification_profile_not_independent"]}),
    (["executor_required_skill_missing", "model_tool_missing"], "reviewer_profile_lacks_model", "reviewer",
     {"worker": ["executor_required_skill_missing"]}),
    (["verification_profile_not_independent", "model_tool_missing", "executor_required_skill_missing"],
     "reviewer_profile_lacks_model", "reviewer",
     {"worker": ["executor_required_skill_missing"], "verifier": ["verification_profile_not_independent"]}),
    (["planned_model_changed", "model_binding_missing", "required_skill_missing", "executor_required_skill_missing"],
     "reviewer_profile_lacks_model", "reviewer",
     {"worker": ["executor_required_skill_missing", "planned_model_changed"], "verifier": ["required_skill_missing"]}),
])
@pytest.mark.parametrize("later_eligible", [False, True])
async def test_pair_feasibility_hold_outranks_routing_issues(
    codes, routing_issue, field, expected_details, later_eligible, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 29)
    add_earlier_leaf(views, 30)
    feasibility_tasks = (30, 31)
    if field is None:
        views["/agent/tasks/29/reviewer-feasibility"].update(status="blocked", blocker_codes=[routing_issue])
        feasibility_tasks = (29, 30, 31)
    else:
        if routing_issue == "first_rung_missing":
            earlier["brief"]["routing"]["first_rung"] = None
        severity = "conflict" if routing_issue == "first_rung_not_assignee_model" else "warning"
        earlier["routing_check"].update(consistent=severity == "warning", issues=[
            dict(code=routing_issue, field=field, severity=severity)])
    contacts = {}
    members = views["/agent/team-setup/status"]["members"]
    now = datetime.fromisoformat(members[0]["last_seen_at"])
    for seconds, row in enumerate(members):
        row["last_seen_at"] = contacts[row["role"]] = (now - timedelta(seconds=seconds)).isoformat()
    private = "private service detail"
    unknown = "executor_required_skill_unrecognized"
    blockers = codes if codes == ["model_tool_missing"] else [*codes[:1], unknown, *codes[1:], private]
    for tid in (30,) if later_eligible else (30, 31):
        views[f"/agent/tasks/{tid}/reviewer-feasibility"].update(
            status="blocked", blocker_codes=blockers, responsible_role="verifier", next_step=private,
            last_contact=private, role_details={"worker": {"last_contact": private}})

    task_reads, feasibility_reads, previews, writes = [], [], [], []

    def trace(request):
        path = request.url.path
        if path in {"/api/tasks/29", "/api/tasks/30", "/api/tasks/31"}:
            task_reads.append(path)
        if path.endswith("/reviewer-feasibility"):
            feasibility_reads.append(path)
        if path.endswith("/routing-preview"):
            previews.append(path)
        elif request.method != "GET":
            writes.append(path)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == (0 if later_eligible else 2)
    output = capsys.readouterr()
    result = json.loads(output.out)
    passes = 2 if later_eligible else 1
    assert task_reads == ["/api/tasks/29", "/api/tasks/30", "/api/tasks/31"] * passes
    assert feasibility_reads == [f"/api/agent/tasks/{tid}/reviewer-feasibility" for tid in feasibility_tasks] * passes
    assert previews == ["/api/agent/tasks/31/routing-preview"] * (2 if later_eligible else 0)
    assert writes == [f"/api/agent/me/pm-harnesses/{scope.installation}/activate"] + (
        ["/api/agent/assignments"] if later_eligible else [])
    hidden = [private, unknown, credential, SESSION_PREFIX]
    hidden.extend(contact for role, contact in contacts.items() if later_eligible or role not in expected_details)
    assert all(value not in output.out + output.err for value in hidden)
    if later_eligible:
        assert (result["action"], result["task"]) == ("assigned", 31)
        assert "role_details" not in result
        assert [command["task_id"] for command in dispatched] == [31]
    else:
        assert (result["action"], result["task"], result["owner"], result["reason"]) == (
            "hold", 30, "pm", "check_pair_capabilities")
        expected_codes = sorted(code for code in codes if code != "planned_model_changed")
        assert (result["last_contact"], result["blocker_codes"]) == (None, expected_codes)
        assert all(text in result["corrective_action"] for text in (
            "both proposed roles", "runtime readiness", "required skills", "model bindings", "required tools",
        ))
        details = result.get("role_details", {})
        assert details.keys() == expected_details.keys()
        guidance = {
            "executor_required_skill_missing": "select a worker with the required skills",
            "planned_model_changed": "planned execution actor, model binding and binding revision",
            "required_skill_missing": "proposed reviewer's required skills",
            "verification_profile_not_independent": "reviewer actor, profile, model and publisher",
        }
        for role, role_codes in expected_details.items():
            detail = details[role]
            assert (detail["last_contact"], detail["blocker_codes"]) == (contacts[role], role_codes)
            assert all(guidance[code] in detail["corrective_action"] for code in role_codes)
        assert not dispatched


@pytest.mark.parametrize("source, reviewer_code", [
    ("feasibility", None),
    ("preview", None),
    ("feasibility", "verification_profile_not_independent"),
    ("feasibility", "required_skill_missing"),
])
@pytest.mark.parametrize("later_eligible", [False, True])
async def test_planned_binding_hold_outranks_independence(
    source, reviewer_code, later_eligible, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 29)
    add_earlier_leaf(views, 30)
    earlier["routing_check"]["issues"] = [dict(code="reviewer_is_first_rung", field="reviewer", severity="warning")]
    members = views["/agent/team-setup/status"]["members"]
    now = datetime.fromisoformat(members[0]["last_seen_at"])
    for seconds, row in enumerate(members):
        row["last_seen_at"] = (now - timedelta(seconds=seconds)).isoformat()
    worker = views["/agent/actors"][1]
    worker["eligible_model_bindings"][0]["revision"] = 2
    members[1]["binding_revisions"]["worker"] = 2
    code = "planned_model_changed"
    private = "private service detail"
    for tid in (30, 31):
        reply = views[f"/agent/tasks/{tid}/reviewer-feasibility"]
        reply["revisions"]["executor_binding"] = "2"
        preview = views[f"/agent/tasks/{tid}/routing-preview"]
        preview["eligible_candidates"][0]["model_binding_revision"] = 2
        if tid == 31 and later_eligible:
            continue
        # The task still stores the previous revision, while the proposals use the current binding.
        if source == "feasibility":
            blockers = [code, private, reviewer_code] if reviewer_code else [code, private]
            reply.update(status="blocked", blocker_codes=blockers, responsible_role="verifier", next_step=private)
        else:
            exclude_routing_candidate(preview, worker, code, private)["rationale"] = private

    task_reads, writes = [], []

    def trace(request):
        path = request.url.path
        if path in {"/api/tasks/29", "/api/tasks/30", "/api/tasks/31"}:
            task_reads.append(path)
        if request.method != "GET" and not path.endswith("/routing-preview"):
            writes.append(path)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == (0 if later_eligible else 2)
    output = capsys.readouterr()
    result = json.loads(output.out)
    assert task_reads == ["/api/tasks/29", "/api/tasks/30", "/api/tasks/31"] * (2 if later_eligible else 1)
    assert writes == [f"/api/agent/me/pm-harnesses/{scope.installation}/activate"] + (
        ["/api/agent/assignments"] if later_eligible else [])
    assert [command["task_id"] for command in dispatched] == ([31] if later_eligible else [])
    hidden = [private, credential, SESSION_PREFIX, members[0]["last_seen_at"]]
    if later_eligible or reviewer_code is None:
        hidden.append(members[2]["last_seen_at"])
    if later_eligible:
        assert (result["action"], result["task"]) == ("assigned", 31)
        hidden.append(members[1]["last_seen_at"])
    else:
        skill_failure = reviewer_code == "required_skill_missing"
        owner, reason, member, summary_code = (
            ("verifier", "check_independent_reviewer", members[2], reviewer_code) if skill_failure else
            ("worker", "reconcile_planned_binding", members[1], code)
        )
        assert (result["action"], result["task"], result["owner"], result["reason"]) == (
            "hold", 30, owner, reason)
        assert (result["last_contact"], result["blocker_codes"]) == (member["last_seen_at"], [summary_code])
        if reviewer_code:
            details = result["role_details"]
            assert details.keys() == {"worker", "verifier"}
            verifier = details["verifier"]
            assert (verifier["last_contact"], verifier["blocker_codes"]) == (members[2]["last_seen_at"], [reviewer_code])
            guidance = "proposed reviewer's required skills" if skill_failure else "reviewer actor, profile, model"
            assert guidance in verifier["corrective_action"]
            worker = details["worker"]
            assert (worker["last_contact"], worker["blocker_codes"]) == (members[1]["last_seen_at"], [code])
        else:
            assert "role_details" not in result
            worker = result
        assert ("required skills" if skill_failure else "execution actor") in result["corrective_action"]
        assert all(text in worker["corrective_action"] for text in (
            "execution actor", "binding revision", "team revision",
        ))
    assert all(value not in output.out + output.err for value in hidden)


@pytest.mark.parametrize("evidence", ["stale", "partial", "unknown", "access_denied"])
async def test_mixed_feasibility_hides_unverified_details(evidence, tmp_path, monkeypatch, capsys):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    pm, worker, verifier = views["/agent/team-setup/status"]["members"]
    now = datetime.fromisoformat(pm["last_seen_at"])
    worker["last_seen_at"] = (now - timedelta(seconds=1)).isoformat()
    verifier["last_seen_at"] = (now - timedelta(seconds=2)).isoformat()
    private = "private service detail"
    unknown = "executor_required_skill_unrecognized"
    blocked = ["executor_required_skill_missing", private, "required_skill_missing"]
    tid = 31
    if evidence == "access_denied":
        tid = 30
        add_earlier_leaf(views, tid)
    reply = views[f"/agent/tasks/{tid}/reviewer-feasibility"]
    reply.update(status="blocked", blocker_codes=blocked, responsible_role="worker", next_step=private)
    if evidence == "stale":
        reply["revisions"]["executor_binding"] = "2"
    elif evidence == "partial":
        early_feasibility_reply(views, 31, "model_binding_missing")["blocker_codes"] = blocked
    elif evidence == "unknown":
        reply["blocker_codes"] = [unknown, private]

    task_reads, writes = [], []

    def trace(request):
        path = request.url.path
        if path in {"/api/tasks/30", "/api/tasks/31"}:
            task_reads.append(path)
        if request.method != "GET":
            writes.append(path)
        if evidence == "access_denied" and path.endswith("/reviewer-feasibility"):
            return httpx.Response(403, json=reply)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    reason = "check_access" if evidence == "access_denied" else "refresh_reviewer_feasibility"
    contact = pm["last_seen_at"] if evidence == "access_denied" else None
    assert (hold["action"], hold["task"], hold["owner"], hold["reason"]) == ("hold", tid, "pm", reason)
    assert (hold["last_contact"], hold["blocker_codes"]) == (contact, [])
    assert "role_details" not in hold
    hidden = [private, "private service guidance", unknown, credential, SESSION_PREFIX,
              worker["last_seen_at"], verifier["last_seen_at"]]
    assert all(value not in output.out + output.err for value in hidden)
    assert task_reads == [f"/api/tasks/{tid}"]
    assert writes == [f"/api/agent/me/pm-harnesses/{scope.installation}/activate"]
    assert not dispatched


@pytest.mark.parametrize("code", ["quota_unavailable", "model_tool_missing", "actor_topology_incompatible",
                                  "model_binding_missing", "planned_model_changed"])
@pytest.mark.parametrize("field, value", [
    ("status", "insufficient"),
    ("blocker_codes", ["executor_required_skill_unrecognized"]),
    ("blocker_codes", ["quota_unavailable", "model_tool_missing", None]),
    ("task_id", 30),
    ("task_version", 4),
    ("assessment_id", 9),
    ("executor_binding_id", 47),
    ("reviewer_profile_id", 26),
    ("reviewer_actor_id", 16),
    ("different_publisher_required", True),
    ("assessment", "9"),
    ("team", "stale"),
    ("topology", "3"),
    ("publisher_policy", "True"),
    ("contributors", None),
    ("reviewer_binding", "2"),
    ("executor_queue", "2"),
    ("rollout", "unknown"),
    ("rollout", None),
])
async def test_full_feasibility_denial_requires_matching_evidence(code, field, value):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    reply = views["/agent/tasks/31/reviewer-feasibility"]
    reply.update(status="blocked", blocker_codes=["model_aware_routing_topology_not_ready", code],
                 responsible_role="verifier", next_step="private service detail")
    reply["revisions"]["rollout"] = "off"
    record = reply if field in reply else reply["revisions"]
    if value is None:
        del record[field]
    else:
        record[field] = value
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match="^refresh_reviewer_feasibility$") as denied:
            await tick(writer)
    assert (denied.value.task, denied.value.owner, denied.value.contact, denied.value.codes) == (31, "pm", None, [])
    assert not dispatched


@pytest.mark.parametrize("mode", ["off", "enforced"])
async def test_eligible_feasibility_requires_shadow_for_dispatch(mode):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    views["/agent/tasks/31/reviewer-feasibility"]["revisions"]["rollout"] = mode
    previews = []

    def trace(request):
        if request.url.path.endswith("/routing-preview"):
            previews.append(request.url.path)
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match="^refresh_reviewer_feasibility$") as denied:
            await tick(writer)
    assert (denied.value.task, denied.value.codes) == (31, [])
    assert not previews
    assert not dispatched


@pytest.mark.parametrize("source, capability, later_eligible", [
    ("feasibility", None, False),
    ("preview", None, False),
    ("feasibility", None, True),
    ("preview", None, True),
    ("feasibility", "required_skill_level_insufficient", False),
    ("preview", "required_skill_level_insufficient", False),
    ("preview", "model_tool_missing", False),
])
async def test_independence_ranks_below_capability(source, capability, later_eligible, tmp_path, monkeypatch, capsys):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 29)
    add_earlier_leaf(views, 30)
    _, worker_actor, verifier_actor = views["/agent/actors"]
    _, worker, verifier = views["/agent/team-setup/status"]["members"]
    verifier["last_seen_at"] = (datetime.fromisoformat(worker["last_seen_at"]) - timedelta(seconds=30)).isoformat()
    private = "private service detail"
    independence = "verification_publisher_not_independent"
    codes = [independence, capability] if capability else [independence]
    if source == "feasibility":
        views["/projects/4"]["require_different_review_publisher"] = True
        for tid in (29, 30, 31):
            reply = views[f"/agent/tasks/{tid}/reviewer-feasibility"]
            reply["different_publisher_required"] = True
            reply["revisions"]["publisher_policy"] = "True"
        reply = views["/agent/tasks/29/reviewer-feasibility"]
        reply.update(status="blocked", blocker_codes=codes, next_step=private)
        if capability:
            reply["observed_skill_levels"]["python"] = 2
    else:
        earlier["status"] = "resolved"
        preview = views["/agent/tasks/29/routing-preview"]
        preview["purpose"] = "verification"
        exclude_routing_candidate(preview, verifier_actor, *codes)["rationale"] = private
    tool = "model_tool_missing"
    for tid in (30,) if later_eligible else (30, 31):
        exclude_routing_candidate(views[f"/agent/tasks/{tid}/routing-preview"], worker_actor, tool)

    task_reads = []

    def trace(request):
        if request.url.path in {"/api/tasks/29", "/api/tasks/30", "/api/tasks/31"}:
            task_reads.append(request.url.path)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == (0 if later_eligible else 2)
    output = capsys.readouterr()
    result = json.loads(output.out)
    assert task_reads == ["/api/tasks/29", "/api/tasks/30", "/api/tasks/31"] * (2 if later_eligible else 1)
    assert all(value not in output.out + output.err for value in (private, credential, SESSION_PREFIX))
    if later_eligible:
        assert (result["action"], result["task"]) == ("assigned", 31)
        assert [command["task_id"] for command in dispatched] == [31]
    elif capability:
        reason = "review_routing_preview" if capability == tool else "check_independent_reviewer"
        assert (result["action"], result["task"], result["owner"], result["reason"]) == ("hold", 29, "verifier", reason)
        assert (result["last_contact"], result["blocker_codes"]) == (verifier["last_seen_at"], sorted(codes))
        assert ("required tools" if capability == tool else "required skills") in result["corrective_action"]
        assert not dispatched
    else:
        assert (result["action"], result["task"], result["owner"], result["reason"]) == (
            "hold", 30, "worker", "review_routing_preview")
        assert (result["last_contact"], result["blocker_codes"]) == (worker["last_seen_at"], [tool])
        assert "required tools" in result["corrective_action"]
        assert verifier["last_seen_at"] not in output.out + output.err
        assert not dispatched


@pytest.mark.parametrize("scheduling", [(), ("workload_limit_exceeded", "vacation_conflict")])
def test_specialist_skill_is_a_preview_capability_blocker(scheduling):
    from app.cli.iteration_coordinator import _check_routing_preview, _hold_priority

    _, views, _, _, _ = workspace()
    team = views["/agent/team-setup/status"]
    verifier = views["/agent/actors"][2]
    binding, = verifier["eligible_model_bindings"]
    contact = team["members"][2]["last_seen_at"]
    member = (verifier, binding, contact)
    basis = dict(views["/agent/planning/tasks/31/routing-assessment"]["assessment"], review_mode="specialist-independent")
    preview = views["/agent/tasks/31/routing-preview"]
    preview.update(purpose="verification", review_mode=basis["review_mode"])
    now = datetime.fromisoformat(contact)
    independence = "verification_profile_not_independent"
    exclude_routing_candidate(preview, verifier, independence, *scheduling)
    with pytest.raises(Pause, match="^check_routing_independence$") as conflict:
        _check_routing_preview(preview, 31, "verification", basis, team, verifier, "verifier", member, now)

    skill = "verification_specialist_skill_missing"
    exclude_routing_candidate(preview, verifier, independence, skill, *scheduling)
    with pytest.raises(Pause, match="^check_independent_reviewer$") as missing_skill:
        _check_routing_preview(preview, 31, "verification", basis, team, verifier, "verifier", member, now)
    assert missing_skill.value.codes == sorted([independence, skill, *scheduling])
    assert "required skills" in missing_skill.value.corrective_action
    assert _hold_priority(missing_skill.value) > _hold_priority(conflict.value)


@pytest.mark.parametrize("source", ["preview", "feasibility"])
@pytest.mark.parametrize("code", ["workload_limit_exceeded", "vacation_conflict"])
@pytest.mark.parametrize("later", ["skill", "mixed_skill", "eligible", "scheduling"])
async def test_scheduling_holds_yield_to_capability_or_eligible_work(source, code, later, tmp_path, monkeypatch, capsys):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    add_earlier_leaf(views, 29)
    add_earlier_leaf(views, 30)
    worker_actor = views["/agent/actors"][1]
    _, worker, verifier = views["/agent/team-setup/status"]["members"]
    verifier["last_seen_at"] = (datetime.fromisoformat(worker["last_seen_at"]) - timedelta(seconds=30)).isoformat()
    private = "private service detail"
    for tid in (29, 30, 31) if later == "scheduling" else (29,):
        if source == "preview":
            preview = views[f"/agent/tasks/{tid}/routing-preview"]
            exclude_routing_candidate(preview, worker_actor, code, private)["rationale"] = private
        else:
            views[f"/agent/tasks/{tid}/reviewer-feasibility"].update(
                status="blocked", blocker_codes=[code, private], next_step=private)

    skill = "required_skill_level_insufficient"
    if later != "scheduling":
        blockers = [skill, private, code] if later == "mixed_skill" else [skill, private]
        for tid in (30,) if later == "eligible" else (30, 31):
            views[f"/agent/tasks/{tid}/reviewer-feasibility"].update(
                status="blocked", observed_skill_levels={"python": 2}, blocker_codes=blockers, next_step=private)

    task_reads, writes = [], []

    def trace(request):
        path = request.url.path
        if path in {"/api/tasks/29", "/api/tasks/30", "/api/tasks/31"}:
            task_reads.append(path)
        if request.method != "GET" and not path.endswith("/routing-preview"):
            writes.append(path)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assigns = later == "eligible"
    assert await host(args) == (0 if assigns else 2)
    output = capsys.readouterr()
    result = json.loads(output.out)
    assert all(value not in output.out + output.err for value in (private, credential, SESSION_PREFIX))
    assert task_reads == ["/api/tasks/29", "/api/tasks/30", "/api/tasks/31"] * (2 if assigns else 1)
    assert writes == [f"/api/agent/me/pm-harnesses/{scope.installation}/activate"] + (
        ["/api/agent/assignments"] if assigns else [])
    assert [command["task_id"] for command in dispatched] == ([31] if assigns else [])
    if assigns:
        assert (result["action"], result["task"]) == ("assigned", 31)
    elif later == "scheduling":
        owner, contact = ("worker", worker["last_seen_at"]) if source == "preview" else ("pm", None)
        assert (result["action"], result["task"], result["owner"], result["reason"]) == (
            "hold", 29, owner, "check_routing_availability")
        assert (result["last_contact"], result["blocker_codes"]) == (contact, [code])
        assert all(text in result["corrective_action"] for text in ("workload limits", "vacation availability"))
    else:
        assert (result["action"], result["task"], result["owner"], result["reason"]) == (
            "hold", 30, "verifier", "check_independent_reviewer")
        assert (result["last_contact"], result["blocker_codes"]) == (verifier["last_seen_at"], [skill])
        assert "required skills" in result["corrective_action"]
        assert worker["last_seen_at"] not in output.out + output.err
        if later == "mixed_skill":
            assert result["role_details"] == {"verifier": {
                "last_contact": verifier["last_seen_at"], "blocker_codes": [skill],
                "corrective_action": result["corrective_action"],
            }}


@pytest.mark.parametrize("first_role, later_role, chosen", [
    ("unknown", "worker", "later"),
    ("verifier", "unknown", "first"),
    ("worker", "verifier", "first"),
    ("unknown_worker", "verifier", "later"),
    ("unknown_worker", "unknown", "first"),
    ("unknown", "unknown_worker", "first"),
])
async def test_role_hold_order_preserves_known_contact(first_role, later_role, chosen):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    first = add_earlier_leaf(views, 30)
    later = views["/tasks/31"]
    members = {row["role"]: row for row in views["/agent/team-setup/status"]["members"]}
    members["verifier"]["last_seen_at"] = (
        datetime.fromisoformat(members["worker"]["last_seen_at"]) - timedelta(seconds=30)
    ).isoformat()
    for task, role in ((first, first_role), (later, later_role)):
        route = task["brief"]["routing"]
        if role == "unknown":
            route["reviewer"].pop("profile_id")
        elif role == "unknown_worker":
            task["routing_check"].pop("assignee_profile_id")
        elif role == "worker":
            route["first_rung"] = {"configured_model_alias": "planned"}
        else:
            route["reviewer"].pop("catalog_key")

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match="^complete_role_routing$") as denied:
            await tick(writer)
    task, role = (first, first_role) if chosen == "first" else (later, later_role)
    owner = {"unknown": "verifier", "unknown_worker": "worker"}.get(role, role)
    contact = members[role]["last_seen_at"] if role in members else None
    assert (denied.value.task, denied.value.owner, denied.value.contact) == (task["id"], owner, contact)
    assert "complete the planned profile and model" in denied.value.corrective_action
    assert not dispatched


@pytest.mark.parametrize("role", ["worker", "verifier"])
@pytest.mark.parametrize("runtime_blocker", [None, "runtime_stale", "runtime_unobserved"])
async def test_selected_role_diagnostic_survives_incomplete_routing(role, runtime_blocker):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    task = views["/tasks/31"]
    route = task["brief"]["routing"]
    if role == "worker":
        del route["first_rung"]["catalog_key"]
        del route["reviewer"]["profile_id"]
    else:
        del route["reviewer"]["catalog_key"]
        del task["routing_check"]["assignee_profile_id"]
    row = next(row for row in views["/agent/team-setup/status"]["members"] if row["role"] == role)
    if runtime_blocker:
        row["blocker_codes"] = [runtime_blocker, "private runtime detail"]
    if runtime_blocker == "runtime_stale":
        row["last_seen_at"] = "2020-01-01T01:00:00+00:00"
    elif runtime_blocker == "runtime_unobserved":
        row["runtime_identity"]["state"] = "unknown"
        row["last_seen_at"] = None
    reason = "reconnect_runtime" if runtime_blocker else "complete_role_routing"

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await tick(writer)
    hold = denied.value
    assert (hold.task, hold.owner, hold.contact) == (task["id"], role, row["last_seen_at"])
    assert hold.codes == ([runtime_blocker] if runtime_blocker else [])
    assert not dispatched


@pytest.mark.parametrize("issue", ["stale", "permission", "binding", "reviewer", "tool", "expired_preview",
                                   "insufficient_reviewer", "stale_preview_quota", "stale_feasibility_capacity",
                                   "disabled_feasibility", "stale_feasibility_quota", "stale_preview_ownership",
                                   "workload_limit_exceeded", "vacation_conflict", "actor_profile_missing",
                                   "reviewer_profile_missing", "reviewer_profile_mismatch", "stale_pm_topology",
                                   "server_access", "capacity_access"])
async def test_scans_role_holds_for_eligible_work_but_stops_on_access_failure(issue):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 29)
    access_denied = issue in {"server_access", "capacity_access"}
    if access_denied:
        views[f"/agent/tasks/{earlier['id']}/routing-preview"]["expires_at"] = "2020-01-01T00:00:00Z"
    else:
        earlier["routing_check"]["issues"] = [
            dict(code="contributor_publishers_unknown", field="reviewer", severity="warning"),
        ]
    candidate = add_earlier_leaf(views, 30)
    later = views["/tasks/31"]
    if issue in {"stale", "permission"}:
        actor = dict(deepcopy(views["/agent/actors"][1]), id=18, profile_id=28)
        members = views["/agent/team-setup/status"]["members"]
        member = dict(deepcopy(members[1]), actor_id=actor["id"], profile_key="other-worker-profile")
        views["/agent/actors"].append(actor)
        members.append(member)
        candidate["routing_check"]["assignee_profile_id"] = actor["profile_id"]
        if issue == "stale":
            member["last_seen_at"] = "2020-01-01T01:00:00+00:00"
        else:
            actor["scopes"].remove("work:execute")
    elif issue == "binding":
        candidate["brief"]["routing"]["first_rung"]["catalog_key"] = "unavailable"
    elif issue == "reviewer":
        views[f"/agent/tasks/{candidate['id']}/reviewer-feasibility"].update(
            status="blocked", observed_skill_levels={"python": 2},
            blocker_codes=["required_skill_level_insufficient"])
    elif issue == "tool":
        exclude_routing_candidate(views[f"/agent/tasks/{candidate['id']}/routing-preview"],
                                  views["/agent/actors"][1], "model_tool_missing")
    elif issue in {"workload_limit_exceeded", "vacation_conflict", "actor_profile_missing"}:
        exclude_routing_candidate(views[f"/agent/tasks/{candidate['id']}/routing-preview"],
                                  views["/agent/actors"][1], issue)
    elif issue in {"reviewer_profile_missing", "reviewer_profile_mismatch"}:
        views[f"/agent/tasks/{candidate['id']}/reviewer-feasibility"].update(status="blocked", blocker_codes=[issue])
    elif issue == "expired_preview":
        views[f"/agent/tasks/{candidate['id']}/routing-preview"]["expires_at"] = "2020-01-01T00:00:00Z"
    elif issue == "insufficient_reviewer":
        views[f"/agent/tasks/{candidate['id']}/reviewer-feasibility"].update(
            status="insufficient", assessment_id=None, blocker_codes=["assessment_stale"])
    elif issue == "stale_pm_topology":
        reply = early_feasibility_reply(views, candidate["id"], "actor_topology_incompatible")
        reply["revisions"]["team"] = "stale"
    elif issue in {"stale_preview_quota", "stale_preview_ownership"}:
        preview = views[f"/agent/tasks/{candidate['id']}/routing-preview"]
        code = "quota_unavailable" if issue == "stale_preview_quota" else "capacity_owner_missing"
        exclusion = exclude_routing_candidate(preview, views["/agent/actors"][1], code)
        exclusion["model_binding_revision"] += 1
    elif issue == "stale_feasibility_capacity":
        reply = views[f"/agent/tasks/{candidate['id']}/reviewer-feasibility"]
        reply.update(status="blocked", blocker_codes=["capacity_unavailable"])
        reply["revisions"]["reviewer_queue"] = "2"
    elif issue in {"disabled_feasibility", "stale_feasibility_quota"}:
        reply = views[f"/agent/tasks/{candidate['id']}/reviewer-feasibility"]
        reply.update(status="blocked", blocker_codes=["model_aware_routing_topology_not_ready"])
        reply["revisions"]["rollout"] = "off"
        if issue == "stale_feasibility_quota":
            reply["blocker_codes"].append("quota_unavailable")
            reply["revisions"]["reviewer_queue"] = "2"

    task_reads = []

    def trace(request):
        path = request.url.path
        if path in {f"/api/tasks/{task['id']}" for task in (earlier, candidate, later)}:
            task_reads.append(path)
        if issue == "server_access" and path == f"/api/tasks/{candidate['id']}":
            return httpx.Response(403, json={"detail": "private service detail"})
        if (issue == "capacity_access" and path == "/api/supplier-capacity"
                and task_reads[-1] == f"/api/tasks/{candidate['id']}"):
            return httpx.Response(403, json={"detail": "private service detail"})
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        if access_denied:
            with pytest.raises(Pause, match="^check_access$"):
                await tick(writer)
        else:
            receipt = await tick(writer)
            assert (receipt["action"], receipt["task"]) == ("assigned", later["id"])
    assert task_reads == (["/api/tasks/29", "/api/tasks/30"] if access_denied
                          else ["/api/tasks/29", "/api/tasks/30", "/api/tasks/31"] * 2)
    assert [command["task_id"] for command in dispatched] == ([] if access_denied else [later["id"]])


@pytest.mark.parametrize("status", [401, 403])
@pytest.mark.parametrize("route, occurrence, task, contact_source, task_reads", [
    pytest.param("/agent/me/pm-harnesses", 1, None, None, (), id="initial-writer-check"),
    pytest.param("/agent/capabilities", 1, None, None, (), id="capabilities"),
    pytest.param("/projects/4", 1, None, None, (), id="project"),
    pytest.param("/iterations/9/tasks", 1, None, None, (), id="iteration-tasks"),
    pytest.param("/agent/team-setup/status", 1, 29, None, (29,), id="routing-warning-team"),
    pytest.param("/agent/actors", 1, 29, "warning", (29,), id="routing-warning-roster"),
    pytest.param("/tasks/30", 1, 30, "warning", (29, 30), id="task"),
    pytest.param("/agent/team-setup/status", 2, 30, "warning", (29, 30), id="candidate-team"),
    pytest.param("/agent/actors", 2, 30, "candidate", (29, 30), id="actor-roster"),
    pytest.param("/agent/me/pm-harnesses", 2, 30, "candidate", (29, 30), id="candidate-writer-check"),
    pytest.param("/tasks/30/approvals", 1, 30, "candidate", (29, 30), id="approvals"),
    pytest.param("/agent/planning/tasks/30/routing-assessment", 1, 30, "candidate", (29, 30), id="assessment"),
    pytest.param("/agent/tasks/30/reviewer-feasibility", 1, 30, "candidate", (29, 30), id="reviewer-feasibility"),
    pytest.param("/agent/tasks/30/routing-preview", 1, 30, "candidate", (29, 30), id="routing-preview"),
    pytest.param("/agent/capabilities", 2, 30, "candidate", (29, 30), id="confirmation-capabilities"),
    pytest.param("/agent/me/pm-harnesses", 5, 30, "candidate", (29, 30, 29, 30), id="pre-dispatch-writer-check"),
    pytest.param("/agent/assignments", 1, 30, "candidate", (29, 30, 29, 30), id="assignment-write"),
    pytest.param("/agent/me/pm-harnesses", 6, 30, "candidate", (29, 30, 29, 30), id="post-dispatch-writer-check"),
    pytest.param("/tasks/31", 1, 31, "warning", (29, 30, 31), id="after-ambiguous-pm"),
])
async def test_pm_access_denial_stops_poll(
    status, route, occurrence, task, contact_source, task_reads, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 29)
    earlier["brief"]["routing"]["first_rung"] = None
    earlier["routing_check"]["issues"] = [dict(code="first_rung_missing", field="first_rung", severity="warning")]
    add_earlier_leaf(views, 30)
    team = views["/agent/team-setup/status"]
    pm, worker, verifier = team["members"]
    now = datetime.fromisoformat(pm["last_seen_at"])
    for seconds, row in enumerate((pm, worker, verifier), start=1):
        row["last_seen_at"] = (now - timedelta(seconds=seconds)).isoformat()
    unverified_contact = "2024-01-02T03:04:05+00:00"
    views["/agent/capabilities"]["actor"]["last_seen_at"] = unverified_contact
    warning_team = deepcopy(team)
    warning_contact = (now - timedelta(seconds=20)).isoformat()
    warning_team["members"][0]["last_seen_at"] = warning_contact
    contact = {"warning": warning_contact, "candidate": pm["last_seen_at"]}.get(contact_source)

    credential = INSTALLATION_PREFIX + "c" * 64
    private_detail = "private service access detail"
    requests, matching_calls, denied_at = [], [], []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        requests.append((request.method, path))
        session_key = request.headers["X-Agent-API-Key"]
        if path == route and session_key.startswith(SESSION_PREFIX):
            matching_calls.append(session_key)
            if len(matching_calls) == occurrence:
                denied_at.append(len(requests))
                return httpx.Response(status, json=dict(
                    detail=private_detail, session=session_key, last_contact=unverified_contact,
                    corrective_action=private_detail, blocker_codes=["runtime_stale"],
                ))
        if path == "/agent/team-setup/status":
            if requests.count(("GET", path)) == 1:
                return httpx.Response(200, json=warning_team)
            if route == "/tasks/31":
                duplicate = dict(pm, last_seen_at=unverified_contact)
                return httpx.Response(200, json=dict(team, members=[*team["members"], duplicate]))
        if path == "/agent/actors" and route == "/tasks/31" and requests.count(("GET", path)) == 2:
            actors = views[path]
            return httpx.Response(200, json=[*actors, dict(actors[0], id=18)])
        return respond(request)

    async def unexpected_poll(_):
        pytest.fail("Access denial must stop the host immediately")

    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))
    monkeypatch.setattr(asyncio, "sleep", unexpected_poll)

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    assert (hold["action"], hold["reason"], hold["owner"], hold["task"], hold["pm"]) == (
        "hold", "check_access", "pm", task, scope.pm,
    )
    assert hold["last_contact"] == contact and hold["blocker_codes"] == []
    assert all(text in hold["corrective_action"] for text in ("PM session", "planning permission", "project access"))
    hidden = [private_detail, credential, SESSION_PREFIX, *matching_calls, unverified_contact]
    hidden.extend(seen for seen in [warning_contact, *(row["last_seen_at"] for row in (pm, worker, verifier))]
                  if seen != contact)
    assert all(value not in output.out + output.err for value in hidden)
    assert denied_at == [len(requests)]
    assert [path for _, path in requests if path in {"/tasks/29", "/tasks/30", "/tasks/31"}] == [
        f"/tasks/{tid}" for tid in task_reads
    ]
    after_assignment = route == "/agent/me/pm-harnesses" and occurrence == 6
    assignment_attempts = int(after_assignment or route == "/agent/assignments")
    assert requests.count(("POST", "/agent/assignments")) == assignment_attempts
    assert [command["task_id"] for command in dispatched] == ([30] if after_assignment else [])


@pytest.mark.parametrize("status", [401, 403])
@pytest.mark.parametrize("followup, team_hold", [
    pytest.param(None, False, id="immediate-denial"),
    pytest.param("older", False, id="older-contact"),
    pytest.param("invalid", False, id="invalid-contact"),
    pytest.param(None, True, id="team-hold-immediate-denial"),
    pytest.param("older", True, id="team-hold-older-contact"),
    pytest.param("invalid", True, id="team-hold-invalid-contact"),
])
async def test_initial_writer_access_denial_reports_latest_verified_pm_contact(
    status, followup, team_hold, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    tasks = views[f"/iterations/{scope.iteration}/tasks"]
    task, = tasks
    writer_path = "/api/agent/me/pm-harnesses"
    denied_path = writer_path if followup is None else "/api/agent/capabilities"
    installations = views[writer_path.removeprefix("/api")]["installations"]
    installation, = installations
    team = views["/agent/team-setup/status"]
    pm, _, verifier = team["members"]
    contact = pm["last_seen_at"]
    seen = datetime.fromisoformat(contact)
    older = (seen - timedelta(seconds=1)).isoformat()
    unverified = (seen + timedelta(seconds=1)).isoformat()
    if team_hold:
        team["runtime_ready"] = False
        verifier.update(runtime_ready=False, blocker_codes=["actor_scope_mismatch"],
                        last_seen_at=(seen - timedelta(seconds=2)).isoformat())
    installation["last_seen_at"] = older
    installations.append(dict(installation, id="2" * 32, last_seen_at=unverified))
    views["/agent/capabilities"]["actor"]["last_seen_at"] = unverified
    credential = INSTALLATION_PREFIX + "c" * 64
    detail, invalid = "private service access detail", "private invalid timestamp"
    calls = []
    denied_from = None

    def trace(request):
        calls.append((request.method, request.url.path))
        if denied_from is not None and request.url.path == denied_path:
            return httpx.Response(status, json=dict(
                detail=detail, session=request.headers["X-Agent-API-Key"], last_contact=unverified,
                corrective_action=detail, blocker_codes=["runtime_stale"], task=task["id"],
            ))
        return respond(request)

    async def next_poll(_):
        nonlocal denied_from
        assert denied_from is None
        if followup == "invalid":
            installation["last_seen_at"] = {"detail": invalid}
        denied_from = len(calls)

    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))
    monkeypatch.setattr(asyncio, "sleep", next_poll)

    assert await host(args) == 2
    output = capsys.readouterr()
    first, hold = map(json.loads, output.out.splitlines())
    assert denied_from is not None
    assert first["task"] == task["id"]
    if team_hold:
        assert (first["action"], first["reason"], first["owner"]) == ("hold", "actor_scope_mismatch", "verifier")
        assert calls[:denied_from].count(("GET", writer_path)) == 2  # Activation and the first poll's initial check.
    else:
        assert first["action"] == "assigned"
    assert (hold["action"], hold["reason"], hold["owner"], hold["task"]) == ("hold", "check_access", "pm", None)
    expected_contact = older if team_hold and followup is None else contact
    assert (hold["last_contact"], hold["blocker_codes"]) == (expected_contact, [])
    assert all(text in hold["corrective_action"] for text in ("PM session", "planning permission", "project access"))
    assert "role_details" not in hold
    hidden = (detail, invalid, credential, SESSION_PREFIX, contact, older, unverified)
    assert all(value not in output.out + output.err for value in hidden if value != expected_contact)
    second_poll = [("GET", writer_path)]
    if followup is not None:
        second_poll.append(("GET", denied_path))
    assert calls[denied_from:] == second_poll
    assert calls.count(("POST", "/api/agent/assignments")) == (0 if team_hold else 1)
    assert [command["task_id"] for command in dispatched] == ([] if team_hold else [task["id"]])


@pytest.mark.parametrize("phase, status", [
    ("activation", 200), ("activation", 401), ("activation", 403), ("poll", 200),
])
def test_pm_access_guidance_at_activation_and_during_poll(phase, status, tmp_path, monkeypatch, capsys):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    task, = views[f"/iterations/{scope.iteration}/tasks"]
    writer_path = "/agent/me/pm-harnesses"
    caps_path = "/agent/capabilities"
    installation, = views[writer_path]["installations"]
    pm = views["/agent/team-setup/status"]["members"][0]
    first_seen = datetime.fromisoformat(pm["last_seen_at"]) - timedelta(seconds=30)
    pm["last_seen_at"] = first_seen.isoformat()
    contact = (first_seen + timedelta(seconds=1)).isoformat()
    unverified = (first_seen + timedelta(seconds=2)).isoformat()
    detail, next_step, principal_id = "private membership notice", "private server guidance", 719_438_621_905
    notice = dict(code="no_project_membership", message=detail, principal_id=principal_id,
                  next_step=dict(kind="ask_for_project_role", authority="project_grant", message=next_step))
    credential = INSTALLATION_PREFIX + "c" * 64
    calls = []
    second_poll = None

    def trace(request):
        path = request.url.path.removeprefix("/api")
        calls.append((request.method, path))
        if path == caps_path and (phase == "activation" or second_poll is not None):
            caps = views[caps_path]
            return httpx.Response(status, json=dict(caps, access_notice=notice, detail=detail,
                                                    actor=dict(caps["actor"], last_seen_at=unverified)))
        return respond(request)

    async def next_poll(_):
        nonlocal second_poll
        assert second_poll is None, "A membership denial must stop the host immediately"
        second_poll = len(calls)
        installation["last_seen_at"] = contact

    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))
    monkeypatch.setattr(asyncio, "sleep", next_poll)

    assert coordinate(args) == 2
    output = capsys.readouterr()
    results = list(map(json.loads, output.out.splitlines()))
    hold = results[-1]
    assert (hold["action"], hold["reason"]) == ("hold", "check_access")
    assert "role_details" not in hold
    hidden = (detail, next_step, str(principal_id), notice["code"], credential, SESSION_PREFIX,
              pm["last_seen_at"], unverified)
    assert all(value not in output.out + output.err for value in hidden)
    if phase == "activation":
        assert len(results) == 1 and second_poll is None
        assert hold["owner"] == "operator" and hold.get("last_contact") is None
        expected_guidance = "project membership" if status == 200 else "PM credential, project access"
        assert expected_guidance in hold["corrective_action"]
        assert calls == [("GET", caps_path)] and not dispatched
        return

    first, _ = results
    assert (first["action"], first["task"]) == ("assigned", task["id"])
    assert (hold["owner"], hold["task"]) == ("pm", None)
    assert (hold["last_contact"], hold["blocker_codes"]) == (contact, [])
    assert "project membership" in hold["corrective_action"]
    assert second_poll is not None and calls[second_poll:] == [("GET", writer_path), ("GET", caps_path)]
    assert calls.count(("POST", "/agent/assignments")) == 1
    assert [command["task_id"] for command in dispatched] == [task["id"]]


@pytest.mark.parametrize("status", [401, 403])
async def test_initial_writer_access_denial_keeps_contact_isolated_to_the_writer(status):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    writer_path = "/api/agent/me/pm-harnesses"
    pm = views["/agent/team-setup/status"]["members"][0]
    contact = pm["last_seen_at"]
    calls = []
    handback = deny = False

    def trace(request):
        calls.append((request.method, request.url.path))
        if deny:
            return httpx.Response(status, json={"detail": "private service access detail"})
        if handback and request.url.path == "/api/agent/team-setup/status":
            views[writer_path.removeprefix("/api")]["generation"] += 1
            pm["last_seen_at"] = (datetime.fromisoformat(contact) + timedelta(seconds=1)).isoformat()
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        assert (await tick(writer))["action"] == "assigned"
        handback = True
        with pytest.raises(Pause, match="^writer_changed$"):
            await tick(writer)
        deny = True
        cases = [
            (writer, contact),
            (Writer(scope, writer.session, writer.generation, writer.expiry), None),
            (replace(writer), None),
            (replace(writer, session=Connection(http, SESSION_PREFIX + "d" * 64)), None),
            (replace(writer, generation=writer.generation + 1), None),
            (replace(writer, scope=replace(scope, installation="2" * 32)), None),
        ]
        for candidate, expected_contact in cases:
            calls.clear()
            with pytest.raises(Pause, match="^check_access$") as denied:
                await tick(candidate)
            hold = denied.value
            assert (hold.owner, hold.task, hold.contact) == ("pm", None, expected_contact)
            assert calls == [("GET", writer_path)]
    assert len(dispatched) == 1


@pytest.mark.parametrize("writer_timeout", [False, True])
async def test_pending_pm_contact_stays_with_the_writer_until_its_fence_is_checked(writer_timeout):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    writer_path, caps_path = "/agent/me/pm-harnesses", "/agent/capabilities"
    harnesses = views[writer_path]
    team = views["/agent/team-setup/status"]
    pm, _, verifier = team["members"]
    older = (datetime.fromisoformat(pm["last_seen_at"]) - timedelta(seconds=1)).isoformat()
    harnesses["installations"][0]["last_seen_at"] = older
    if not writer_timeout:
        team["runtime_ready"] = False
        verifier.update(runtime_ready=False, blocker_codes=["actor_scope_mismatch"])
    private_detail = "private service access detail"
    calls = []
    deny = False

    def trace(request):
        path = request.url.path.removeprefix("/api")
        calls.append((request.method, path))
        if writer_timeout and calls[-2:] == [("GET", "/agent/actors"), ("GET", writer_path)]:
            raise httpx.ReadTimeout(private_detail, request=request)
        if deny and path == caps_path:
            return httpx.Response(403, json={"last_contact": pm["last_seen_at"], "corrective_action": private_detail})
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        reason = "retry_read" if writer_timeout else "actor_scope_mismatch"
        with pytest.raises(Pause, match=f"^{reason}$"):
            await tick(writer)
        assert ("POST", "/agent/assignments") not in calls
        deny = True
        calls.clear()
        with pytest.raises(Pause, match="^check_access$") as denied:
            await tick(replace(writer))
        assert (denied.value.task, denied.value.contact) == (None, older)
        assert calls == [("GET", writer_path), ("GET", caps_path)]

        if writer_timeout:
            calls.clear()
            with pytest.raises(Pause, match="^check_access$") as denied:
                await tick(writer)
            hold = denied.value
            assert (hold.owner, hold.task, hold.contact) == ("pm", None, pm["last_seen_at"])
            assert all(text in hold.corrective_action for text in ("PM session", "planning permission", "project access"))
            assert private_detail not in hold.corrective_action
            assert calls == [("GET", writer_path), ("GET", caps_path)]

        harnesses["generation"] += 1
        calls.clear()
        with pytest.raises(Pause, match="^writer_changed$") as changed:
            await tick(writer)
        assert (changed.value.task, changed.value.contact) == (None, None)
        assert calls == [("GET", writer_path)]
    assert not dispatched


@pytest.mark.parametrize("status", [401, 403])
@pytest.mark.parametrize("prior_contact, seen, expected_contact", [
    (None, "2024-01-02T03:04:05Z", "2024-01-02T03:04:05+00:00"),
    (None, None, None),
    (None, "2024-01-02T03:04:05", None),
    (None, {"detail": "private timestamp detail"}, None),
    pytest.param("2024-01-02T03:04:04Z", None, "2024-01-02T03:04:04+00:00", id="missing-after-prior-contact"),
    pytest.param("2024-01-02T03:04:04Z", "2024-01-02T03:04:05Z", "2024-01-02T03:04:05+00:00",
                 id="newer-than-prior-contact"),
])
async def test_pm_access_denial_uses_only_verified_writer_contact(status, prior_contact, seen, expected_contact):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    installations = views["/agent/me/pm-harnesses"]["installations"]
    installation, = installations
    installations.insert(0, dict(installation, id="2" * 32, last_seen_at="2025-01-02T03:04:05Z"))
    views[f"/iterations/{scope.iteration}/tasks"].clear()
    calls = []
    deny = False

    def trace(request):
        if request.headers["X-Agent-API-Key"].startswith(SESSION_PREFIX):
            calls.append((request.method, request.url.path))
            if deny and request.url.path == "/api/agent/capabilities":
                return httpx.Response(status, json={"detail": "private service access detail"})
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        if prior_contact is not None:
            installation["last_seen_at"] = prior_contact
            assert (await tick(writer))["action"] == "waiting"
        installation["last_seen_at"] = seen
        calls.clear()
        deny = True
        with pytest.raises(Pause, match="^check_access$") as denied:
            await tick(writer)
    assert (denied.value.owner, denied.value.task, denied.value.contact) == ("pm", None, expected_contact)
    assert calls == [("GET", "/api/agent/me/pm-harnesses"), ("GET", "/api/agent/capabilities")]
    assert not dispatched


@pytest.mark.parametrize("status", [401, 403])
@pytest.mark.parametrize("pm_changes, duplicate_role, contact_known", [
    pytest.param({}, None, True, id="stale"),
    pytest.param({"last_seen_at": None}, None, False, id="missing"),
    pytest.param({"last_seen_at": {"detail": "private timestamp detail"}}, None, False, id="malformed"),
    pytest.param({"pm_harness_sessions_required": False}, None, False, id="legacy-actor-contact"),
    pytest.param({"actor_id": 19}, None, False, id="other-pm"),
    pytest.param({}, "pm", False, id="duplicate-pm"),
    pytest.param({}, "worker", False, id="actor-id-conflict"),
])
async def test_pm_access_denial_uses_only_unambiguous_team_contact(status, pm_changes, duplicate_role, contact_known):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    members = views["/agent/team-setup/status"]["members"]
    pm = members[0]
    stale_contact = "2024-01-02T03:04:05+00:00"
    pm["last_seen_at"] = stale_contact
    pm.update(pm_changes)
    members.append(dict(pm, actor_id=18, last_seen_at="2025-01-02T03:04:05+00:00"))
    if duplicate_role:
        members.append(dict(pm, role=duplicate_role, last_seen_at="2026-01-02T03:04:05+00:00"))
    task, = views[f"/iterations/{scope.iteration}/tasks"]
    calls = []

    def trace(request):
        calls.append((request.method, request.url.path))
        if request.url.path == "/api/agent/actors":
            return httpx.Response(status, json={"detail": "private service access detail"})
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match="^check_access$") as denied:
            await tick(writer)
    assert (denied.value.owner, denied.value.task, denied.value.contact) == (
        "pm", task["id"], stale_contact if contact_known else None,
    )
    assert calls[-2:] == [("GET", "/api/agent/team-setup/status"), ("GET", "/api/agent/actors")]
    assert not dispatched


@pytest.mark.parametrize("feature, recovered_topology", [
    pytest.param("reviewer-feasibility-v1", False, id="reviewer-feasibility"),
    pytest.param("model-aware-routing-v1", False, id="model-aware-routing"),
    pytest.param("model-aware-routing-v1", True, id="recovered-topology"),
])
async def test_missing_routing_capability_holds_cold_and_repeated_polls(
    feature, recovered_topology, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    writer_path = "/agent/me/pm-harnesses"
    caps_path = "/agent/capabilities"
    team_path = "/agent/team-setup/status"
    installations = views[writer_path]["installations"]
    installation, = installations
    pm = views[team_path]["members"][0]
    seen = datetime.fromisoformat(pm["last_seen_at"])
    older = (seen - timedelta(seconds=2)).isoformat()
    writer_contact = (seen - timedelta(seconds=1)).isoformat()
    unverified = (seen + timedelta(seconds=1)).isoformat()
    installation["last_seen_at"] = writer_contact
    installations.append(dict(installation, id="2" * 32, last_seen_at=unverified))
    expected_contact = pm["last_seen_at"] if recovered_topology else writer_contact
    caps = views[caps_path]
    caps["features"].remove(feature)
    private = "private routing contract detail"
    caps.update(detail=private, corrective_action=private, last_contact=unverified)
    caps["actor"]["last_seen_at"] = unverified
    routing = caps["model_aware_routing"]
    routing["blocker_codes"].append(private)
    if recovered_topology:
        routing["effective_mode"] = "off"
        routing["blocker_codes"].append("model_aware_routing_topology_not_ready")
    credential = INSTALLATION_PREFIX + "c" * 64
    calls = []
    second_poll = None

    def trace(request):
        calls.append((request.method, request.url.path.removeprefix("/api")))
        return respond(request)

    async def next_poll(_):
        nonlocal second_poll
        assert second_poll is None
        second_poll = len(calls)
        installation["last_seen_at"] = older
        pm["last_seen_at"] = older
        args.once = True

    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))
    monkeypatch.setattr(asyncio, "sleep", next_poll)

    assert await host(args) == 2
    output = capsys.readouterr()
    first, repeated = map(json.loads, output.out.splitlines())
    for hold in (first, repeated):
        assert (hold["action"], hold["reason"], hold["owner"], hold["task"]) == (
            "hold", "check_routing_contract", "operator", None,
        )
        assert (hold["last_contact"], hold["blocker_codes"]) == (expected_contact, [])
        assert f"restore the server's {feature} capability" in hold["corrective_action"]
        assert "role_details" not in hold
    hidden = (private, credential, SESSION_PREFIX, unverified, older, "model_aware_routing_topology_not_ready")
    assert all(value not in output.out + output.err for value in hidden)
    reads = [("GET", writer_path), ("GET", caps_path)]
    if recovered_topology:
        reads.append(("GET", team_path))
    assert second_poll is not None
    assert calls[:second_poll] == [
        ("GET", caps_path), ("GET", f"/iterations/{scope.iteration}"), ("GET", writer_path),
        ("POST", f"{writer_path}/{scope.installation}/activate"), *reads,
    ]
    assert calls[second_poll:] == reads
    assert not dispatched


@pytest.mark.parametrize("feature", ["reviewer-feasibility-v1", "model-aware-routing-v1"])
@pytest.mark.parametrize("actor_changes", [
    pytest.param({"id": 18}, id="other-pm"),
    pytest.param({"role": "worker"}, id="wrong-role"),
    pytest.param({"enabled": False}, id="disabled-pm"),
    pytest.param({"id": 15.0}, id="non-integer-identity"),
])
async def test_select_does_not_attribute_missing_capability_to_incompatible_pm(feature, actor_changes):
    from app.cli.iteration_coordinator import _PollEvidence, select as select_candidate
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    installation, = views["/agent/me/pm-harnesses"]["installations"]
    contact = installation["last_seen_at"] = "2024-01-02T03:04:05+00:00"
    caps = views["/agent/capabilities"]
    evidence = _PollEvidence()
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        caps["actor"].update(actor_changes)
        caps["features"].remove(feature)
        with pytest.raises(Pause, match="^check_routing_contract$") as denied:
            await select_candidate(writer, lambda: datetime.now(timezone.utc), evidence)
    assert evidence.pm_contact == contact
    assert (denied.value.owner, denied.value.contact, denied.value.role_details) == ("operator", None, {})
    assert not dispatched


@pytest.mark.parametrize("duplicate_pm", [False, True])
async def test_select_captures_pm_contact_from_team_when_routing_is_unready(duplicate_pm):
    from app.cli.iteration_coordinator import _PollEvidence, select as select_candidate
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    views["/agent/capabilities"]["model_aware_routing"].update(
        effective_mode="off", blocker_codes=["model_aware_routing_topology_not_ready"],
    )
    members = views["/agent/team-setup/status"]["members"]
    pm = members[0]
    if duplicate_pm:
        members.append(dict(pm))
    expected_contact = None if duplicate_pm else pm["last_seen_at"]
    evidence = _PollEvidence()
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match="^check_routing_contract$") as denied:
            await select_candidate(writer, lambda: datetime.now(timezone.utc), evidence)
    assert denied.value.contact == evidence.pm_contact == expected_contact
    assert "restore effective shadow mode" in denied.value.corrective_action
    assert evidence.task is None
    assert not dispatched


@pytest.mark.parametrize("source, role, reason, code, rollout, additional_codes", [
    (source, role, reason, code, "shadow", [])
    for source, role, reason in (
        ("execution", "worker", "check_capacity_availability"),
        ("verification", "verifier", "check_capacity_availability"),
        ("feasibility", "pm", "check_pair_capacity"),
    )
    for code in ("capacity_unavailable", "quota_unavailable")
] + [
    (source, role, "check_capacity_ownership", code, "shadow", [])
    for source, role in (("execution", "worker"), ("verification", "verifier"))
    for code in ("capacity_owner_missing", "capacity_owner_profile_missing")
] + [
    ("execution", "worker", "check_capacity_ownership", "actor_capacity_profile_mismatch", "shadow", []),
    ("feasibility", "pm", "check_pair_capacity", "capacity_owner_missing", "shadow", []),
    ("feasibility", "worker", "check_capacity_ownership", "capacity_owner_profile_missing", "shadow", []),
    ("feasibility", "worker", "check_capacity_ownership", "actor_capacity_profile_mismatch", "shadow", []),
    ("feasibility", "pm", "check_pair_capacity", "quota_unavailable", "off",
     ["model_aware_routing_topology_not_ready"]),
    ("feasibility", "pm", "check_pair_capacity", "quota_unavailable", "shadow",
     ["actor_topology_incompatible", "model_binding_missing"]),
    ("feasibility", "pm", "check_pair_capacity", "quota_unavailable", "shadow", ["planned_model_changed"]),
    ("feasibility", "pm", "check_pair_capacity", "quota_unavailable", "shadow",
     ["required_skill_missing", "executor_required_skill_missing"]),
    ("feasibility", "worker", "check_capacity_ownership", "capacity_owner_profile_missing", "shadow",
     ["required_skill_missing"]),
    ("feasibility", "pm", "check_pair_capacity", "quota_unavailable", "off",
     ["model_aware_routing_disabled"]),
    ("feasibility", "pm", "check_pair_capacity", "quota_unavailable", "enforced", []),
])
async def test_routing_capacity_denial_holds_poll(
    source, role, reason, code, rollout, additional_codes, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    task = add_earlier_leaf(views, 30)
    _, worker_actor, verifier_actor = views["/agent/actors"]
    _, worker, verifier = views["/agent/team-setup/status"]["members"]
    verifier["last_seen_at"] = (datetime.fromisoformat(worker["last_seen_at"]) - timedelta(seconds=30)).isoformat()
    private = "private service detail"
    if source == "feasibility":
        reply = views["/agent/tasks/30/reviewer-feasibility"]
        reply.update(status="blocked", blocker_codes=[*additional_codes, code, private],
                     responsible_role="verifier", next_step=private)
        reply["revisions"]["rollout"] = rollout
    else:
        review = source == "verification"
        if review:
            task["status"] = "resolved"
        preview = views["/agent/tasks/30/routing-preview"]
        preview["purpose"] = source
        exclude_routing_candidate(preview, verifier_actor if review else worker_actor, code, private)["rationale"] = private
    contact = {"worker": worker["last_seen_at"], "verifier": verifier["last_seen_at"], "pm": None}[role]

    task_reads, writes = [], []

    def trace(request):
        if request.url.path in {"/api/tasks/30", "/api/tasks/31"}:
            task_reads.append(request.url.path)
        if request.method != "GET" and not request.url.path.endswith("/routing-preview"):
            writes.append(request.url.path)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    assert (hold["action"], hold["task"], hold["owner"], hold["reason"]) == ("hold", 30, role, reason)
    assert (hold["last_contact"], hold["blocker_codes"]) == (contact, [code])
    action = "capacity row" if reason == "check_capacity_ownership" else "supplier quota"
    assert action in hold["corrective_action"]
    expected_details = {}
    if "planned_model_changed" in additional_codes:
        expected_details["worker"] = (worker, "planned_model_changed", "planned execution actor")
    if "executor_required_skill_missing" in additional_codes:
        expected_details["worker"] = (worker, "executor_required_skill_missing", "select a worker")
    if "required_skill_missing" in additional_codes:
        expected_details["verifier"] = (verifier, "required_skill_missing", "proposed reviewer's required skills")
        if role == "worker":
            expected_details["worker"] = (worker, code, "capacity row")
    details = hold.get("role_details", {})
    assert details.keys() == expected_details.keys()
    for affected, (member, role_code, guidance) in expected_details.items():
        detail = details[affected]
        assert (detail["last_contact"], detail["blocker_codes"]) == (member["last_seen_at"], [role_code])
        assert guidance in detail["corrective_action"]
    emitted_codes = {role_code for _, role_code, _ in expected_details.values()}
    hidden = [private, credential, SESSION_PREFIX, *(set(additional_codes) - emitted_codes)]
    hidden.extend(row["last_seen_at"] for row in (worker, verifier)
                  if row["last_seen_at"] != contact and row["role"] not in expected_details)
    assert all(value not in output.out + output.err for value in hidden)
    assert task_reads == ["/api/tasks/30"]
    assert writes == [f"/api/agent/me/pm-harnesses/{scope.installation}/activate"]
    assert not dispatched


@pytest.mark.parametrize("code, evidence, owner, expected_details", [
    ("supplier_quota_overcommitted", {"catalog_key": "worker", "team_member_ids": [13]}, "worker", {}),
    ("supplier_quota_unknown", {"profile_id": 27, "catalog_key": "verifier"}, "verifier", {}),
    ("supplier_quota_unknown", {"catalog_key": "worker", "team_member_ids": [13, 14]}, "pm", {}),
    ("supplier_quota_unknown", {"catalog_key": "worker", "team_member_ids": [14]}, "pm", {}),
    ("supplier_quota_unknown", {"profile_id": 27, "catalog_key": "worker", "team_member_ids": [13]}, "pm", {}),
    ("supplier_quota_unknown", {"profile_id": 26, "catalog_key": "worker", "account_id": 4}, "pm", {}),
    ("supplier_quota_shared_overcommit", {}, "pm", {}),
    ("supplier_quota_drift", {"tasks_at_risk": [{"task_id": 30, "catalog_key": "worker"},
                                              {"task_id": 31, "catalog_key": "verifier"}]}, "pm", {}),
    ("supplier_quota_unknown", [{"profile_id": 27, "catalog_key": "verifier"},
                                {"profile_id": 26, "catalog_key": "worker"}], "pm",
     {"worker": ["supplier_quota_unknown"], "verifier": ["supplier_quota_unknown"]}),
    pytest.param("supplier_quota_unknown", [
        {"profile_id": 27, "catalog_key": "verifier"},
        {"profile_id": 26, "catalog_key": "worker", "code": "supplier_quota_overcommitted"},
        {"code": "supplier_quota_shared_overcommit"},
    ], "pm", {"worker": ["supplier_quota_overcommitted"], "verifier": ["supplier_quota_unknown"]},
        id="both-roles-and-account-wide"),
    pytest.param("supplier_quota_unknown", [
        {"profile_id": 27, "catalog_key": "verifier"},
        {"profile_id": 26, "catalog_key": "worker", "account_id": 4, "code": "supplier_quota_overcommitted"},
        {"profile_id": 26, "catalog_key": "worker", "team_member_ids": [14], "code": "supplier_quota_overcommitted"},
        {"profile_id": 27, "catalog_key": "worker", "team_member_ids": [13], "code": "supplier_quota_overcommitted"},
        {"profile_id": 26, "catalog_key": "worker", "code": "actor_disabled"},
    ], "pm", {"verifier": ["supplier_quota_unknown"]}, id="verified-role-and-conflicting-evidence"),
    ("actor_disabled", {"profile_id": 27, "catalog_key": "verifier"}, "pm", {}),
    ("supplier_quota_future_finding", {"profile_id": 27, "catalog_key": "verifier"}, "pm", {}),
    (None, {}, "pm", {}),
])
async def test_planning_quota_hold_uses_only_unambiguous_role_evidence(
    code, evidence, owner, expected_details, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    add_earlier_leaf(views, 30)
    pm, worker, verifier = views["/agent/team-setup/status"]["members"]
    for seconds, row in enumerate((worker, verifier), start=1):
        row["last_seen_at"] = (datetime.fromisoformat(pm["last_seen_at"]) - timedelta(seconds=seconds)).isoformat()
    private = "private service detail"
    quota_fields = dict(account_id=3, account_key=private, account_name=private, quota_unit="percent",
                        message_key=code, message=private, params={"detail": private}, last_contact=private,
                        responsible_role="verifier", profile_id=None, catalog_key=None, team_member_ids=[])
    details = evidence if isinstance(evidence, list) else [evidence]
    issues = [{**quota_fields, "code": code, **fields} for fields in details] if code else []
    views["/agent/planning/iterations/9/readiness"].update(
        checkpoints_done=5, risk_count=1, supplier_quota_issues=issues)

    candidate_reads, writes = [], []

    def trace(request):
        path = request.url.path
        if "/tasks/" in path:
            candidate_reads.append(path)
        if request.method != "GET":
            writes.append(path)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    reason = "review_plan_quota" if issues else "review_plan"
    assert (hold["action"], hold["owner"], hold["reason"]) == ("hold", owner, reason)
    contacts = {"worker": worker["last_seen_at"], "verifier": verifier["last_seen_at"]}
    contact = contacts.get(owner)
    assert hold["last_contact"] == contact
    known_codes = {"supplier_quota_overcommitted", "supplier_quota_shared_overcommit",
                   "supplier_quota_drift", "supplier_quota_unknown"}
    issue_codes = {issue["code"] for issue in issues}
    assert hold["blocker_codes"] == sorted(issue_codes & known_codes)
    if issues:
        assert hold["task"] == 30
        assert "supplier quota on the iteration plan" in hold["corrective_action"]
    else:
        assert "corrective_action" not in hold
    if expected_details:
        assert hold["role_details"].keys() == expected_details.keys()
        for role, codes in expected_details.items():
            detail = hold["role_details"][role]
            assert (detail["last_contact"], detail["blocker_codes"]) == (contacts[role], codes)
            assert "supplier quota measurements and active limits for this role" in detail["corrective_action"]
    else:
        assert "role_details" not in hold
    hidden = [private, credential, SESSION_PREFIX, pm["last_seen_at"], *(issue_codes - known_codes)]
    hidden.extend(seen for role, seen in contacts.items() if role not in expected_details and seen != contact)
    assert all(value not in output.out + output.err for value in hidden)
    assert candidate_reads == ["/api/tasks/30"]
    assert writes == [f"/api/agent/me/pm-harnesses/{scope.installation}/activate"]
    assert not dispatched


@pytest.mark.parametrize("failure, reason, action", [
    (401, "check_access", "verify the PM session can read iteration planning readiness"),
    (403, "check_access", "verify the PM session can read iteration planning readiness"),
    (503, "reconcile_server_state", "restore the iteration planning readiness read"),
    ("confirmation_503", "reconcile_server_state", "restore the iteration planning readiness read"),
    ("timeout", "retry_read", "on a new poll"),
    ("invalid_json", "check_server_data", "valid JSON"),
    ("invalid_response", "check_plan_quota_source", "supplier quota findings"),
    ("wrong_iteration", "check_plan_quota_source", "supplier quota findings"),
    ("missing_closure_revision", "check_plan_quota_source", "supplier quota findings"),
    ("missing_quota", "check_plan_quota_source", "supplier quota findings"),
] + [
    pytest.param(issues, "check_plan_quota_source", "supplier quota findings", id=case)
    for case, issues in [
        ("null_quota", None),
        ("object_quota", {"detail": "private planning readiness detail"}),
        ("malformed_issue", ["private planning readiness detail"]),
        ("empty_issue", [{}]),
        ("missing_code", [{"account_id": 3}]),
        ("null_code", [{"account_id": 3, "code": None}]),
        ("wrong_type_code", [{"account_id": 3, "code": ["supplier_quota_unknown"]}]),
        ("empty_code", [{"account_id": 3, "code": ""}]),
        ("whitespace_code", [{"account_id": 3, "code": " \t\n"}]),
        ("missing_account_id", [{"code": "supplier_quota_unknown"}]),
        ("null_account_id", [{"code": "supplier_quota_unknown", "account_id": None}]),
        ("string_account_id", [{"code": "supplier_quota_unknown", "account_id": "3"}]),
        ("boolean_account_id", [{"code": "supplier_quota_unknown", "account_id": True}]),
        ("zero_account_id", [{"code": "supplier_quota_unknown", "account_id": 0}]),
        ("negative_account_id", [{"code": "supplier_quota_unknown", "account_id": -3}]),
        ("malformed_after_valid_issue", [
            {"code": "supplier_quota_unknown", "account_id": 3, "profile_id": 26, "catalog_key": "worker"},
            {"code": " ", "account_id": 3},
        ]),
    ]
])
async def test_planning_quota_read_failure_holds_poll(failure, reason, action, tmp_path, monkeypatch, capsys):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 29)
    earlier["brief"]["routing"]["first_rung"] = None
    earlier["routing_check"]["issues"] = [dict(code="first_rung_missing", field="first_rung", severity="warning")]
    add_earlier_leaf(views, 30)
    pm, worker, verifier = views["/agent/team-setup/status"]["members"]
    now = datetime.fromisoformat(pm["last_seen_at"])
    for seconds, row in enumerate((worker, verifier), start=1):
        row["last_seen_at"] = (now - timedelta(seconds=seconds)).isoformat()
    pm_contact = pm["last_seen_at"]
    confirmation = failure == "confirmation_503"
    if confirmation:
        views["/tasks/30/approvals"]["waiting_on"] = [12]
    readiness_path = f"/agent/planning/iterations/{scope.iteration}/readiness"
    detail = "private planning readiness detail"
    task_reads, readiness_reads, write_paths = [], [], []

    def trace(request):
        path = request.url.path
        if path in {"/api/tasks/29", "/api/tasks/30", "/api/tasks/31"}:
            task_reads.append(path)
        if request.method != "GET" and not path.endswith("/routing-preview"):
            write_paths.append(path)
        if path != f"/api{readiness_path}":
            return respond(request)
        readiness_reads.append(task_reads[-1])
        if task_reads[-1] != "/api/tasks/30":
            return respond(request)
        if confirmation:
            if readiness_reads.count("/api/tasks/30") == 1:
                return respond(request)
            return httpx.Response(503, json={"detail": detail})
        if failure == "timeout":
            raise httpx.ReadTimeout(detail, request=request)
        if failure == "invalid_json":
            return httpx.Response(200, text=detail)
        if isinstance(failure, int):
            return httpx.Response(failure, json={"detail": detail})
        if failure == "invalid_response":
            return httpx.Response(200, json=[detail])

        plan = dict(deepcopy(views[readiness_path]), detail=detail)
        if failure == "wrong_iteration":
            plan["iteration_id"] += 1
        elif failure == "missing_closure_revision":
            del plan["closure"]["revision"]
        elif failure == "missing_quota":
            del plan["supplier_quota_issues"]
        else:
            plan["supplier_quota_issues"] = failure
        return httpx.Response(200, json=plan)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    assert (hold["action"], hold["task"], hold["owner"], hold["reason"]) == ("hold", 30, "pm", reason)
    assert (hold["last_contact"], hold["blocker_codes"]) == (pm_contact, [])
    assert "role_details" not in hold
    assert action in hold["corrective_action"]
    hidden = [detail, credential, SESSION_PREFIX]
    hidden.extend(row["last_seen_at"] for row in (pm, worker, verifier) if row["last_seen_at"] != pm_contact)
    assert all(value not in output.out + output.err for value in hidden)
    assert task_reads == (["/api/tasks/29", "/api/tasks/30", "/api/tasks/31", "/api/tasks/29", "/api/tasks/30"]
                          if confirmation else ["/api/tasks/29", "/api/tasks/30"])
    assert readiness_reads == (["/api/tasks/30", "/api/tasks/31", "/api/tasks/30"] if confirmation else ["/api/tasks/30"])
    assert write_paths == [f"/api/agent/me/pm-harnesses/{scope.installation}/activate"]
    assert not dispatched


@pytest.mark.parametrize("role", ["pm", "worker", "verifier"])
@pytest.mark.parametrize("failure, reason", [
    (401, "check_access"),
    (403, "check_access"),
    (404, "reconcile_server_state"),
    (429, "reconcile_server_state"),
    (503, "reconcile_server_state"),
    ("timeout", "retry_read"),
    ("invalid_json", "check_server_data"),
    ("missing_agents", "check_capacity_source"),
    ("invalid_agents", "check_capacity_source"),
    ("empty_agents", "check_capacity_source"),
    ("duplicate_agents", "check_capacity_source"),
    ("invalid_row", "check_capacity_source"),
    ("wrong_actor", "check_capacity_source"),
    ("wrong_catalog_id", "check_capacity_source"),
    ("wrong_catalog_key", "check_capacity_source"),
    ("missing_account", "check_capacity_account"),
    ("boolean_account", "check_capacity_account"),
    ("invalid_account_kind", "check_capacity_account"),
    ("unavailable_status", "check_capacity_availability"),
    ("missing_status", "check_capacity_source"),
    ("missing_units", "check_capacity_source"),
    ("zero_units", "check_capacity_units"),
    ("negative_units", "check_capacity_units"),
    ("invalid_units", "check_capacity_source"),
    ("boolean_units", "check_capacity_source"),
    ("nonfinite_units", "check_capacity_source"),
    ("invalid_windows", "check_capacity_source"),
    ("empty_subscription_windows", "refresh_capacity"),
    ("missing_subscription_windows", "refresh_capacity"),
    ("invalid_window", "check_capacity_source"),
    ("invalid_window_timestamp", "check_capacity_source"),
    ("invalid_window_flag", "check_capacity_source"),
    ("stale_window", "refresh_capacity"),
    ("reset_pending", "refresh_capacity"),
    ("expired_window", "refresh_capacity"),
    ("missing_observation", "refresh_capacity"),
    ("future_observation", "refresh_capacity"),
    ("zero_window_remaining", "refresh_capacity"),
    ("boolean_window_remaining", "check_capacity_source"),
    ("infinite_window_remaining", "check_capacity_source"),
    ("nan_window_remaining", "check_capacity_source"),
])
async def test_capacity_read_failure_holds_poll(role, failure, reason, tmp_path, monkeypatch, capsys):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, capacity_rows, dispatched, respond = workspace()
    members = views["/agent/team-setup/status"]["members"]
    pm = members[0]
    member = next(row for row in members if row["role"] == role)
    now = datetime.fromisoformat(pm["last_seen_at"])
    member["last_seen_at"] = (now - timedelta(seconds=30)).isoformat()
    team_pm_seen = now - timedelta(seconds=60)
    pm["last_seen_at"] = team_pm_seen.isoformat()
    writer_contact = (team_pm_seen + timedelta(seconds=1)).isoformat()
    writer_path = "/agent/me/pm-harnesses"
    installation, = views[writer_path]["installations"]
    affected_actor = member["actor_id"]

    # A task-specific hold precedes the failed capacity read, and a dispatchable task follows it.
    candidate = dict(views["/tasks/31"], id=30)
    earlier = dict(candidate, id=29, brief=None)
    views.update({"/tasks/29": earlier, "/tasks/30": candidate})
    views["/tasks/30/approvals"] = dict(task_id=30, waiting_on=[12])
    views["/iterations/9/tasks"][:0] = [earlier, candidate]

    detail = "private service detail"
    request_paths = []
    task_reads = []
    capacity_reads = []
    write_paths = []

    def fail_first_capacity_read(request):
        path = request.url.path
        request_paths.append(path)
        if request.method != "GET":
            write_paths.append(path)
        if path in {"/api/tasks/29", "/api/tasks/30", "/api/tasks/31"}:
            task_reads.append(path)
        if path == f"/api{writer_path}" and task_reads[-1:] == ["/api/tasks/30"]:
            installation["last_seen_at"] = writer_contact
        if path != "/api/supplier-capacity":
            return respond(request)
        actor_id = int(request.url.params["actor_id"])
        capacity_reads.append(actor_id)
        if actor_id != affected_actor or capacity_reads.count(actor_id) > 1:
            return respond(request)
        if failure == "timeout":
            raise httpx.ReadTimeout(detail, request=request)
        if failure == "invalid_json":
            return httpx.Response(200, text=detail)
        if isinstance(failure, int):
            return httpx.Response(failure, json={"detail": detail})

        row = deepcopy(capacity_rows[actor_id])
        agent_lists = {
            "invalid_agents": {"detail": detail},
            "empty_agents": [],
            "duplicate_agents": [row, row],
            "invalid_row": [detail],
        }
        if failure == "missing_agents":
            return httpx.Response(200, json={"detail": detail})
        if failure in agent_lists:
            return httpx.Response(200, json={"agents": agent_lists[failure], "detail": detail})

        row_changes = {
            "wrong_actor": dict(actor_id=actor_id + 1),
            "wrong_catalog_id": dict(catalog_entry_id=row["catalog_entry_id"] + 1),
            "wrong_catalog_key": dict(catalog_key=detail),
            "boolean_account": dict(account_id=True),
            "invalid_account_kind": dict(account_kind=detail),
            "unavailable_status": dict(status="unknown", reason=detail),
            "zero_units": dict(available_units="0"),
            "negative_units": dict(available_units=-1),
            "invalid_units": dict(available_units=detail),
            "boolean_units": dict(available_units=True),
            "nonfinite_units": dict(available_units="NaN"),
            "invalid_windows": dict(windows=None),
            "empty_subscription_windows": dict(windows=[]),
            "invalid_window": dict(windows=[detail]),
        }
        missing_fields = {"missing_account": "account_id", "missing_status": "status",
                          "missing_units": "available_units", "missing_subscription_windows": "windows"}
        window_changes = {
            "invalid_window_timestamp": dict(observed_at="2024-01-02T03:04:05"),
            "invalid_window_flag": dict(stale=0),
            "stale_window": dict(stale=True),
            "reset_pending": dict(reset_pending=True),
            "expired_window": dict(resets_at="2020-01-01T00:00:00Z"),
            "missing_observation": dict(observed_at=None),
            "future_observation": dict(observed_at="2099-01-01T00:00:00Z"),
            "zero_window_remaining": dict(remaining="0"),
            "boolean_window_remaining": dict(remaining=True),
            "infinite_window_remaining": dict(remaining="Infinity"),
            "nan_window_remaining": dict(remaining="NaN"),
        }
        if failure in missing_fields:
            row.pop(missing_fields[failure])
        elif failure in row_changes:
            row.update(row_changes[failure])
        else:
            row["windows"][0].update(window_changes[failure])
        return httpx.Response(200, json={"agents": [row], "detail": detail})

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    transport = httpx.MockTransport(fail_first_capacity_read)
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=transport, **kw))

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    assert hold["action"] == "hold" and hold["reason"] == reason
    assert hold["task"] == candidate["id"] and hold["owner"] == role
    assert hold["last_contact"] == (writer_contact if role == "pm" else member["last_seen_at"])
    assert hold["blocker_codes"] == []
    hidden = (detail, credential, SESSION_PREFIX, pm["last_seen_at"])
    if role != "pm":
        hidden += (writer_contact,)
    assert all(value not in output.out + output.err for value in hidden)
    expected_action = {
        "check_access": "PM session",
        "retry_read": "connectivity",
        "reconcile_server_state": "capacity endpoint",
        "check_server_data": "valid JSON",
        "check_capacity_source": "valid record",
        "check_capacity_account": "supplier account",
        "check_capacity_availability": "quota measurements",
        "check_capacity_units": "remaining quota",
        "refresh_capacity": "Refresh the role's quota observations",
    }
    assert expected_action[reason] in hold["corrective_action"]
    assert task_reads == ["/api/tasks/29", "/api/tasks/30"]
    assert capacity_reads == [row["actor_id"] for row in members[:members.index(member) + 1]]
    assert request_paths[-1] == "/api/supplier-capacity"
    assert write_paths == [f"/api/agent/me/pm-harnesses/{scope.installation}/activate"]
    assert not dispatched


async def test_capacity_accepts_contract_quantities_and_optional_reset():
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, _, rows, dispatched, respond = workspace()
    rows[15].update(available_units=14, account_kind="api", windows=[])
    rows[16].update(available_units=1.5)
    rows[16]["windows"][0].update(remaining=1, resets_at=None)
    rows[17].update(available_units="1.25")
    rows[17]["windows"][0].update(remaining=1.25, resets_at="2099-01-01T01:00:00+01:00")
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        assert (await tick(writer))["action"] == "assigned"
    assert len(dispatched) == 1


@pytest.mark.parametrize("issue", [
    None, "ambiguous_status", "wrong_key_for_role", "wrong_profile_id", "conflicting_actor", "denied", "not_found",
])
@pytest.mark.parametrize("routing_warning", [False, True])
async def test_missing_verifier_uses_only_unambiguous_profile_contact(issue, routing_warning):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    code = "reviewer_profile_lacks_model"
    if routing_warning:
        task, = views[f"/iterations/{scope.iteration}/tasks"]
        task["routing_check"]["issues"] = [dict(code=code, field="reviewer", severity="warning")]
    actors = views["/agent/actors"]
    verifier = actors.pop()
    members = views["/agent/team-setup/status"]["members"]
    reviewer = members[-1]
    reviewer["last_seen_at"] = "2024-01-02T03:04:05+00:00"
    other = dict(reviewer, actor_id=18, profile_key="other-profile", last_seen_at="2024-01-02T06:07:08+00:00")
    members.append(other)
    profile = dict(id=verifier["profile_id"], seed_key=reviewer["profile_key"])
    status = 200
    if issue == "ambiguous_status":
        other["profile_key"] = reviewer["profile_key"]
    elif issue == "wrong_key_for_role":
        profile["seed_key"] = members[1]["profile_key"]
    elif issue == "wrong_profile_id":
        profile["id"] = actors[1]["profile_id"]
    elif issue == "conflicting_actor":
        reviewer["actor_id"] = actors[1]["id"]
    elif issue in {"denied", "not_found"}:
        status = 403 if issue == "denied" else 404
        profile = {"detail": "sensitive service detail"}

    profile_reads = []

    def read_profile(request):
        if request.url.path.startswith("/api/team-member-profiles/"):
            profile_reads.append((request.method, request.url.path))
            return httpx.Response(status, json=profile)
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(read_profile)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        reason = "check_routing_eligibility" if routing_warning else "check_registered_actor"
        if issue == "denied":
            reason = "check_access"
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await tick(writer)
    assert profile_reads == [("GET", f"/api/team-member-profiles/{verifier['profile_id']}")]
    assert denied.value.owner == "verifier"
    assert denied.value.contact == (reviewer["last_seen_at"] if issue is None else None)
    assert denied.value.codes == ([code] if routing_warning and issue != "denied" else [])
    assert not dispatched


@pytest.mark.parametrize("failure, reason, action", [
    (401, "check_access", "verify the PM session can read the planned profile"),
    (403, "check_access", "verify the PM session can read the planned profile"),
    ("timeout", "retry_read", "retry the planned profile read on a new poll"),
    (404, None, None),
])
@pytest.mark.parametrize("routing_warning", [False, True])
async def test_missing_verifier_profile_read_preserves_global_stops(
    failure, reason, action, routing_warning, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 29)
    earlier["brief"] = None
    candidate = add_earlier_leaf(views, 30)
    later = views["/tasks/31"]
    missing_profile = 28
    candidate["brief"]["routing"]["reviewer"]["profile_id"] = missing_profile
    if routing_warning:
        candidate["routing_check"]["issues"] = [
            dict(code="reviewer_profile_lacks_model", field="reviewer", severity="warning"),
        ]
    members = views["/agent/team-setup/status"]["members"]
    missing = dict(members[-1], actor_id=18, profile_key="missing-verifier-profile",
                   last_seen_at="2024-01-02T03:04:05+00:00")
    members.append(missing)

    task_paths = [f"/api/tasks/{task['id']}" for task in (earlier, candidate, later)]
    profile_path = f"/api/team-member-profiles/{missing_profile}"
    private_detail = "sensitive profile response detail"
    task_reads = []
    profile_reads = []
    write_paths = []
    session_keys = []

    def trace(request):
        path = request.url.path
        if request.method != "GET":
            write_paths.append(path)
        if path in task_paths:
            task_reads.append(path)
        if path != profile_path:
            return respond(request)
        profile_reads.append((request.method, path))
        session_key = request.headers["X-Agent-API-Key"]
        session_keys.append(session_key)
        if failure == "timeout":
            raise httpx.ReadTimeout(private_detail, request=request)
        return httpx.Response(failure, json={"detail": private_detail, "session": session_key,
                                             "id": missing_profile, "seed_key": missing["profile_key"]})

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    transport = httpx.MockTransport(trace)
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=transport, **kw))

    assert await host(args) == (2 if reason else 0)
    output = capsys.readouterr()
    receipt = json.loads(output.out)
    expected_profile_reads = [("GET", profile_path)]
    if reason:
        assert (receipt["action"], receipt["task"], receipt["owner"], receipt["reason"]) == (
            "hold", candidate["id"], "verifier", reason,
        )
        assert receipt["last_contact"] is None and receipt["blocker_codes"] == []
        assert action in receipt["corrective_action"]
        assert task_reads == task_paths[:2]
        assert write_paths == [f"/api/agent/me/pm-harnesses/{scope.installation}/activate"]
        assert not dispatched
    else:
        assert (receipt["action"], receipt["task"]) == ("assigned", later["id"])
        assert task_reads == task_paths * 2
        assert [command["reviewer_profile_id"] for command in dispatched] == [
            later["brief"]["routing"]["reviewer"]["profile_id"],
        ]
        expected_profile_reads *= 2
    assert profile_reads == expected_profile_reads
    assert all(key.startswith(SESSION_PREFIX) for key in session_keys)
    assert all(value not in output.out + output.err for value in (
        private_detail, missing["profile_key"], credential, SESSION_PREFIX, *session_keys,
    ))


@pytest.mark.parametrize("seen, expected_contact", [
    ("2024-01-02T03:04:05Z", "2024-01-02T03:04:05+00:00"), ("2024-01-02T03:04:05", None),
])
async def test_missing_team_status_uses_matching_roster_contact(seen, expected_contact):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    views["/agent/team-setup/status"]["members"].pop()
    views["/agent/actors"][-1]["last_seen_at"] = seen

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match="^check_team_membership$") as denied:
            await tick(writer)
    assert denied.value.owner == "verifier"
    assert denied.value.contact == expected_contact
    assert not dispatched


async def test_busy_or_unapproved_first_task_and_late_receipt():
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    current = views["/tasks/31"]
    blocked = deepcopy(current)
    blocked.update(id=30)
    views["/tasks/30"] = blocked
    views["/tasks/30/approvals"] = dict(task_id=30, waiting_on=[12])
    views["/iterations/9/tasks"].insert(0, blocked)

    def transfer_during_reply(request):
        result = respond(request)
        if request.url.path == "/api/agent/assignments":
            views["/agent/me/pm-harnesses"]["generation"] += 1
        return result

    transport = httpx.MockTransport(transfer_during_reply)
    async with httpx.AsyncClient(base_url="http://localhost", transport=transport) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "e" * 64), 0)
        for _ in range(2):
            with pytest.raises(Pause, match="writer_changed"):
                await tick(writer)
    assert [item["task_id"] for item in dispatched] == [31]


async def test_ambiguous_write_stops_with_no_credential_or_body():
    def lose(request):
        raise httpx.ReadTimeout("sensitive provider message", request=request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(lose)) as http:
        with pytest.raises(Pause) as result:
            await Connection(http, "sensitive").call("/agent/assignments", {})
        assert str(result.value) == "reconcile_write"


@pytest.mark.parametrize("purpose,role", [("execution", "worker"), ("verification", "verifier")])
def test_role_queue_reports_only_known_blockers(purpose, role):
    runtime = Runtime(Connection(None, ""), 5, 1, 2, "model", "listener")
    item = dict(assignment=dict(actor_id=5, purpose=purpose, task_id=4),
                task=dict(id=4, project_id=1, iteration_id=2),
                blocker_codes=["assignment_task_version_stale", "sensitive"])
    with pytest.raises(Pause) as denied:
        runtime.check(item, purpose)
    assert denied.value.owner == role
    assert denied.value.codes == ["assignment_task_version_stale"]
