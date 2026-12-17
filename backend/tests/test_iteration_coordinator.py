"""Exercise the PM generation fence and independent role clients against disposable queues."""

import asyncio
from contextlib import AsyncExitStack
from dataclasses import replace
from copy import deepcopy
from datetime import datetime, timezone

import httpx
import pytest

from app.cli.iteration_coordinator import Connection, Pause, Scope, activate, tick
from app.cli.iteration_queue import Runtime
from app.main import app
from app.schemas.task_brief import BriefCriterion, TaskBrief
from app.services.task_brief_service import TaskBriefService
from tests.test_pm_harnesses_and_ownership import (
    DATABASES, attach_installation, create_project, routing_base, setup,
)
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
                        result = await replacement.session.call(path, body, **options)
                        if path == "/agent/me/pm-harnesses":
                            for installation in result["installations"]:
                                installation["model_binding_key"] = "pm"
                        return result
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
        team["members"].append(dict(actor_id=actor, role=role, last_seen_at=when.isoformat(),
            runtime_ready=True, acknowledgement_state="current", runtime_identity={"state": "current"},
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
                blocked_reason=None, effective_is_deferred=False, children=[], claimed_by=None, agent_working=False,
                delivery_holds=[], accepted_awaiting_merge=False, agent_readiness=dict(start_ready=True),
                start_date="2024-01-01", assignee={"id": 13},
                brief=dict(routing=dict(first_rung=dict(catalog_key="worker"),
                                        reviewer=dict(profile_id=27, catalog_key="verifier"))),
                routing_check=dict(consistent=True, issues=[], assignee_profile_id=26))
    revisions = dict.fromkeys(REVISIONS, "current")
    revisions.update(task="5", assessment="8", rollout="shadow")
    views = {
        "/agent/capabilities": dict(actor=actors[0], features=["reviewer-feasibility-v1", "model-aware-routing-v1"],
                                    model_aware_routing=dict(effective_mode="shadow")),
        "/iterations/9": dict(id=9, project_id=4, start_date="2024-01-01", end_date="2099-01-01", closed_on=None),
        "/projects/4": dict(id=4, status="active", timezone="UTC"),
        "/iterations/9/tasks": [task], "/tasks/31": task, "/agent/team-setup/status": team,
        "/agent/actors": actors, "/tasks/31/approvals": dict(task_id=31, waiting_on=[]),
        "/agent/me/pm-harnesses": dict(active_installation_id=None, generation=0, installations=[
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
        import json
        path = request.url.path.removeprefix("/api")
        if path.endswith("/activate"):
            state = views["/agent/me/pm-harnesses"]
            state.update(active_installation_id=scope.installation, generation=1, expires_at="2099-01-01T00:00:00Z")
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
    import json
    from app.cli.iteration_coordinator import host
    from app.cli.iteration_publish import build_parser
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    for row in views["/agent/team-setup/status"]["members"]:
        row["kind"] = kind
    task = views["/iterations/9/tasks"].pop()
    async def introduce_work(_):
        views["/iterations/9/tasks"].append(task)
    profile = tmp_path / "host.toml"
    profile.write_text(f'''base_url = "https://service.test"
secret_refs = {{ writer = "PM_INSTALLATION" }}
authorized_stages = ["plan", "execute", "verify"]
requested_stages = ["plan", "execute", "verify"]
[dispatch]
project_id = 4
iteration_id = 9
[coordinator]
actor_id = 15
installation_id = "{scope.installation}"
secret_ref = "writer"
''')
    monkeypatch.setenv("PM_INSTALLATION", INSTALLATION_PREFIX + "c" * 64)
    monkeypatch.setenv("PATH", "")
    original = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: original(transport=httpx.MockTransport(respond), **kw))
    args = build_parser().parse_args(["coordinate", "--instance-profile", str(profile),
                                     "--expected-generation", "0"])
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


@pytest.mark.parametrize("issue", ["stale", "missing_scope", "missing_status", "scope", "busy", "approval", "capacity", "quota", "binding",
                                    "absent", "routing", "expired", "conflict", "plan", "unavailable", "eligibility"])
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
    elif issue == "absent":
        workers.pop()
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
