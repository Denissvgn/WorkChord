"""Exercise the PM generation fence and independent role clients against disposable queues."""

import asyncio
from contextlib import AsyncExitStack
from copy import deepcopy
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
import json

import httpx
import pytest

from app.cli.iteration_coordinator import Connection, Pause, Scope, activate, host, tick
from app.cli.iteration_publish import build_parser
from app.cli.iteration_queue import Runtime
from app.main import app
from app.models.calendar import Calendar
from app.models.iteration import Iteration
from app.schemas.agent_team_setup import AgentTeamRuntimeAcknowledgement
from app.schemas.task_brief import BriefCriterion, TaskBrief
from app.schemas.task_routing import RoutingReviewer, RoutingRung, TaskRouting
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
            opts.update(task_id=task.id, current_task_version=version, purpose="verification" if review else "execution")
            opts["eligible_candidates"][0].update(actor_id=qa.id if review else owner.id,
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


@pytest.mark.sqlite
async def test_handoff_dispatch_with_real_readiness_and_revoked_grant(
    db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, capsys,
):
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

    origin = "http://localhost:8001"
    client_class = httpx.AsyncClient

    def api_client():
        return client_class(base_url=origin, transport=httpx.ASGITransport(app=app))

    pm_key = team.sink.keys[controller.actor_key]
    async with api_client() as initiator:
        for spec in (worker, verifier):
            status = await Connection(initiator, pm_key).call("/agent/team-setup/status")
            handoff = next(row["handoff"] for row in status["members"] if row["actor_key"] == spec.actor_key)
            ack = AgentTeamRuntimeAcknowledgement(
                topology_key=handoff["topology_key"], topology_revision=handoff["topology_revision"],
                actor_key=spec.actor_key, role=spec.role, skill_package=handoff["skill_package"],
                profile_revision=handoff["profile_revision"], model_binding_revisions=handoff["model_binding_revisions"],
                server_features=handoff["required_server_features"], runtime_instance_id=handoff["runtime_instance_id"],
                supported_assignment_modes=handoff["supported_assignment_modes"],
                expected_previous_acknowledgement_digest=handoff["previous_acknowledgement_digest"],
            )
            await Connection(initiator, team.sink.keys[spec.actor_key]).call(
                "/agent/team-setup/onboarding/acknowledge", ack.model_dump(mode="json"))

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
    revisions.update(task="5", assessment="8", rollout="shadow")
    views = {
        "/agent/capabilities": dict(actor=actors[0], features=["reviewer-feasibility-v1", "model-aware-routing-v1"],
                                    model_aware_routing=dict(configured_mode="shadow", effective_mode="shadow",
                                                             blocker_codes=[])),
        "/iterations/9": dict(id=9, project_id=4, start_date="2024-01-01", end_date="2099-01-01", closed_on=None),
        "/projects/4": dict(id=4, status="active", timezone="UTC"),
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
            current_task_version=5, topology_key="delivery", topology_revision=2,
            hard_blocker_codes=[], eligible_candidates=[dict(actor_id=16, model_binding_id=46, eligible=True,
                                                             model_binding_revision=1, actor_queue_revision=1,
                                                             hard_blocker_codes=[])]),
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
    ("pm_stale", "reconnect_runtime", "pm"),
    ("worker_identity", "reconnect_runtime", "worker"),
    ("reviewer_identity", "reconnect_runtime", "verifier"),
    ("installation", "check_installation", "operator"),
    ("session_not_required", "writer_changed", "operator"),
    ("session_expiry", "writer_changed", "operator"),
    ("binding_blocker", "verify_binding", "worker"),
    ("recovered_topology", "check_routing_contract", "operator"),
])
async def test_dispatch_requires_current_role_and_writer_evidence(issue, reason, role):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    harnesses = views["/agent/me/pm-harnesses"]
    team = views["/agent/team-setup/status"]
    pm, worker, reviewer = team["members"]
    if issue == "pm_flag":
        pm.pop("pm_harness_sessions_required")
        pm["runtime_identity"]["state"] = "current"
    elif issue == "pm_unready":
        team["runtime_ready"] = pm["runtime_ready"] = False
    elif issue == "pm_stale":
        pm["last_seen_at"] = "2020-01-01T00:00:00Z"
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
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        if issue == "installation":
            harnesses["installations"][0]["current"] = False
        elif issue == "session_not_required":
            harnesses["sessions_required"] = False
        elif issue == "session_expiry":
            harnesses["expires_at"] = "2098-01-01T00:00:00Z"
        with pytest.raises(Pause, match=reason) as denied:
            await tick(writer)
        assert denied.value.owner == role
        if issue == "binding_blocker":
            assert denied.value.contact and denied.value.codes == ["default_model_binding_mismatch"]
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
        views["/agent/tasks/31/routing-preview"]["hard_blocker_codes"] = ["model_tool_missing", "sensitive"]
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
        if issue in {"missing_scope", "missing_status"}:
            assert denied.value.owner == "worker" and denied.value.contact
        if issue == "stale":
            assert denied.value.owner == "worker" and denied.value.contact.startswith("2020")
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
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, capacity_rows, dispatched, respond = workspace()
    members = views["/agent/team-setup/status"]["members"]
    member = next(row for row in members if row["role"] == role)
    member["last_seen_at"] = (datetime.fromisoformat(member["last_seen_at"]) - timedelta(seconds=30)).isoformat()
    affected_actor = member["actor_id"]

    # A task-specific hold precedes the failed capacity read, and a dispatchable task follows it.
    candidate = dict(views["/tasks/31"], id=30)
    earlier = dict(candidate, id=29, brief=None)
    views.update({"/tasks/29": earlier, "/tasks/30": candidate})
    views["/tasks/30/approvals"] = dict(task_id=30, waiting_on=[12])
    views["/iterations/9/tasks"][:0] = [earlier, candidate]

    detail = "private service detail"
    task_reads = []
    capacity_reads = []
    write_paths = []

    def fail_first_capacity_read(request):
        path = request.url.path
        if request.method != "GET":
            write_paths.append(path)
        if path in {"/api/tasks/29", "/api/tasks/30", "/api/tasks/31"}:
            task_reads.append(path)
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

    args = coordinator_args(tmp_path, monkeypatch, scope, INSTALLATION_PREFIX + "c" * 64)
    args.once = True
    client_class = httpx.AsyncClient
    transport = httpx.MockTransport(fail_first_capacity_read)
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=transport, **kw))

    assert await host(args) == 2
    output = capsys.readouterr().out
    hold = json.loads(output)
    assert hold["action"] == "hold" and hold["reason"] == reason
    assert hold["task"] == candidate["id"] and hold["owner"] == role
    assert hold["last_contact"] == member["last_seen_at"]
    assert hold["blocker_codes"] == [] and detail not in output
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
async def test_missing_verifier_uses_only_unambiguous_profile_contact(issue):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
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
        with pytest.raises(Pause, match="^check_registered_actor$") as denied:
            await tick(writer)
    assert profile_reads == [("GET", f"/api/team-member-profiles/{verifier['profile_id']}")]
    assert denied.value.owner == "verifier"
    assert denied.value.contact == (reviewer["last_seen_at"] if issue is None else None)
    assert denied.value.codes == []
    assert not dispatched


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
