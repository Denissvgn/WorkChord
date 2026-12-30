"""Exercise the PM generation fence and independent role clients against disposable queues."""

import asyncio
from collections import Counter
from contextlib import AsyncExitStack
from copy import deepcopy
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from functools import partial
import json
import re

import httpx
import pytest
from sqlalchemy import select

from app.agent_contract import WORK_DELIVERY_LINKS_FEATURE
from app.cli import iteration_coordinator
from app.cli.iteration_coordinator import Connection, Pause, Scope, Writer, activate, coordinate, host, tick
from app.cli.iteration_profiles import REVIEWER_ROLE_FEATURES, WORKER_ROLE_FEATURES
from app.cli.iteration_publish import build_parser
from app.cli.iteration_queue import Attempt, Review, Runtime
from app.main import app
from app.models.agent import AgentRun, AgentTaskAssignment
from app.models.calendar import Calendar
from app.models.iteration import Iteration
from app.models.task import Task
from app.models.operating_teams import OperatingTeam, OperatingTeamMember
from app.schemas.agent_team_setup import AgentTeamRuntimeAcknowledgement, AgentTeamRuntimeHandoff
from app.schemas.supplier_quota import SupplierAccountCreate, SupplierActorLink
from app.schemas.task_brief import BriefCriterion, TaskBrief
from app.schemas.task_routing import RoutingReviewer, RoutingRung, TaskRouting
from app.services.agent_routing_policy import ROUTING_POLICY_VERSION
from app.services.agent_team_setup_service import AgentTeamTopologyMember
from app.services.supplier_quota_service import SupplierQuotaService
from app.services.task_brief_service import TaskBriefService
from app.services import work_metrics
from app.services.work_metrics import working_today
from app.utils.time import utc_now
from tests.test_agent_team_setup import example_payload
from tests.test_agent_team_setup_qualification import default_candidate
from tests.test_github_reconciliation import FakeGitHub, _deliver_webhook, _delivery_payload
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
        await writer.check(lambda: datetime.now(timezone.utc))
        with pytest.raises(Pause):
            await activate(*second, 1)
        replacement = await activate(*second, 1, handover=True)
        with pytest.raises(Pause):
            await writer.check(lambda: datetime.now(timezone.utc))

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
            views["/agent/capabilities"]["actor"].update(id=pm.id, profile_id=pm.profile_id)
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
        key = f"coordinate-{pm.id}-{command['task_id']}-{command['expected_task_version']}-execution"
        previous = replacement
        replacement = await activate(*first, previous.generation, handover=True)
        with pytest.raises(Pause, match="^reconcile_server_state$"):
            await previous.session.call("/agent/assignments", command, key=key)
        replayed = await replacement.session.call("/agent/assignments", command, key=key)
        assert replayed["id"] == assigned["assignment"]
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
                assert await review.decide("reject", reason="Missing a step",
                    evidence={"issue": "missing command"}, return_to=owner.id) == rejected
                stale = review
                renewed = await (await runtime(worker, "remote")).begin()
                assert "missing command" in str(renewed.context["timeline"])
                assert renewed.context["task"]["brief"]["acceptance_criteria"][0]["id"] == "example"
                reviewer = await runtime(verifier, "remote")
                replacement = await activate(*second, replacement.generation, handover=True)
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
        await winner.check(lambda: datetime.now(timezone.utc))
        with pytest.raises(Pause, match="writer_changed"):
            await winner.check(lambda: winner.expiry)


_REPOSITORY = "https://github.com/example/project"
_CRITERIA = [dict(criterion_id="example", criterion_revision=1, state="completed", evidence="Repeated example")]


@pytest.fixture
async def linked_delivery(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch):
    """One task with real assignment, role and webhook transactions; ``lose`` drops the next reply on a path."""
    team = await setup(monkeypatch, db_session, db_session_factory, "trusted_local", tmp_path)
    controller, worker, verifier = team.manifest.controller, team.manifest.workers[0], team.manifest.verifiers[0]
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
    task_id, iteration_id, lost = task.id, task.iteration_id, []

    class Transport(httpx.ASGITransport):
        async def handle_async_request(self, request):
            response = await super().handle_async_request(request)
            if lost and request.url.path.endswith(lost[0]):
                lost.pop()
                await response.aread()
                raise httpx.ReadTimeout("The reply was lost")
            return response

    async with AsyncExitStack() as stack:
        async def new_client():
            return await stack.enter_async_context(
                httpx.AsyncClient(transport=Transport(app=app), base_url="http://localhost:8001"))

        client = await new_client()
        identifier, credential = await attach_installation(
            client, pm, team.sink.keys[controller.actor_key], controller.default_model_binding_key, tmp_path, "pi")
        writer = await activate(Scope(project.id, iteration_id, pm.id, identifier), Connection(client, credential), 0)

        class Delivery:
            worker_actor = owner.id

            async def runtime(self, role):
                spec = worker if role == "worker" else verifier
                return Runtime(Connection(await new_client(), team.sink.keys[spec.actor_key]),
                               team.actors[spec.actor_key].id, project.id, iteration_id,
                               "runtime-" + spec.default_model_binding_key, "remote")

            async def state(self):
                async with db_session_factory() as session:
                    current = await session.get(Task, task_id)
                    runs = (await session.scalars(select(AgentRun.id).where(AgentRun.task_id == task_id))).all()
                    return current.version, current.status, len(runs)

            async def assign(self, purpose):
                version = (await self.state())[0]
                return await writer.session.call("/agent/assignments", dict(
                    task_id=task_id, purpose=purpose, expected_task_version=version,
                    actor_id=owner.id if purpose == "execution" else qa.id, team_member_id=base.member.id,
                    reviewer_profile_id=qa.profile_id), key=f"{purpose}-{version}")

            async def webhook(self, action, head, updated):
                async with db_session_factory() as session:
                    result = await _deliver_webhook(
                        session, f"{action}-{updated}", _delivery_payload(action, FakeGitHub.payload(head, updated)))
                    await session.commit()
                assert result.matched

            def lose(self, path):
                lost.append(path)

        yield Delivery()


def _submission(head, revision=0):
    return dict(summary="Revised instructions", evidence={"revision": revision}, criteria=_CRITERIA,
                commit_url=f"{_REPOSITORY}/commit/{head}", pr_url=f"{_REPOSITORY}/pull/39")


@pytest.mark.parametrize("db_session_factory", DATABASES, indirect=True)
@pytest.mark.parametrize("actions", [
    ("edited",), ("synchronize",), ("ready_for_review",), ("edited", "synchronize", "ready_for_review"),
])
async def test_review_survives_pull_request_updates_through_rework(linked_delivery, db_session_factory, actions):
    await linked_delivery.assign("execution")
    attempt = await (await linked_delivery.runtime("worker")).begin()
    for revision, head in enumerate(("a" * 40, "b" * 40)):
        submitted = await attempt.submit(**_submission(head, revision))
        for minute, action in enumerate(actions):
            await linked_delivery.webhook(action, head, f"2026-07-0{revision + 1}T10:{minute:02}:00Z")
        version = (await linked_delivery.state())[0]
        assert version == submitted + len(actions)
        await linked_delivery.assign("verification")
        review = await (await linked_delivery.runtime("verifier")).review()
        assert (review.version, review.author) == (version, linked_delivery.worker_actor)
        assert review.submission["task_version"] == submitted
        assert review.submission["evidence"] == {"revision": revision}
        if revision == 0:
            rejected = await review.decide("reject", reason="Missing a step", evidence={"issue": "missing command"})
            assert rejected["rework_assignment"]["actor_id"] == linked_delivery.worker_actor
            stale = review
            attempt = await (await linked_delivery.runtime("worker")).begin()
            assert "missing command" in str(attempt.context["timeline"])
    before = await linked_delivery.state()
    with pytest.raises(Pause):
        await stale.decide("pass", reason="Old revision", evidence={"revision": 0})
    with pytest.raises(Pause):
        await replace(review, version=stale.version).decide("pass", reason="Old revision", evidence={"revision": 0})
    assert await linked_delivery.state() == before
    accepted = await review.decide("pass", reason="Reproduced", evidence={"revision": 1})
    assert accepted["task"]["status"] == "resolved" and accepted["merge_approval"]["state"] == "pending"
    assert accepted["merge_approval"]["commit_sha"] == "b" * 40


@pytest.mark.parametrize("db_session_factory", DATABASES, indirect=True)
async def test_reviewer_can_reject_after_a_pass_that_awaits_its_merge(linked_delivery, db_session_factory):
    await linked_delivery.assign("execution")
    attempt = await (await linked_delivery.runtime("worker")).begin()
    await attempt.submit(**_submission("a" * 40))
    await linked_delivery.assign("verification")
    review = await (await linked_delivery.runtime("verifier")).review()
    passed = await review.decide("pass", reason="Reproduced", evidence={"revision": 0})
    assert passed["merge_approval"]["state"] == "pending"
    linked_delivery.lose("/reviews/verdict")
    finding = dict(reason="The example fails on a clean checkout", evidence={"issue": "missing command"})
    with pytest.raises(Pause, match="^reconcile_write$"):
        await review.decide("reject", **finding)
    before = await linked_delivery.state()
    rejected = await review.decide("reject", **finding)
    assert await linked_delivery.state() == before
    assert rejected["task"]["status"] == "active"
    assert rejected["rework_assignment"]["actor_id"] == linked_delivery.worker_actor


@pytest.mark.parametrize("db_session_factory", DATABASES, indirect=True)
async def test_lost_renewal_reply_replays_the_recorded_renewal(linked_delivery, db_session_factory):
    await linked_delivery.assign("execution")
    attempt = await (await linked_delivery.runtime("worker")).begin()
    linked_delivery.lose("/work/renew")
    with pytest.raises(Pause, match="^reconcile_write$"):
        await attempt.renew()
    before = await linked_delivery.state()
    renewed = await attempt.renew()
    assert await linked_delivery.state() == before
    assert renewed.fence()["expected_task_version"] == before[0]
    again = await renewed.renew()
    assert again.fence()["expected_task_version"] == before[0] + 1
    with pytest.raises(Pause):
        await attempt.submit(**_submission("a" * 40))
    await again.submit(**_submission("a" * 40))
    before = await linked_delivery.state()
    with pytest.raises(Pause):
        await attempt.renew()
    assert await linked_delivery.state() == before


def _observation(version, **changes):
    payload = dict(context_kind="external_link", action="github_webhook_update", version=version,
                   details=dict(external_link_id=7))
    payload.update(changes)
    return dict(title="task_context_changed", item_type="task_event", actor_type="system", actor_id=None,
                payload=payload)


@pytest.mark.parametrize("events,accepted", [
    ([_observation(6), _observation(7)], True),
    ([_observation(7), _observation(6, action="github_status_refresh", details=dict(external_link_ids=[7]))], True),
    ([], False),
    ([_observation(6)], False),
    ([_observation(7)], False),
    ([_observation(6), _observation(6), _observation(7)], False),
    ([_observation(6), _observation(7, action="update")], False),
    ([_observation(6), _observation(7, action="delete")], False),
    ([_observation(6), _observation(7, context_kind="request")], False),
    ([_observation(6), _observation(7, details={})], False),
    ([_observation(6), _observation(7, details=dict(external_link_id=8))], False),
    ([_observation(6), _observation(7, details=dict(external_link_id=9))], False),
    ([_observation(6), dict(_observation(7), actor_type="agent")], False),
    ([_observation(6), dict(_observation(7), title="task_brief_changed")], False),
    ([_observation(6), dict(_observation(7), payload=None)], False),
])
async def test_review_accepts_only_recorded_pull_request_updates_after_submission(role_queue, events, accepted):
    runtime, handle, _, calls = role_queue("verifier")
    handle.task["version"] = 7
    handle.task["external_links"] = [
        dict(id=7, provider="github", metadata_json=dict(github_type="pull_request")),
        dict(id=8, provider="github", metadata_json=dict(github_type="issue")),
    ]
    context = json.loads((await runtime.connection.client.get(
        "/api/agent/tasks/31/context", headers={"X-Agent-API-Key": runtime.connection.credential})).content)
    context["timeline"] += events
    original = runtime.connection.call

    async def call(path, *args, **options):
        return context if path.startswith("/agent/tasks/31/context") else await original(path, *args, **options)

    object.__setattr__(runtime.connection, "call", call)
    if accepted:
        review = await runtime.review()
        assert (review.version, review.submission["task_version"], review.author) == (7, 5, 1)
    else:
        with pytest.raises(Pause, match="^reconcile_submitted_revision$") as held:
            await runtime.review()
        assert held.value.owner == "verifier" and "Have the PM check" in held.value.corrective_action
    assert all(method == "GET" for method, _ in calls)


_CAPABILITIES = "/agent/capabilities"
_WORK_QUEUE = "/agent/me/work"
_REVIEW_QUEUE = "/agent/me/reviews"
_TASK_CONTEXT = "/agent/tasks/31/context"


@pytest.fixture
def role_queue():
    def build(role, after_read=None, *, deny=None, planned_alias=None):
        worker = role == "worker"
        actor_id = 1 if worker else 2
        reviewer_profile = 26
        scopes = ["tasks:read", "work:execute"] if worker else ["verification:read", "verification:write"]
        features = ["complete-task-context", "my-work-v1", "atomic-begin-submit", "fenced-claims", "atomic-renew-v1",
                    "verification-v1"]
        caps = dict(api_contract="workchord-agent/v1", scopes=scopes.copy(), features=features, access_notice=None,
                    actor=dict(id=actor_id, enabled=True, lifecycle_state="active", role=role,
                               profile_id=25 if worker else reviewer_profile, scopes=scopes, last_seen_at=None))
        task = dict(id=31, version=5, project_id=4, iteration_id=9,
                    status="planned" if worker else "resolved", claimed_by=None)
        if planned_alias is not None:
            field = "first_rung" if worker else "reviewer"
            task["brief"] = dict(routing={field: dict(configured_model_alias=planned_alias)})
        assignment = dict(id=19, actor_id=actor_id, task_id=31, reviewer_profile_id=reviewer_profile,
                          purpose="execution" if worker else "verification", state="queued")
        item = dict(assignment=assignment, task=task, blocker_codes=[])
        submission = dict(task_version=5, run_id=39)
        context = dict(assignment=assignment, task=task, start_ready=True, started=False, timeline=[
            dict(title="agent.work_submitted", item_type="task_event", actor_type="agent", actor_id=1,
                 payload=submission),
        ])
        run = dict(id=39, task_id=31, actor_id=actor_id, assignment_id=19, claim_generation=2, status="running")
        receipt = dict(assignment=dict(assignment, state="accepted"), run=run,
                       task=dict(task, status="active", version=6, claimed_by=actor_id),
                       claim_id="confidential-test-fence", claim_generation=2)
        work_result = dict(assignment=dict(assignment, state="fulfilled"), run=dict(run, status="succeeded"),
                           task=dict(task, status="resolved", version=7), recovery_required=False)
        reads = {_CAPABILITIES: caps, _TASK_CONTEXT: context}
        writes = {}
        if worker:
            reads[_WORK_QUEUE] = dict(state="start_assigned", current=None, next=item, queue_revision=1)
            writes.update({f"{_WORK_QUEUE}/begin": receipt, f"{_WORK_QUEUE}/renew": receipt,
                           f"{_WORK_QUEUE}/submit": work_result})
        else:
            reads[_REVIEW_QUEUE] = dict(items=[item])
            writes[f"{_REVIEW_QUEUE}/verdict"] = dict(task=dict(task, status="closed", version=6),
                                                     review_assignment=dict(assignment, state="fulfilled"))
        calls = []
        credential = f"private-{role}-credential"

        def respond(request):
            path = request.url.path.removeprefix("/api")
            calls.append((request.method, path))
            assert request.headers["X-Agent-API-Key"] == credential
            if deny is not None and path == deny[0]:
                return httpx.Response(deny[1], json=dict(detail="private server denial", credential=credential,
                                                        last_contact="2024-01-02T03:04:05+00:00"))
            if request.method == "GET":
                result = httpx.Response(200, json=reads[path])
                if after_read is not None:
                    override = after_read(path, caps)
                    if override is not None:
                        return override
                return result
            assert request.method == "POST" and request.headers["Idempotency-Key"]
            return httpx.Response(200, json=writes[path])

        client = httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond))
        runtime = Runtime(Connection(client, credential), actor_id, 4, 9, "model", "listener")
        handle = Attempt(runtime, receipt, context) if worker else Review(runtime, 19, 5, task, submission, 1, None)
        return runtime, handle, caps, calls

    return build


async def run_queue_operation(runtime, handle, operation):
    if operation == "begin":
        return await runtime.begin()
    if operation == "review":
        return await runtime.review()
    if operation == "renew":
        return await handle.renew()
    if operation == "submit":
        return await handle.submit(summary="Updated guide", evidence={"example": "repeated"}, criteria=[])
    assert operation == "verdict"
    return await handle.decide("pass", reason="Reproduced", evidence={"example": "repeated"})


@pytest.mark.parametrize("role, operation, queue, reason, binding", [
    ("worker", "begin", _WORK_QUEUE, "check_execution_model", "execution"),
    ("verifier", "review", _REVIEW_QUEUE, "check_review_model", "review"),
])
@pytest.mark.parametrize("matches", [False, True])
async def test_queue_model_check_preserves_verified_role_contact(role_queue, role, operation, queue, reason, binding, matches):
    older, latest = "2025-01-01T00:00:00+00:00", "2025-01-01T00:00:01+00:00"
    private = "private planned model alias"

    def advance_contact(path, caps):
        if path == _WORK_QUEUE:
            caps["actor"]["last_seen_at"] = latest

    runtime, handle, caps, calls = role_queue(role, advance_contact, planned_alias="model" if matches else private)
    caps["actor"]["last_seen_at"] = older if role == "worker" else latest
    async with runtime.connection.client:
        if matches:
            result = await run_queue_operation(runtime, handle, operation)
            assert isinstance(result, Attempt if role == "worker" else Review)
        else:
            with pytest.raises(Pause, match=f"^{reason}$") as denied:
                await run_queue_operation(runtime, handle, operation)
            hold = denied.value
            assert (hold.owner, hold.contact, hold.codes, hold.role_details) == (role, latest, [], {})
            assert f"observed runtime model with the planned {binding} binding" in hold.corrective_action
            assert all(value not in str(vars(hold)) for value in (private, older, runtime.connection.credential))

    expected = [("GET", _CAPABILITIES), ("GET", queue)]
    if matches or role == "worker":
        expected.extend([("GET", _CAPABILITIES), ("GET", _TASK_CONTEXT)])
    if matches and role == "worker":
        expected.extend([("GET", _CAPABILITIES), ("POST", f"{_WORK_QUEUE}/begin")])
    assert calls == expected


@pytest.mark.parametrize("role,operation,feature,before,protected", [
    ("worker", "begin", "my-work-v1", (), ("GET", _WORK_QUEUE)),
    ("worker", "begin", "complete-task-context", (_WORK_QUEUE,), ("GET", _TASK_CONTEXT)),
    ("worker", "begin", "atomic-begin-submit", (_WORK_QUEUE, _TASK_CONTEXT), ("POST", f"{_WORK_QUEUE}/begin")),
    ("worker", "begin", "fenced-claims", (_WORK_QUEUE, _TASK_CONTEXT), ("POST", f"{_WORK_QUEUE}/begin")),
    ("worker", "renew", "atomic-renew-v1", (), ("POST", f"{_WORK_QUEUE}/renew")),
    ("worker", "submit", "atomic-begin-submit", (), ("POST", f"{_WORK_QUEUE}/submit")),
    ("verifier", "review", "verification-v1", (), ("GET", _REVIEW_QUEUE)),
    ("verifier", "review", "complete-task-context", (_REVIEW_QUEUE,), ("GET", _TASK_CONTEXT)),
    ("verifier", "verdict", "verification-v1", (), ("POST", f"{_REVIEW_QUEUE}/verdict")),
])
async def test_queue_requires_advertised_operation(role_queue, role, operation, feature, before, protected):
    runtime, handle, caps, calls = role_queue(role)
    if operation == "review":
        caps["actor"]["scopes"].remove("verification:write")
        caps["scopes"].remove("verification:write")
    async with runtime.connection.client:
        caps["features"].remove(feature)
        with pytest.raises(Pause, match="^check_queue_capabilities$") as denied:
            await run_queue_operation(runtime, handle, operation)
        assert denied.value.owner == role and feature in denied.value.corrective_action
        assert [call for call in calls if call[1] != _CAPABILITIES] == [("GET", path) for path in before]
        assert calls[-1] == ("GET", _CAPABILITIES)

        caps["features"].append(feature)
        calls.clear()
        assert await run_queue_operation(runtime, handle, operation) is not None
        assert calls.count(protected) == 1
        index = calls.index(protected)
        assert index > 0 and calls[index - 1] == ("GET", _CAPABILITIES)


@pytest.mark.parametrize("section,field,value,reason", [
    (None, "api_contract", "private server claim", "check_queue_contract"),
    (None, "features", "my-work-v1", "check_queue_contract"),
    (None, "features", ["my-work-v1", {"detail": "private server claim"}], "check_queue_contract"),
    (None, "scopes", None, "check_queue_contract"),
    (None, "scopes", ["tasks:read"], "check_queue_contract"),
    (None, "access_notice", {}, "check_role_access"),
    (None, "access_notice", {"code": "no_project_membership", "principal_id": 21, "message": "private server claim"},
     "check_role_access"),
    ("actor", "scopes", "tasks:read", "check_queue_contract"),
    ("actor", "enabled", "private server claim", "check_role_access"),
    ("actor", "id", True, "check_role_access"),
    ("actor", "lifecycle_state", "disabled", "check_role_access"),
    ("actor", "role", "pm", "check_role_access"),
])
async def test_queue_rejects_malformed_or_ambiguous_capabilities(role_queue, section, field, value, reason):
    runtime, _, caps, calls = role_queue("worker")
    contact = caps["actor"]["last_seen_at"] = "2024-01-01T00:00:00+00:00"
    (caps[section] if section else caps)[field] = value
    async with runtime.connection.client:
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await runtime.begin()
    assert calls == [("GET", _CAPABILITIES)]
    assert denied.value.owner == "worker" and denied.value.corrective_action
    incompatible = field in {"api_contract", "enabled", "id", "lifecycle_state", "role"}
    assert denied.value.contact == (None if incompatible else contact)
    assert "private server claim" not in str(vars(denied.value))
    if isinstance(value, dict) and value.get("principal_id") == 21:
        assert "principal 21" in denied.value.corrective_action


@pytest.mark.parametrize("seen,current_contact,operation_contact", [
    pytest.param("2024-01-01T00:00:01Z", "2024-01-01T00:00:01+00:00", "2024-01-01T00:00:01+00:00", id="newer"),
    pytest.param("2023-12-31T23:59:59Z", "2023-12-31T23:59:59+00:00", "2024-01-01T00:00:00+00:00", id="older"),
    pytest.param(None, None, "2024-01-01T00:00:00+00:00", id="missing"),
    pytest.param("2024-01-01T00:00:00", None, "2024-01-01T00:00:00+00:00", id="naive"),
    pytest.param({"detail": "private invalid actor contact"}, None, "2024-01-01T00:00:00+00:00", id="invalid"),
    pytest.param("2099-01-01T00:00:00Z", None, "2024-01-01T00:00:00+00:00", id="future"),
    pytest.param("0001-01-01T00:00:00+01:00", None, "2024-01-01T00:00:00+00:00", id="out-of-range"),
])
@pytest.mark.parametrize("role,operation,preceding,withdrawn", [
    ("worker", "begin", (_WORK_QUEUE,), "tasks:read"),
    ("worker", "begin", (_WORK_QUEUE,), "complete-task-context"),
    ("worker", "begin", (_WORK_QUEUE, _TASK_CONTEXT), "fenced-claims"),
    ("worker", "renew", (), "atomic-renew-v1"),
    ("worker", "renew", (), "work:execute"),
    ("worker", "submit", (), "work:execute"),
    ("verifier", "review", (_REVIEW_QUEUE,), "verification:read"),
    ("verifier", "review", (_REVIEW_QUEUE,), "complete-task-context"),
    ("verifier", "verdict", (), "verification:write"),
    ("verifier", "verdict", (), "verification-v1"),
])
async def test_queue_rechecks_after_withdrawal(
    role_queue, role, operation, preceding, withdrawn, seen, current_contact, operation_contact,
):
    is_scope = ":" in withdrawn

    def withdraw(caps):
        caps["actor"]["last_seen_at"] = seen
        if is_scope:
            caps["actor"]["scopes"].remove(withdrawn)
            caps["scopes"].remove(withdrawn)
        else:
            caps["features"].remove(withdrawn)

    def after_read(path, caps):
        if preceding and path == preceding[-1]:
            withdraw(caps)

    runtime, handle, caps, calls = role_queue(role, after_read)
    caps["actor"]["last_seen_at"] = "2024-01-01T00:00:00+00:00"
    caps["last_seen_at"] = "2024-01-02T00:00:00+00:00"
    async with runtime.connection.client:
        if not preceding:
            handle = await (runtime.begin() if role == "worker" else runtime.review())
            withdraw(caps)
            calls.clear()
        reason = "actor_scope_mismatch" if is_scope else "check_queue_capabilities"
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await run_queue_operation(runtime, handle, operation)
    hold = denied.value
    assert (hold.owner, hold.contact) == (role, operation_contact if preceding else current_contact)
    assert withdrawn in hold.corrective_action
    assert all(value not in str(vars(hold)) for value in (
        "private invalid actor contact", caps["last_seen_at"], f"private-{role}-credential",
        "2099-01-01", "0001-01-01",
    ))
    assert calls == [call for path in preceding for call in (("GET", _CAPABILITIES), ("GET", path))] + [
        ("GET", _CAPABILITIES),
    ]


@pytest.mark.parametrize("status,seen,current_contact,operation_contact", [
    pytest.param(
        401, "2023-12-31T23:00:01-01:00", "2023-12-31T23:00:01-01:00", "2023-12-31T23:00:01-01:00", id="newer",
    ),
    pytest.param(
        403, "2023-12-31T23:59:59Z", "2023-12-31T23:59:59+00:00", "2024-01-01T00:00:00+00:00", id="older",
    ),
    pytest.param(403, None, None, "2024-01-01T00:00:00+00:00", id="missing"),
    pytest.param(403, "private invalid actor contact", None, "2024-01-01T00:00:00+00:00", id="invalid"),
    pytest.param(403, "2099-01-01T00:00:00Z", None, "2024-01-01T00:00:00+00:00", id="future"),
    pytest.param(403, "0001-01-01T00:00:00+01:00", None, "2024-01-01T00:00:00+00:00", id="out-of-range"),
])
@pytest.mark.parametrize("role,operation,preceding,denied_call,permission", [
    ("worker", "begin", (), ("GET", _WORK_QUEUE), "assignments:read or tasks:read"),
    ("worker", "begin", (_WORK_QUEUE,), ("GET", _TASK_CONTEXT), "tasks:read or verification:read"),
    ("worker", "begin", (_WORK_QUEUE, _TASK_CONTEXT), ("POST", f"{_WORK_QUEUE}/begin"), "work:execute"),
    ("worker", "renew", (), ("POST", f"{_WORK_QUEUE}/renew"), "work:execute"),
    ("worker", "submit", (), ("POST", f"{_WORK_QUEUE}/submit"), "work:execute"),
    ("verifier", "review", (), ("GET", _REVIEW_QUEUE), "verification:read or verification:write"),
    ("verifier", "review", (_REVIEW_QUEUE,), ("GET", _TASK_CONTEXT), "tasks:read or verification:read"),
    ("verifier", "verdict", (), ("POST", f"{_REVIEW_QUEUE}/verdict"), "verification:write"),
])
async def test_queue_access_denial_stops_with_role_guidance(
    role_queue, status, seen, current_contact, operation_contact, role, operation, preceding, denied_call, permission,
):
    def after_read(path, caps):
        if preceding and path == preceding[-1]:
            caps["actor"]["last_seen_at"] = seen

    runtime, handle, caps, calls = role_queue(role, after_read, deny=(denied_call[1], status))
    caps["actor"]["last_seen_at"] = "2024-01-01T00:00:00+00:00" if preceding else seen
    async with runtime.connection.client:
        with pytest.raises(Pause, match="^check_access$") as denied:
            await run_queue_operation(runtime, handle, operation)
    hold = denied.value
    assert (hold.owner, hold.contact) == (role, operation_contact if preceding else current_contact)
    assert f"{role} credential" in hold.corrective_action and permission in hold.corrective_action
    assert all(value not in str(vars(hold)) for value in (
        "private server denial", "private invalid actor contact", "2024-01-02T03:04:05+00:00",
        f"private-{role}-credential", "PM credential", "2099-01-01", "0001-01-01",
    ))
    assert calls == [call for path in preceding for call in (("GET", _CAPABILITIES), ("GET", path))] + [
        ("GET", _CAPABILITIES), denied_call,
    ]


@pytest.mark.parametrize("role,operation,queue", [
    ("worker", "begin", _WORK_QUEUE), ("verifier", "review", _REVIEW_QUEUE),
])
@pytest.mark.parametrize("in_flight", [False, True])
async def test_queue_observes_contact_at_capability_response(role_queue, role, operation, queue, in_flight, monkeypatch):
    now = datetime(2024, 1, 1, tzinfo=timezone.utc)
    seen = (now + timedelta(seconds=1)).isoformat()
    monkeypatch.setattr("app.cli.iteration_queue.utcnow", lambda: now)

    def after_read(path, caps):
        nonlocal now
        if path == _CAPABILITIES and in_flight:
            now += timedelta(seconds=1)
        if path == queue:
            now += timedelta(seconds=1)
            caps["actor"]["last_seen_at"] = None

    runtime, handle, caps, calls = role_queue(role, after_read, deny=(_TASK_CONTEXT, 403))
    caps["actor"]["last_seen_at"] = seen
    async with runtime.connection.client:
        with pytest.raises(Pause, match="^check_access$") as denied:
            await run_queue_operation(runtime, handle, operation)
    hold = denied.value
    assert (hold.owner, hold.contact) == (role, seen if in_flight else None)
    assert f"{role} credential" in hold.corrective_action
    assert calls == [("GET", path) for path in (_CAPABILITIES, queue, _CAPABILITIES, _TASK_CONTEXT)]


@pytest.mark.parametrize("role,operation,preceding,status,context_seen", [
    ("worker", "begin", (_WORK_QUEUE,), 403, None),
    ("worker", "begin", (_WORK_QUEUE, _TASK_CONTEXT), 401, "2024-01-02T00:00:00+00:00"),
    ("worker", "begin", (_WORK_QUEUE, _TASK_CONTEXT), 401, "2023-12-31T00:00:00+00:00"),
    ("worker", "begin", (_WORK_QUEUE, _TASK_CONTEXT), 401, None),
    ("verifier", "review", (_REVIEW_QUEUE,), 403, None),
    ("verifier", "review", (_REVIEW_QUEUE,), 503, None),
    ("verifier", "review", (_REVIEW_QUEUE,), 200, None),
])
async def test_queue_capability_read_failure_retains_contact_for_one_operation(
    role_queue, role, operation, preceding, status, context_seen,
):
    first_contact = "2024-01-01T00:00:00+00:00"
    private = "private capability failure detail"
    credential = f"private-{role}-credential"
    unverified = "2024-01-03T00:00:00+00:00"
    failure = dict(detail=private, credential=credential, last_contact=unverified)
    retry = False

    def after_read(path, caps):
        if path == _WORK_QUEUE:
            caps["actor"]["last_seen_at"] = context_seen
        if path == _CAPABILITIES:
            if retry:
                return httpx.Response(401, json=failure)
            if calls.count(("GET", _CAPABILITIES)) == len(preceding) + 1:
                return httpx.Response(status, json=[failure] if status == 200 else failure)

    runtime, handle, caps, calls = role_queue(role, after_read)
    caps["actor"]["last_seen_at"] = first_contact
    async with runtime.connection.client:
        reason = "check_role_access" if status in (401, 403) else "check_queue_contract"
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await run_queue_operation(runtime, handle, operation)
        hold = denied.value
        assert (hold.owner, hold.contact) == (role, max(first_contact, context_seen or first_contact))
        guidance = "project access" if status in (401, 403) else "capability"
        assert guidance in hold.corrective_action
        assert all(value not in str(vars(hold)) for value in (private, credential, unverified, "PM credential"))
        assert calls == [call for path in preceding for call in (("GET", _CAPABILITIES), ("GET", path))] + [
            ("GET", _CAPABILITIES),
        ]

        retry = True
        calls.clear()
        with pytest.raises(Pause, match="^check_role_access$") as denied:
            await run_queue_operation(runtime, handle, operation)
        assert (denied.value.owner, denied.value.contact) == (role, None)
        assert calls == [("GET", _CAPABILITIES)]


@pytest.mark.parametrize("role,operation,queue", [
    ("worker", "begin", _WORK_QUEUE), ("verifier", "review", _REVIEW_QUEUE),
])
@pytest.mark.parametrize("section,changes,reason", [
    ("actor", {"id": 7}, "check_role_access"),
    ("actor", {"role": "pm"}, "check_role_access"),
    ("actor", {"enabled": False}, "check_role_access"),
    (None, {"api_contract": "workchord-agent/v0"}, "check_queue_contract"),
])
async def test_queue_rejects_contact_from_incompatible_advertisements(
    role_queue, role, operation, queue, section, changes, reason,
):
    prior = "2024-01-01T00:00:00+00:00"
    unverified = "2024-01-02T00:00:00+00:00"

    def after_read(path, caps):
        if path == queue:
            caps["actor"]["last_seen_at"] = unverified
            (caps[section] if section else caps).update(changes)

    runtime, handle, caps, calls = role_queue(role, after_read)
    caps["actor"]["last_seen_at"] = prior
    async with runtime.connection.client:
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await run_queue_operation(runtime, handle, operation)
    assert (denied.value.owner, denied.value.contact) == (role, None)
    assert all(value not in str(vars(denied.value)) for value in (prior, unverified, "workchord-agent/v0"))
    assert calls == [("GET", _CAPABILITIES), ("GET", queue), ("GET", _CAPABILITIES)]


@pytest.mark.parametrize("operation,field,value", [
    ("renew", "claim_generation", True),
    ("renew", "claim_generation", 3),
    ("submit", "claim_id", {"detail": "private claim detail"}),
    ("submit", "claim_id", "short"),
])
async def test_queue_rejects_invalid_fences(role_queue, operation, field, value):
    runtime, handle, _, calls = role_queue("worker")
    handle.receipt[field] = value
    async with runtime.connection.client:
        with pytest.raises(Pause, match="^reconcile_claim$") as denied:
            await run_queue_operation(runtime, handle, operation)
    assert "reconcile the current WorkChord run and claim" in denied.value.corrective_action
    assert "private claim detail" not in str(vars(denied.value))
    assert not calls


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
    if work_metrics.utc_now is not utc_now:  # the fixed working day is still set
        pytest.fail("This workspace is for the coordinator, which reads its own clock: mark the test "
                    "`real_working_day`, so that its plan holds the real day.", pytrace=False)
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
    today = working_today()  # the fixed day, or the real one in a test marked for it
    calendar.year = today.year
    # A short window: code that reads another day than the plan's fails at once, not months later.
    iteration.start_date = max(today - timedelta(days=14), date(today.year, 1, 1))
    iteration.end_date = min(today + timedelta(days=14), date(today.year, 12, 31))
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


async def test_a_test_without_the_real_day_gets_no_coordinator_workspace():
    with pytest.raises(pytest.fail.Exception, match="mark the test `real_working_day`"):
        await routed_task_workspace(*[None] * 6)


@pytest.mark.real_working_day  # the coordinator reads its own clock, so the plan has to hold the real day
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
    assert (iteration.end_date - iteration.start_date).days <= 28  # a wrong day falls outside at once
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


@pytest.mark.real_working_day  # the coordinator reads its own clock, so the plan has to hold the real day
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
            row.update(account_id=3, account_kind="subscription", status="available", available_units="14",
                       observation={"state": "current"}, windows=[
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


_PM_DISPATCH_FEATURES = {"actor-task-assignments", "reviewer-feasibility-v1", "model-aware-routing-v1"}
_DISPATCH_FEATURES = WORKER_ROLE_FEATURES | REVIEWER_ROLE_FEATURES | _PM_DISPATCH_FEATURES


def workspace():
    from app.cli.reviewer_preflight import REVISIONS

    when = datetime.now(timezone.utc)
    scope = Scope(4, 9, 15, "1" * 32)
    team = dict(runtime_ready=True, topology_key="delivery", topology_revision=2, members=[])
    manifest = example_payload()
    packages = {member["role"]: member["skill_package"]
                for member in (manifest["controller"], manifest["workers"][0], manifest["verifiers"][0])}
    actors = []
    capacity_rows = {}
    for actor, role, scopes in [(15, "pm", ["planning:read", "planning:write", "assignments:write"]),
                                (16, "worker", ["assignments:read", "work:execute", "runs:write"]),
                                (17, "verifier", ["verification:read", "verification:write"])]:
        team["members"].append(dict(actor_id=actor, role=role, profile_key=f"{role}-profile", last_seen_at=when.isoformat(),
            runtime_ready=True, acknowledgement_state="current", skill_package=packages[role],
            runtime_identity={"state": "unknown" if role == "pm" else "current"},
            pm_harness_sessions_required=role == "pm", blocker_codes=[],
            binding_revisions={role: 1}))
        actors.append(dict(id=actor, role=role, profile_id=actor + 10, scopes=scopes, enabled=True,
            topology_revision=2, topology_key="delivery", project_access=True, running_runs=0, queue_revision=1,
            queued_assignments=0, accepted_assignments=0, eligible_model_bindings=[
                dict(id=actor + 30, revision=1, selectable=True, is_default=True, model_catalog_key=role,
                     model_catalog_id=actor)]))
        capacity_rows[actor] = dict(actor_id=actor, catalog_key=role, catalog_entry_id=actor,
            available_units="14", account_id=3, status="available", account_kind="subscription",
            observation={"state": "current"}, windows=[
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
    pm = actors[0]
    views = {
        "/agent/capabilities": dict(api_contract="workchord-agent/v1", scopes=pm["scopes"].copy(), access_notice=None,
                                    actor=dict(id=pm["id"], profile_id=pm["profile_id"], role="pm", enabled=True,
                                               lifecycle_state="active", scopes=pm["scopes"].copy()),
                                    features=sorted(_DISPATCH_FEATURES),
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
    ("pm_flag_newer_legacy", "reconnect_runtime", "pm"),
    ("pm_flag_false", "reconnect_runtime", "pm"),
    ("pm_flag_no_installation_contact", "reconnect_runtime", "pm"),
    ("pm_flag_false_no_installation_contact", "reconnect_runtime", "pm"),
    ("pm_unready", "reconnect_runtime", "pm"),
    ("multiple_unready", "reconnect_runtime", "worker"),
    ("pm_stale", "reconnect_runtime", "pm"),
    ("pm_permission", "check_role_access", "pm"),
    ("pm_legacy_permission", "check_role_access", "pm"),
    ("pm_missing_team_row", "check_team_membership", "pm"),
    ("pm_disabled_actor", "check_role_access", "pm"),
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
    if issue.startswith("pm_flag"):
        if issue.startswith("pm_flag_false"):
            pm["pm_harness_sessions_required"] = False
        else:
            pm.pop("pm_harness_sessions_required")
        pm["runtime_identity"]["state"] = "current"
        if issue != "pm_flag":
            pm["last_seen_at"] = (seen - timedelta(seconds=1)).isoformat()
            harnesses["installations"][0]["last_seen_at"] = (
                None if issue.endswith("no_installation_contact") else (seen - timedelta(seconds=2)).isoformat()
            )
    elif issue == "pm_unready":
        team["runtime_ready"] = pm["runtime_ready"] = False
    elif issue == "multiple_unready":
        team["runtime_ready"] = pm["runtime_ready"] = worker["runtime_ready"] = False
        pm["last_seen_at"] = None
    elif issue == "pm_stale":
        pm["last_seen_at"] = "2020-01-01T00:00:00Z"
    elif issue in {"pm_permission", "pm_legacy_permission", "pm_missing_team_row", "pm_disabled_actor"}:
        pm_actor["last_seen_at"] = (seen - timedelta(seconds=1)).isoformat()
        if issue == "pm_missing_team_row":
            team["members"].remove(pm)
        elif issue == "pm_disabled_actor":
            pm_actor["enabled"] = False
        else:
            pm_actor["scopes"].remove("planning:read")
        if issue == "pm_legacy_permission":
            pm.update(pm_harness_sessions_required=False, last_seen_at=pm_actor["last_seen_at"])
            harnesses["installations"][0]["last_seen_at"] = (seen - timedelta(seconds=2)).isoformat()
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
            assert denied.value.role_details["pm"]["last_contact"] == seen.isoformat()
        if issue.startswith("pm_flag") or issue == "pm_legacy_permission":
            assert denied.value.contact == harnesses["installations"][0]["last_seen_at"]
            assert denied.value.role_details == {}
        if issue == "pm_disabled_actor":
            assert denied.value.contact is None
        if issue in {"pm_unready", "pm_stale", "pm_permission", "pm_binding", "pm_team_scope"}:
            assert denied.value.contact == seen.isoformat()
        if issue == "pm_missing_team_row":
            assert denied.value.contact == seen.isoformat()
            assert "reconcile the registered actor's role and profile" in denied.value.corrective_action
        if issue in {"recovered_topology", "enforced_rollout"}:
            hold = denied.value
            assert (hold.contact, hold.task, hold.codes, hold.role_details) == (seen.isoformat(), None, [], {})
            guidance = "restore the server's model-aware-routing-v1" if issue == "recovered_topology" else (
                "restore effective shadow mode"
            )
            assert guidance in hold.corrective_action
    assert not dispatched


@pytest.mark.parametrize("case, reason", [
    ("advancing", "check_team_membership"),
    ("older_read", "check_team_membership"),
    ("later_leaf", "check_team_membership"),
    ("unobserved", "check_team_membership"),
    ("malformed", "check_team_membership"),
    ("future", "check_team_membership"),
    ("disabled", "check_team_membership"),
    ("duplicate_id", "check_team_membership"),
    ("duplicate_id_missing_permission", "check_team_membership"),
    ("duplicate_profile", "check_registered_actor"),
    ("profile_mismatch", "check_registered_actor"),
    ("replacement", "check_team_membership"),
    ("team_role_mismatch", "check_team_membership"),
    ("other_team_pm", "check_team_membership"),
    ("superseded_writer", "writer_changed"),
])
async def test_missing_pm_team_row_reports_only_verified_installation_contact(
    case, reason, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    harness_path = "/agent/me/pm-harnesses"
    harnesses = views[harness_path]
    installation, = harnesses["installations"]
    members = views["/agent/team-setup/status"]["members"]
    pm_row = members.pop(0)
    actors = views["/agent/actors"]
    pm = actors[0]
    views[f"/team-member-profiles/{pm['profile_id']}"] = {}
    seen = datetime.fromisoformat(pm_row["last_seen_at"])
    older, latest, legacy, other = [(seen - timedelta(seconds=i)).isoformat() for i in (4, 3, 2, 1)]
    future = (seen + timedelta(days=1)).isoformat()
    private = "private service detail"
    pm.update(last_seen_at=legacy, detail=private)
    installation.update(last_seen_at=other, detail=private)
    harnesses["installations"].append(dict(installation, id="2" * 32))
    held_task = add_earlier_leaf(views, 30) if case == "later_leaf" else views["/tasks/31"]
    if case == "disabled":
        pm["enabled"] = False
    elif case in {"duplicate_id", "duplicate_id_missing_permission"}:
        if case == "duplicate_id_missing_permission":
            pm["scopes"].remove("planning:read")
        actors.append(dict(pm, role="worker"))
    elif case == "duplicate_profile":
        actors.append(dict(pm, id=18))
    elif case == "profile_mismatch":
        pm["profile_id"] += 1
    elif case == "replacement":
        pm["id"] = 18
    elif case == "team_role_mismatch":
        members.append(dict(pm_row, role="worker"))
    elif case == "other_team_pm":
        members.append(dict(pm_row, actor_id=18))

    status_contacts = iter({
        "older_read": (latest, older), "later_leaf": (older, older, latest), "unobserved": (None, None),
        "malformed": (None, {"detail": private}), "future": (None, future),
    }.get(case, (older, latest)))
    writes, session_credentials = [], set()

    def trace(request):
        path = request.url.path.removeprefix("/api")
        credential = request.headers["X-Agent-API-Key"]
        if path == harness_path and credential.startswith(SESSION_PREFIX):
            session_credentials.add(credential)
            installation["last_seen_at"] = next(status_contacts)
        if path == "/agent/actors" and case == "superseded_writer":
            harnesses["generation"] += 1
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
    contact = latest if case in {"advancing", "older_read", "later_leaf"} else None
    owner = "operator" if case == "superseded_writer" else "pm"
    assert (hold["action"], hold["task"], hold["owner"], hold["reason"], hold["last_contact"]) == (
        "hold", held_task["id"], owner, reason, contact,
    )
    if reason == "check_team_membership":
        assert "reconcile the registered actor's role and profile" in hold["corrective_action"]
    assert hold["blocker_codes"] == [] and "role_details" not in hold
    assert len(session_credentials) == 1
    hidden = (private, credential, *session_credentials, older, latest, legacy, other, future, pm_row["last_seen_at"])
    assert all(value not in output.out + output.err for value in hidden if value != contact)
    assert writes == [f"{harness_path}/{scope.installation}/activate"]
    assert not dispatched


@pytest.mark.parametrize("source, id_field", [("roster", "id"), ("team", "actor_id")])
@pytest.mark.parametrize("role", ["pm", "worker", "verifier"])
@pytest.mark.parametrize("read_number", [1, 2], ids=["selection", "confirmation"])
@pytest.mark.parametrize("conflict", [
    "cross_role_duplicate", "same_role_duplicate", "string_alias", "malformed_id", "wrong_role", "disabled",
])
async def test_dispatch_holds_for_conflicting_actor_identity(
    source, id_field, role, read_number, conflict, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    roster_path, team_path = "/agent/actors", "/agent/team-setup/status"
    actor = next(row for row in views[roster_path] if row["role"] == role)
    member = next(row for row in views[team_path]["members"] if row["role"] == role)
    actor.update(name=f"{role}-actor", last_seen_at=member["last_seen_at"])
    member["actor_name"] = actor["name"]
    views[f"/team-member-profiles/{actor['profile_id']}"] = dict(id=actor["profile_id"], seed_key=member["profile_key"])
    seen = member["last_seen_at"]
    unverified = (datetime.fromisoformat(seen) - timedelta(seconds=1)).isoformat()
    private = "private service identity detail"
    path = roster_path if source == "roster" else team_path
    conflicting = deepcopy(views[path])
    rows = conflicting if source == "roster" else conflicting["members"]
    row = next(item for item in rows if item["role"] == role)
    unrelated_role = "worker" if role == "pm" else "pm"
    changes = {"last_seen_at": unverified, "detail": private, "corrective_action": private}
    if conflict in {"cross_role_duplicate", "string_alias", "wrong_role"}:
        changes["role"] = unrelated_role
    if conflict in {"cross_role_duplicate", "string_alias"}:
        changes["name" if source == "roster" else "actor_name"] = f"{unrelated_role}-conflicting-actor"
    if conflict == "string_alias":
        changes[id_field] = str(row[id_field])
    elif conflict == "malformed_id":
        changes[id_field] = {"detail": private}
    elif conflict == "disabled":
        changes["enabled"] = False
    if conflict in {"wrong_role", "disabled"}:
        row.update(changes)
    else:
        rows.append(dict(row, **changes))

    calls = []

    def trace(request):
        requested = request.url.path.removeprefix("/api")
        calls.append((request.method, requested))
        if requested == path and calls.count(("GET", path)) == read_number:
            return httpx.Response(200, json=conflicting)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    reason = "check_team_membership"
    if source == "roster":
        if conflict in {"same_role_duplicate", "malformed_id", "wrong_role"}:
            reason = "check_registered_actor"
        elif conflict == "disabled":
            reason = "check_role_access"
    guidance = {
        "check_team_membership": "reconcile the registered actor's role and profile",
        "check_registered_actor": "one registered actor for this role",
        "check_role_access": "verify that the actor is active",
    }
    assert (hold["action"], hold["task"], hold["owner"], hold["reason"], hold["last_contact"]) == (
        "hold", views["/tasks/31"]["id"], role, reason, None,
    )
    assert guidance[reason] in hold["corrective_action"]
    assert hold["blocker_codes"] == [] and "role_details" not in hold
    assert all(value not in output.out + output.err for value in (
        private, credential, SESSION_PREFIX, actor["name"], seen, unverified,
    ))
    assert calls.count(("GET", path)) == read_number
    assert calls.count(("POST", "/agent/tasks/31/routing-preview")) == read_number - 1
    assert ("POST", "/agent/assignments") not in calls and not dispatched


@pytest.mark.parametrize("extra", ["none", "valid_peers", "roster_conflict", "team_conflict"])
async def test_dispatch_keeps_unambiguous_work_eligible(extra):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    actors = views["/agent/actors"]
    members = views["/agent/team-setup/status"]["members"]
    earlier = None
    if extra != "none":
        for actor, member in zip(actors.copy(), members.copy(), strict=True):
            peer_id = actor["id"] + 10
            actors.append(dict(actor, id=peer_id, profile_id=actor["profile_id"] + 10))
            members.append(dict(member, actor_id=peer_id, profile_key=f"peer-{actor['role']}"))
    if extra in {"roster_conflict", "team_conflict"}:
        peer_worker, peer_member = actors[-2], members[-2]
        earlier = add_earlier_leaf(views, 30)
        earlier["routing_check"]["assignee_profile_id"] = peer_worker["profile_id"]
        if extra == "roster_conflict":
            actors.append(dict(peer_worker, role="verifier"))
        else:
            members.append(dict(peer_member, role="verifier"))

    calls = []

    def trace(request):
        calls.append((request.method, request.url.path.removeprefix("/api")))
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        result = await tick(writer)

    assert (result["action"], result["task"], result["actor"]) == ("assigned", views["/tasks/31"]["id"], actors[1]["id"])
    if earlier is not None:
        assert calls.count(("GET", f"/tasks/{earlier['id']}")) == 2
        assert ("POST", f"/agent/tasks/{earlier['id']}/routing-preview") not in calls
    assert calls.count(("POST", "/agent/assignments")) == len(dispatched) == 1
    assert dispatched[0]["task_id"] == result["task"]


@pytest.mark.parametrize("role", ["worker", "verifier"])
@pytest.mark.parametrize("read_number, change", [
    pytest.param(1, "missing", id="selection-missing"),
    pytest.param(2, "missing", id="confirmation-missing"),
    pytest.param(2, "missing_with_newer_roster", id="confirmation-missing-with-newer-roster"),
    pytest.param(1, "stale", id="selection-stale"),
    pytest.param(2, "stale", id="confirmation-stale"),
    pytest.param(1, "synthetic_stale", id="selection-synthetic-stale-blocker"),
    pytest.param(2, "synthetic_stale", id="confirmation-synthetic-stale-blocker"),
])
async def test_dispatch_holds_for_missing_team_row_or_stale_acknowledgement(
    role, read_number, change, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    team_path, roster_path = "/agent/team-setup/status", "/agent/actors"
    members = views[team_path]["members"]
    member = next(row for row in members if row["role"] == role)
    actor = next(row for row in views[roster_path] if row["role"] == role)
    other_contact = member["last_seen_at"]
    now = datetime.fromisoformat(other_contact)
    seen, newer, unverified = [(now - timedelta(seconds=seconds)).isoformat() for seconds in (5, 3, 1)]
    private = "private service runtime detail"
    member.update(last_seen_at=seen, actor_name=f"{role}-actor")
    actor.update(name=member["actor_name"], last_contact=unverified, detail=private)
    missing = change in {"missing", "missing_with_newer_roster"}
    blocker = "runtime_acknowledgement_stale"
    calls = []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        calls.append((request.method, path))
        if path == team_path and calls.count(("GET", team_path)) == read_number:
            if missing:
                members.remove(member)
                if change == "missing_with_newer_roster":
                    actor["last_seen_at"] = newer
            else:
                member.update(blocker_codes=[blocker], detail=private, corrective_action=private, last_contact=unverified)
                if change == "stale":
                    member.update(runtime_ready=False, acknowledgement_state="stale")
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    reason = "check_team_membership" if missing else "reconnect_runtime"
    action = "reconcile the registered actor's role and profile" if missing else "verify its current acknowledgement"
    expected_contact = newer if change == "missing_with_newer_roster" else seen
    if missing and read_number == 1:
        expected_contact = None
    assert (hold["action"], hold["task"], hold["owner"], hold["reason"], hold["last_contact"]) == (
        "hold", views["/tasks/31"]["id"], role, reason, expected_contact,
    )
    assert action in hold["corrective_action"]
    assert hold["blocker_codes"] == ([] if missing else [blocker]) and "role_details" not in hold
    hidden = (private, credential, SESSION_PREFIX, actor["name"], unverified, other_contact, seen, newer)
    assert all(value not in output.out + output.err for value in hidden if value != expected_contact)
    assert calls.count(("GET", team_path)) == calls.count(("GET", roster_path)) == read_number
    writes = [("POST", f"/agent/me/pm-harnesses/{scope.installation}/activate")]
    if read_number == 2:
        writes.append(("POST", "/agent/tasks/31/routing-preview"))
    assert [call for call in calls if call[0] != "GET"] == writes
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
    assert denied.value.owner == role
    expected_contact = None if blocker in {"actor_role_mismatch", "actor_profile_mismatch", "actor_not_active"} else (
        row["last_seen_at"]
    )
    assert denied.value.contact == expected_contact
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


@pytest.mark.parametrize("issue", ["stale", "missing_scope", "missing_status", "verdict_scope", "busy", "approval", "capacity", "quota", "binding",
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
    elif issue == "verdict_scope":
        workers[-1]["scopes"].remove("verification:write")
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
        if issue == "verdict_scope":
            assert denied.value.owner == "verifier" and denied.value.contact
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


@pytest.mark.parametrize("evidence", [
    "ambiguous_pm", "other_pm", "disabled_pm", "invalid_installation", "pending_team",
    "legacy_with_installation", "legacy_without_installation",
])
async def test_pm_reconnect_hold_rejects_unattributable_contact(evidence):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    team_path = "/agent/team-setup/status"
    team = views[team_path]
    pm = team["members"][0]
    installations = views["/agent/me/pm-harnesses"]["installations"]
    installation, = installations
    seen = datetime.fromisoformat(pm["last_seen_at"])
    team_contact, writer_contact, newer = [(seen - timedelta(seconds=i)).isoformat() for i in (3, 2, 1)]
    pm.update(runtime_ready=False, last_seen_at=team_contact)
    team["runtime_ready"] = False
    installation["last_seen_at"] = writer_contact
    if evidence == "ambiguous_pm":
        team["members"].append(dict(pm, role="worker", runtime_ready=True))
    elif evidence == "other_pm":
        pm.update(actor_id=18, primary_pm=True)
    elif evidence == "disabled_pm":
        pm["enabled"] = False
    elif evidence == "invalid_installation":
        installation["last_seen_at"] = {"time": newer}
        installations.append(dict(installation, id="2" * 32, last_seen_at=newer))
    elif evidence.startswith("legacy"):
        pm.update(pm_harness_sessions_required=False, last_seen_at=newer)
        if evidence == "legacy_without_installation":
            installation["last_seen_at"] = None
    else:
        earlier = add_earlier_leaf(views, 30)
        earlier["brief"]["routing"]["first_rung"] = None
        earlier["routing_check"]["issues"] = [dict(code="first_rung_missing", field="first_rung", severity="warning")]
    team_reads = 0

    def trace(request):
        nonlocal team_reads
        if request.url.path == f"/api{team_path}":
            team_reads += 1
            if evidence == "pending_team" and team_reads == 1:
                members = [dict(pm, last_seen_at=newer), *team["members"][1:]]
                return httpx.Response(200, json=dict(team, members=members))
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match="^reconnect_runtime$") as denied:
            await tick(writer)
    hold = denied.value
    expected_contact = {
        "pending_team": writer_contact, "invalid_installation": team_contact, "legacy_with_installation": writer_contact,
    }.get(evidence)
    assert (hold.task, hold.owner, hold.contact) == (31, "pm", expected_contact)
    assert team_reads == (2 if evidence == "pending_team" else 1)
    assert not dispatched


@pytest.mark.parametrize("case", ["verified", "pending", "ambiguous_first_pm", "ambiguous_then_ready_pm"])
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
    elif case == "ambiguous_then_ready_pm":
        views[f"/tasks/{later['id']}/approvals"]["waiting_on"] = [12]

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
                if case == "ambiguous_then_ready_pm":
                    actors[0]["scopes"].append("planning:read")
        if path == harness_path:
            writer_reads.append(installation["last_seen_at"])
        if request.method != "GET":
            writes.append(path)
        if path == "/agent/actors" and task_reads == ["/tasks/30"] and case.startswith("ambiguous"):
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
    expected_contact = {"verified": latest, "pending": first, "ambiguous_first_pm": latest}.get(case)
    held_task = later if case == "ambiguous_first_pm" else earlier
    assert (hold["action"], hold["task"], hold["owner"], hold["reason"], hold["last_contact"]) == (
        "hold", held_task["id"], "pm", "check_role_access", expected_contact,
    )
    assert hold["blocker_codes"] == [] and "required scopes" in hold["corrective_action"]
    hidden = (private, credential, SESSION_PREFIX, team_contact, first, latest)
    assert all(value not in output.out + output.err for value in hidden if value != expected_contact)
    assert task_reads == ["/tasks/30", "/tasks/31"]
    assert writer_reads == [team_contact, team_contact, first] + ([] if case == "pending" else [latest])
    assert writes == [f"{harness_path}/{scope.installation}/activate"]
    assert not dispatched


@pytest.mark.parametrize("evidence", ["observed", "unobserved", "unconfirmed", "ambiguous", "legacy"])
async def test_selected_worker_hold_refreshes_secondary_pm_contact(evidence, tmp_path, monkeypatch, capsys):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 30)
    harness_path, team_path = "/agent/me/pm-harnesses", "/agent/team-setup/status"
    installation, = views[harness_path]["installations"]
    ready = views[team_path]
    blocked = deepcopy(ready)
    pm, worker, _ = blocked["members"]
    private = "private service detail"
    seen = datetime.fromisoformat(pm["last_seen_at"]) - timedelta(seconds=30)
    team_contact, first, latest = [(seen + timedelta(seconds=i)).isoformat() for i in range(3)]
    ready["members"][0]["last_seen_at"] = team_contact
    worker_contact = worker["last_seen_at"]
    observed = evidence == "observed"
    pm_code = "runtime_stale" if observed else "runtime_unobserved"
    pm.update(runtime_ready=False, last_seen_at=team_contact if observed else None, blocker_codes=[pm_code, private])
    worker.update(runtime_ready=False, blocker_codes=["actor_scope_mismatch", private], corrective_action=private)
    blocked["runtime_ready"] = False
    installation["last_seen_at"] = first if observed else None
    views["/tasks/31/approvals"]["waiting_on"] = [12]
    if evidence == "ambiguous":
        blocked["members"].append(dict(pm, role="verifier", runtime_ready=True))
    if evidence == "legacy":
        legacy = (seen + timedelta(seconds=3)).isoformat()
        pm.update(pm_harness_sessions_required=False, last_seen_at=legacy)
    if evidence == "unconfirmed":
        later = views["/tasks/31"]
        later["brief"]["routing"]["first_rung"] = None
        later["routing_check"]["issues"] = [dict(code="first_rung_missing", field="first_rung", severity="warning")]
        ready["members"][0]["last_seen_at"] = latest
    paths = []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        paths.append((request.method, path))
        if path == "/tasks/30":
            views[team_path] = blocked
        elif path == "/tasks/31":
            views[team_path] = ready
            installation["last_seen_at"] = latest
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    assert (hold["action"], hold["task"], hold["owner"], hold["reason"], hold["last_contact"]) == (
        "hold", earlier["id"], "worker", "actor_scope_mismatch", worker_contact,
    )
    assert hold["blocker_codes"] == ["actor_scope_mismatch"]
    assert "required scopes" in hold["corrective_action"]
    details = hold["role_details"]
    assert details["worker"] == dict(last_contact=worker_contact, blocker_codes=hold["blocker_codes"],
                                     corrective_action=hold["corrective_action"])
    hidden = [private, credential, SESSION_PREFIX, team_contact, first]
    if evidence == "legacy":
        hidden.append(legacy)
    if evidence == "ambiguous":
        assert details.keys() == {"worker"}
        hidden.append(latest)
    else:
        assert details.keys() == {"worker", "pm"}
        expected_contact = None if evidence == "unconfirmed" else latest
        assert (details["pm"]["last_contact"], details["pm"]["blocker_codes"]) == (expected_contact, [pm_code])
        assert "Reconnect the role's runtime" in details["pm"]["corrective_action"]
    if evidence == "unconfirmed":
        hidden.append(latest)
    assert all(value not in output.out + output.err for value in hidden)
    last_path = "/agent/actors" if evidence == "unconfirmed" else "/tasks/31/approvals"
    assert paths.count(("GET", team_path)) == 2 and paths[-1] == ("GET", last_path)
    assert [path for method, path in paths if method == "POST"] == [f"{harness_path}/{scope.installation}/activate"]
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


@pytest.mark.parametrize("case,role,reason,code", [
    ("stale_verifier", "verifier", "reconnect_runtime", "runtime_stale"),
    ("uncoded_worker", "verifier", "reconnect_runtime", "runtime_stale"),
    ("stale_worker", "worker", "reconnect_runtime", "runtime_stale"),
    ("shared_model", "worker", "reconnect_runtime", "runtime_stale"),
    ("specific_issue", "worker", "verify_binding", "first_rung_not_assignee_model"),
    ("specific_eligibility", "verifier", "check_routing_eligibility", "reviewer_has_no_verifier"),
    ("earlier_hold", "worker", "actor_scope_mismatch", "actor_scope_mismatch"),
    ("unverified_pm", "pm", "reconnect_runtime", "runtime_stale"),
])
async def test_routing_diagnostics_preserve_actionable_team_holds(case, role, reason, code):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 30)
    later = views["/tasks/31"]
    eligible = add_earlier_leaf(views, 32) if case == "shared_model" else None
    if eligible is not None:
        views["/iterations/9/tasks"].remove(eligible)
    team_path = "/agent/team-setup/status"
    team = views[team_path]
    ready_route = deepcopy(later["brief"]["routing"])
    private = "private service detail"
    warning = dict(code="first_rung_missing", field="first_rung", severity="warning", message=private)
    for task in (earlier, later):
        task["brief"]["routing"]["first_rung"] = None
        task["routing_check"]["issues"] = [warning]
    if case == "specific_issue":
        later["brief"]["routing"] = deepcopy(ready_route)
        later["routing_check"].update(consistent=False, issues=[dict(warning, code=code, severity="conflict")])
    elif case in ("shared_model", "specific_eligibility"):
        route = later["brief"]["routing"] = deepcopy(ready_route)
        route["reviewer"]["catalog_key"] = route["first_rung"]["catalog_key"]
        issues = later["routing_check"]["issues"] = [dict(warning, code="reviewer_is_first_rung", field="reviewer")]
        if case == "shared_model":
            assert views["/projects/4"]["require_different_review_publisher"] is False
            worker_actor, verifier_actor = views["/agent/actors"][1:]
            verifier_actor["eligible_model_bindings"].append(dict(
                worker_actor["eligible_model_bindings"][0], id=48, is_default=False,
            ))
        else:
            issues.append(dict(warning, code=code, field="reviewer"))
    if case == "earlier_hold":
        earlier["brief"]["routing"] = deepcopy(ready_route)
        earlier["routing_check"]["issues"] = []

    stale_role = {"stale_worker": "worker", "shared_model": "worker", "specific_eligibility": "worker",
                  "unverified_pm": "pm"}.get(case, "verifier")
    blocked = deepcopy(team)
    blocked["runtime_ready"] = False
    stale = next(row for row in blocked["members"] if row["role"] == stale_role)
    stale.update(runtime_ready=False, blocker_codes=["runtime_stale", private], corrective_action=private,
                 last_seen_at="2024-01-01T00:00:00+00:00")
    if case == "uncoded_worker":
        blocked["members"][1]["runtime_ready"] = False
    live = next(row for row in team["members"] if row["role"] == stale_role)
    fresh_contact = live["last_seen_at"]
    live["last_seen_at"] = stale["last_seen_at"]
    earlier_blocked = deepcopy(team)
    earlier_blocked["runtime_ready"] = False
    worker = earlier_blocked["members"][1]
    worker.update(runtime_ready=False, blocker_codes=["actor_scope_mismatch", private])
    installation, = views["/agent/me/pm-harnesses"]["installations"]
    installation["last_seen_at"] = "2024-01-02T00:00:00+00:00"
    restored = False
    task_reads, assignment_attempts = [], []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        if path in {"/tasks/30", "/tasks/31", "/tasks/32"}:
            task_reads.append(path)
        if path == "/agent/assignments":
            assignment_attempts.append(request.method)
        if path == team_path and not restored:
            if task_reads[-1] == "/tasks/31":
                return httpx.Response(200, json=blocked)
            if case == "earlier_hold":
                return httpx.Response(200, json=earlier_blocked)
        if path == "/agent/actors" and case == "unverified_pm" and not restored and task_reads[-1] == "/tasks/31":
            return httpx.Response(200, json=views[path][1:])
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, credential), 0)
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await tick(writer)
        hold = denied.value
        expected_task = earlier if case == "earlier_hold" else later
        expected_contact = stale["last_seen_at"]
        if case in ("specific_issue", "earlier_hold"):
            expected_contact = worker["last_seen_at"]
        elif case == "specific_eligibility":
            expected_contact = team["members"][-1]["last_seen_at"]
        assert (hold.task, hold.owner, hold.contact, hold.codes) == (
            expected_task["id"], role, None if case == "unverified_pm" else expected_contact, [code],
        )
        guidance = {"verify_binding": "planned model binding", "actor_scope_mismatch": "required scopes",
                    "check_routing_eligibility": "active registered actor"}
        assert guidance.get(reason, "Reconnect the role's runtime") in hold.corrective_action
        assert all(value not in str(vars(hold)) for value in (
            private, credential, writer.session.credential, installation["last_seen_at"],
        ))
        assert task_reads == ["/tasks/30", "/tasks/31"]
        assert not assignment_attempts and not dispatched

        live["last_seen_at"] = fresh_contact
        if eligible is not None:
            views["/iterations/9/tasks"].append(eligible)
            assert (await tick(writer))["task"] == eligible["id"]
            assert task_reads == ["/tasks/30", "/tasks/31"] + ["/tasks/30", "/tasks/31", "/tasks/32"] * 2
        else:
            restored = True
            if case == "stale_verifier":
                with pytest.raises(Pause, match="^complete_role_routing$") as incomplete:
                    await tick(writer)
                assert incomplete.value.task == earlier["id"]
                assert not assignment_attempts and not dispatched
            earlier["brief"]["routing"]["first_rung"] = None
            earlier["routing_check"]["issues"] = [warning]
            later["brief"]["routing"] = ready_route
            later["routing_check"].update(consistent=True, issues=[])
            assert (await tick(writer))["task"] == later["id"]
    assert assignment_attempts == ["POST"]
    assert [command["task_id"] for command in dispatched] == [(eligible or later)["id"]]


@pytest.mark.parametrize("role", ["worker", "verifier"])
@pytest.mark.parametrize("identity", ["omitted", "registered_peer", "replacement", "disabled", "conflict", "ambiguous"])
async def test_routing_hold_attributes_unavailable_member_on_first_observation(role, identity):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    task = views["/tasks/31"]
    route = task["brief"]["routing"]
    if role == "verifier":
        route["first_rung"] = None
        issue = dict(code="first_rung_missing", field="first_rung")
    else:
        # Use the known reviewer for routing contact diagnostics while the worker is absent.
        route["reviewer"]["catalog_key"] = route["first_rung"]["catalog_key"]
        issue = dict(code="reviewer_is_first_rung", field="reviewer")
        worker, verifier = views["/agent/actors"][1:]
        verifier["eligible_model_bindings"].append(dict(worker["eligible_model_bindings"][0], id=48, is_default=False))
    private = "private service detail"
    task["routing_check"]["issues"] = [dict(issue, severity="warning", message=private)]
    team = views["/agent/team-setup/status"]
    team["runtime_ready"] = False
    member = next(row for row in team["members"] if row["role"] == role)
    roster = views["/agent/actors"]
    actor = next(row for row in roster if row["role"] == role)
    contact = "2024-01-02T03:04:05+00:00"
    member.update(configured=True, enabled=True, actor_name="private-member-name", runtime_ready=False,
                  blocker_codes=["runtime_stale", private], last_seen_at=contact, corrective_action=private)
    roster.remove(actor)
    if identity == "registered_peer":
        roster.append(dict(actor, id=18, profile_id=28))
        team["members"].append(dict(member, actor_id=18, actor_name="other-member", profile_key="other-profile",
                                    runtime_ready=True, blocker_codes=[], last_seen_at=None))
    elif identity == "replacement":
        roster.append(dict(actor, id=18, name="replacement-member"))
    elif identity == "disabled":
        roster.append(dict(actor, enabled=False))
    elif identity == "conflict":
        roster.append(dict(actor, role="pm"))
    elif identity == "ambiguous":
        team["members"].append(dict(member, actor_id=18, actor_name="other-member", profile_key="other-profile"))

    calls = []

    def trace(request):
        calls.append((request.method, request.url.path.removeprefix("/api")))
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, credential), 0)
        with pytest.raises(Pause, match="^reconnect_runtime$") as denied:
            await tick(writer)
    hold = denied.value
    verified = identity in ("omitted", "registered_peer")
    assert (hold.task, hold.owner, hold.contact, hold.codes) == (
        task["id"], role, contact if verified else None, ["runtime_stale"],
    )
    assert "Reconnect the role's runtime" in hold.corrective_action
    assert not hold.role_details
    hidden = [private, member["actor_name"], credential, writer.session.credential]
    if not verified:
        hidden.append(contact)
    assert all(value not in str(vars(hold)) for value in hidden)
    assert calls[-2:] == [("GET", "/agent/team-setup/status"), ("GET", "/agent/actors")]
    assert ("POST", "/agent/assignments") not in calls and not dispatched


@pytest.mark.parametrize("failure, blocked_roles", [
    (503, ("verifier",)), (503, ()), (401, ("verifier",)), (403, ("verifier",)),
    ("timeout", ("verifier",)), (503, ("worker", "verifier")), ("timeout", ("worker", "verifier")),
])
async def test_routing_roster_failure_preserves_team_hold_or_terminal_read(failure, blocked_roles):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    first = add_earlier_leaf(views, 30)
    second = views["/tasks/31"]
    saved_route = deepcopy(second["brief"]["routing"])
    private = "private roster response"
    for task in (first, second):
        task["brief"]["routing"]["first_rung"] = None
        task["routing_check"]["issues"] = [dict(code="first_rung_missing", field="first_rung", severity="warning")]
    if failure != 503:
        later = add_earlier_leaf(views, 32)
        later["priority"] += 1
        later["brief"]["routing"] = deepcopy(saved_route)
        later["routing_check"]["issues"] = []
    team_path = "/agent/team-setup/status"
    team = views[team_path]
    pm, worker, verifier = team["members"]
    now = datetime.fromisoformat(pm["last_seen_at"])
    contact = verifier["last_seen_at"] = (now - timedelta(seconds=scope.freshness - 1)).isoformat()
    blocked = deepcopy(team)
    blocked["runtime_ready"] = False
    team_details = {
        "worker": (worker["last_seen_at"], "actor_scope_mismatch", "required scopes"),
        "verifier": (contact, "runtime_stale", "Reconnect the role's runtime"),
    }
    for row in blocked["members"]:
        if row["role"] in blocked_roles:
            row.update(runtime_ready=False, blocker_codes=[team_details[row["role"]][1], private])
    unverified = (now + timedelta(seconds=1)).isoformat()
    recovered = False
    calls, task_reads = [], []

    def trace(request):
        nonlocal now
        path = request.url.path.removeprefix("/api")
        calls.append((request.method, path))
        if path in ("/tasks/30", "/tasks/31", "/tasks/32"):
            task_reads.append(path)
        if not recovered and task_reads[-1:] == ["/tasks/31"]:
            if path == team_path and blocked_roles:
                now += timedelta(seconds=2)
                return httpx.Response(200, json=blocked)
            if path == "/agent/actors":
                if failure == "timeout":
                    raise httpx.ReadTimeout(private, request=request)
                return httpx.Response(failure, json=dict(detail=private, last_contact=unverified, corrective_action=private))
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, credential), 0)
        if failure == 503:
            reason = {0: "complete_role_routing", 1: "reconnect_runtime", 2: "actor_scope_mismatch"}[len(blocked_roles)]
        else:
            reason = "retry_read" if failure == "timeout" else "check_access"
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await tick(writer, clock=lambda: now)
        hold = denied.value
        if failure == 503 and blocked_roles:
            primary = blocked_roles[0]
            seen, code, action = team_details[primary]
            assert (hold.task, hold.owner, hold.contact, hold.codes) == (31, primary, seen, [code])
            assert action in hold.corrective_action
        elif failure == 503:
            assert (hold.task, hold.owner, hold.codes) == (30, "worker", ["first_rung_missing"])
        elif failure in (401, 403):
            assert (hold.task, hold.owner, hold.contact, hold.codes) == (31, "pm", pm["last_seen_at"], [])
            assert "PM session, planning permission and project access" in hold.corrective_action
        else:
            assert (hold.task, hold.owner, hold.contact, hold.codes) == (31, "runtime", None, [])
            assert "retry the routing diagnostic read on a new poll" in hold.corrective_action
        expected_roles = set(blocked_roles) if failure == "timeout" or failure == 503 and len(blocked_roles) > 1 else set()
        assert hold.role_details.keys() == expected_roles
        for role in expected_roles:
            seen, code, action = team_details[role]
            detail = hold.role_details[role]
            assert (detail["last_contact"], detail["blocker_codes"]) == (seen, [code])
            assert action in detail["corrective_action"]
        assert all(value not in str(vars(hold)) for value in (private, unverified, credential, writer.session.credential))
        assert task_reads == ["/tasks/30", "/tasks/31"]
        assert calls[-2:] == [("GET", team_path), ("GET", "/agent/actors")]
        assert ("POST", "/agent/assignments") not in calls and not dispatched

        recovered = True
        verifier["last_seen_at"] = now.isoformat()
        second["brief"]["routing"] = saved_route
        second["routing_check"]["issues"] = []
        assert (await tick(writer, clock=lambda: now))["task"] == second["id"]
    assert calls.count(("POST", "/agent/assignments")) == 1
    assert [command["task_id"] for command in dispatched] == [second["id"]]


@pytest.mark.parametrize("routing_role, code, field, reason, action", [
    ("worker", "first_rung_not_assignee_model", "first_rung", "verify_binding", "planned model binding"),
    ("verifier", "reviewer_profile_lacks_model", "reviewer", "check_routing_eligibility", "active registered actor"),
])
@pytest.mark.parametrize("roster_result", ["success", "mixed", "omitted", "ambiguous", 404, 503, 401, 403, "timeout"])
async def test_specific_routing_hold_preserves_independent_team_blockers(
    routing_role, code, field, reason, action, roster_result,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    first = add_earlier_leaf(views, 30)
    candidate = views["/tasks/31"]
    first["brief"]["routing"]["first_rung"] = None
    first["routing_check"]["issues"] = [dict(code="first_rung_missing", field="first_rung", severity="warning")]
    private = "private service detail"
    candidate["brief"]["routing"][field]["catalog_key"] = "incompatible-model"
    candidate["routing_check"].update(consistent=False, issues=[
        dict(code=code, field=field, severity="conflict", message=private),
    ])
    if roster_result in {401, 403, "timeout"}:
        later = add_earlier_leaf(views, 32)
        later["priority"] += 1
        later["brief"]["routing"][field]["catalog_key"] = routing_role
        later["routing_check"].update(consistent=True, issues=[])

    team_path = "/agent/team-setup/status"
    team = views[team_path]
    blocked = deepcopy(team)
    blocked["runtime_ready"] = False
    other_role = "verifier" if routing_role == "worker" else "worker"
    other_code, other_field, other_action = (
        ("reviewer_profile_lacks_model", "reviewer", "active registered actor") if other_role == "verifier"
        else ("first_rung_not_assignee_model", "first_rung", "planned model binding")
    )
    if roster_result == "mixed":
        candidate["brief"]["routing"][other_field]["catalog_key"] = "another-incompatible-model"
        candidate["routing_check"]["issues"].append(dict(code=other_code, field=other_field, severity="conflict"))
    other_actor = next(row for row in views["/agent/actors"] if row["role"] == other_role)
    primary = next(row for row in team["members"] if row["role"] == routing_role)
    pm = next(row for row in team["members"] if row["role"] == "pm")
    now = datetime.fromisoformat(pm["last_seen_at"])
    stale = now - timedelta(seconds=scope.freshness + 2)
    next(row for row in team["members"] if row["role"] == other_role)["last_seen_at"] = stale.isoformat()
    contact = (stale + timedelta(seconds=1)).isoformat()
    next(row for row in blocked["members"] if row["role"] == other_role).update(
        runtime_ready=False, blocker_codes=["runtime_stale", private], last_seen_at=contact, corrective_action=private,
    )
    unverified = (now - timedelta(seconds=1)).isoformat()
    task_reads, calls = [], []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        calls.append((request.method, path))
        if path in {"/tasks/30", "/tasks/31", "/tasks/32"}:
            task_reads.append(path)
        if task_reads[-1:] == ["/tasks/31"]:
            if path == team_path:
                return httpx.Response(200, json=blocked)
            if path == "/agent/actors":
                if roster_result == "timeout":
                    raise httpx.ReadTimeout(private, request=request)
                if isinstance(roster_result, int):
                    return httpx.Response(roster_result, json=dict(last_contact=unverified, detail=private))
                if roster_result == "omitted":
                    return httpx.Response(200, json=[actor for actor in views[path] if actor is not other_actor])
                if roster_result == "ambiguous":
                    duplicate = dict(other_actor, id=18, last_seen_at=unverified)
                    return httpx.Response(200, json=[*views[path], duplicate])
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, credential), 0)
        expected = {401: "check_access", 403: "check_access", "timeout": "retry_read"}.get(roster_result, reason)
        with pytest.raises(Pause, match=f"^{expected}$") as denied:
            await tick(writer, clock=lambda: now)
    hold = denied.value
    assert hold.task == candidate["id"]
    if roster_result in {401, 403}:
        assert (hold.owner, hold.contact, hold.codes) == ("pm", pm["last_seen_at"], [])
        assert "PM session, planning permission and project access" in hold.corrective_action
        assert not hold.role_details
    else:
        if roster_result == "timeout":
            assert (hold.owner, hold.contact, hold.codes) == ("runtime", None, [])
            assert "retry the routing diagnostic read" in hold.corrective_action
            assert hold.role_details.keys() == {routing_role, other_role}
            detail = hold.role_details[routing_role]
            assert (detail["last_contact"], detail["blocker_codes"]) == (primary["last_seen_at"], [code])
            assert action in detail["corrective_action"]
        else:
            assert (hold.owner, hold.contact, hold.codes) == (routing_role, primary["last_seen_at"], [code])
            assert action in hold.corrective_action
            expected_roles = {"ambiguous": set(), "mixed": {routing_role, other_role}}.get(roster_result, {other_role})
            assert hold.role_details.keys() == expected_roles
        if roster_result != "ambiguous":
            detail = hold.role_details[other_role]
            expected_codes = ["runtime_stale"]
            if roster_result == "mixed":
                expected_codes.append(other_code)
                assert other_action in detail["corrective_action"]
            assert (detail["last_contact"], detail["blocker_codes"]) == (contact, sorted(expected_codes))
            assert "Reconnect the role's runtime" in detail["corrective_action"]
    assert all(value not in str(vars(hold)) for value in (private, unverified, credential, writer.session.credential))
    assert task_reads == ["/tasks/30", "/tasks/31"]
    assert calls[-2:] == [("GET", team_path), ("GET", "/agent/actors")]
    assert ("POST", "/agent/assignments") not in calls and not dispatched


@pytest.mark.parametrize("missing_role, field, code, reason", [
    ("verifier", "first_rung", "first_rung_not_assignee_model", "verify_binding"),
    ("worker", "reviewer", "reviewer_profile_lacks_model", "check_routing_eligibility"),
])
@pytest.mark.parametrize("registration", ["missing", "ambiguous", "configured"])
async def test_specific_routing_hold_retains_contactless_registration_blocker(missing_role, field, code, reason, registration):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    task = views["/tasks/31"]
    private = "private registration diagnostic"
    task["routing_check"].update(consistent=False, issues=[dict(code=code, field=field, severity="conflict", message=private)])
    task["brief"]["routing"][field]["catalog_key"] = "other-catalog-entry"
    team = views["/agent/team-setup/status"]
    missing = next(row for row in team["members"] if row["role"] == missing_role)
    planned = next(row for row in team["members"] if row["role"] not in ("pm", missing_role))
    roster = views["/agent/actors"]
    if missing_role == "worker":
        reviewer = next(actor for actor in roster if actor["role"] == "verifier")
        roster.append(dict(reviewer, id=18, profile_id=28, eligible_model_bindings=[
            dict(reviewer["eligible_model_bindings"][0], id=48, model_catalog_key="other-catalog-entry"),
        ]))
    now = datetime.fromisoformat(planned["last_seen_at"])
    unverified = (now - timedelta(seconds=3)).isoformat()
    if registration != "configured":
        team["runtime_ready"] = False
        missing.update(configured=False, actor_id=None, last_seen_at=None, runtime_ready=False,
                       blocker_codes=["member_not_configured", private], corrective_action=private)
        next(actor for actor in roster if actor["role"] == missing_role)["last_seen_at"] = unverified
    if registration == "ambiguous":
        team["members"].append(dict(missing, profile_key="second-required-profile", last_seen_at=unverified))
    calls = []

    def trace(request):
        calls.append((request.method, request.url.path.removeprefix("/api")))
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, credential), 0)
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await tick(writer, clock=lambda: now)
    hold = denied.value
    assert (hold.task, hold.owner, hold.contact, hold.codes) == (31, planned["role"], planned["last_seen_at"], [code])
    if registration == "missing":
        assert hold.role_details.keys() == {missing_role}
        detail = hold.role_details[missing_role]
        assert (detail["last_contact"], detail["blocker_codes"]) == (None, ["member_not_configured"])
        assert "one registered actor for this role" in detail["corrective_action"]
    else:
        assert not hold.role_details
    assert all(value not in str(vars(hold)) for value in (private, unverified, credential, writer.session.credential))
    assert calls[-2:] == [("GET", "/agent/team-setup/status"), ("GET", "/agent/actors")]
    assert ("POST", "/agent/assignments") not in calls and not dispatched


@pytest.mark.parametrize("role", ["worker", "verifier"])
@pytest.mark.parametrize("placement, outcome", [
    ("primary", "success"), ("primary", "same_actor"), ("primary", "ambiguous_team"),
    ("primary", "ambiguous_roster"), ("primary", "no_peer_contact"), ("primary", "later_leaf"),
    ("primary", 503), ("primary", 401), ("primary", 403), ("primary", "timeout"), ("primary", "no_plan_contact"),
    ("mixed_primary", "success"), ("mixed_primary", "timeout"),
    ("secondary", "success"), ("secondary", 403), ("secondary", "profile_denied"),
    ("team_primary", "success"), ("team_secondary", "timeout"),
])
async def test_routing_hold_preserves_distinct_same_role_diagnostics(role, placement, outcome, tmp_path, monkeypatch, capsys):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 30)
    earlier["brief"]["routing"]["first_rung"] = None
    earlier["routing_check"]["issues"] = [dict(code="first_rung_missing", field="first_rung", severity="warning")]
    candidate = views["/tasks/31"]
    terminal = outcome in (401, 403, "timeout", "profile_denied", "no_plan_contact")
    if terminal or outcome == "later_leaf":
        later = add_earlier_leaf(views, 32)
        later["priority"] += 1
        if outcome == "later_leaf":
            later["brief"]["routing"]["first_rung"] = None
            later["routing_check"]["issues"] = earlier["routing_check"]["issues"]

    private = "private service detail"
    other_role = "verifier" if role == "worker" else "worker"
    issues = {
        "worker": dict(code="first_rung_not_assignee_model", field="first_rung", severity="conflict"),
        "verifier": dict(code="reviewer_profile_lacks_model", field="reviewer", severity="warning"),
    }
    order = {
        "mixed_primary": (role, other_role), "secondary": (other_role, role), "team_secondary": (other_role, role),
    }.get(placement, (role,))
    if placement.startswith("team_"):
        for issue in issues.values():
            issue.update(code="catalog_entry_unavailable", severity="warning")
    for label in order:
        issue = issues[label]
        candidate["brief"]["routing"][issue["field"]]["catalog_key"] = f"unavailable-{label}-model"
        issue["message"] = private
    candidate["routing_check"].update(consistent=False, issues=[issues[label] for label in order])

    team_path = "/agent/team-setup/status"
    initial = views[team_path]
    roster = views["/agent/actors"]
    planned_row = next(row for row in initial["members"] if row["role"] == role)
    planned_actor = next(actor for actor in roster if actor["role"] == role)
    other_actor = next(actor for actor in roster if actor["role"] == other_role)
    now = datetime.fromisoformat(initial["members"][0]["last_seen_at"])
    old_plan, plan_seen, latest_plan, unverified = (
        (now - timedelta(seconds=seconds)).isoformat() for seconds in (10, 9, 8, 4)
    )
    old_peer, peer_seen, latest_peer = (
        (now - timedelta(seconds=scope.freshness + offset)).isoformat() for offset in (9, 8, -1)
    )
    if outcome == "same_actor":
        old_plan, plan_seen = (
            (now - timedelta(seconds=scope.freshness + offset)).isoformat() for offset in (3, 2)
        )
    planned_row["last_seen_at"] = None if outcome == "no_plan_contact" else old_plan
    peer_key = "private-peer-profile"
    peer_id = 18
    peer_actor = dict(planned_actor, id=peer_id, profile_id=28, name="private peer name", eligible_model_bindings=[
        dict(binding, id=peer_id + 30) for binding in planned_actor["eligible_model_bindings"]
    ])
    roster.append(peer_actor)
    initial["members"].append(dict(planned_row, actor_id=peer_id, profile_key=peer_key,
                                   configured=True, enabled=True,
                                   last_seen_at=None if outcome == "no_peer_contact" else old_peer))
    blocked = deepcopy(initial)
    blocked["runtime_ready"] = False
    planned, peer = (next(row for row in blocked["members"] if row["actor_id"] == actor_id)
                     for actor_id in (planned_actor["id"], peer_id))
    planned["last_seen_at"] = None if outcome == "no_plan_contact" else plan_seen
    peer["last_seen_at"] = None if outcome == "no_peer_contact" else peer_seen
    stale = planned if outcome == "same_actor" else peer
    stale.update(runtime_ready=False, blocker_codes=["runtime_stale", private], corrective_action=private)
    if outcome == "ambiguous_team":
        blocked["members"].append(dict(peer, actor_id=19, profile_key="second-peer-profile"))
    if outcome == "profile_denied":
        blocked["members"] = [row for row in blocked["members"] if row["role"] != other_role]
    newer = deepcopy(initial)
    for row in newer["members"]:
        if row["actor_id"] == planned_actor["id"]:
            row["last_seen_at"] = latest_plan
        elif row["actor_id"] == peer_id:
            row["last_seen_at"] = latest_peer

    task_reads, assignment_attempts, reads = [], [], []
    profile_path = f"/team-member-profiles/{other_actor['profile_id']}"

    def trace(request):
        path = request.url.path.removeprefix("/api")
        if path in {"/tasks/30", "/tasks/31", "/tasks/32"}:
            task_reads.append(path)
        if path == "/agent/assignments":
            assignment_attempts.append(request.method)
        if path in (team_path, "/agent/actors", profile_path):
            reads.append((task_reads[-1], path))
        if task_reads[-1:] == ["/tasks/32"] and path == team_path:
            return httpx.Response(200, json=newer)
        if task_reads[-1:] == ["/tasks/31"]:
            if path == team_path:
                return httpx.Response(200, json=blocked)
            if path == "/agent/actors":
                if outcome == "timeout":
                    raise httpx.ReadTimeout(private, request=request)
                if isinstance(outcome, int) or outcome == "no_plan_contact":
                    status = 403 if outcome == "no_plan_contact" else outcome
                    return httpx.Response(status, json=dict(last_contact=unverified, detail=private))
                if outcome == "ambiguous_roster":
                    return httpx.Response(200, json=[*roster, dict(peer_actor, id=19, last_seen_at=unverified)])
                if outcome == "profile_denied":
                    return httpx.Response(200, json=[actor for actor in roster if actor is not other_actor])
            if path == profile_path and outcome == "profile_denied":
                return httpx.Response(403, json=dict(last_seen_at=unverified, corrective_action=private))
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = outcome not in (401, 403, "no_plan_contact", "profile_denied")

    async def unexpected_retry(_):
        pytest.fail("The coordinator must stop after an access denial.")

    monkeypatch.setattr(asyncio, "sleep", unexpected_retry)
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))
    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    assert (hold["action"], hold["task"]) == ("hold", candidate["id"])
    details = hold.get("role_details", {})
    routing_reason = "verify_binding" if role == "worker" else "check_routing_eligibility"
    plan_action = "planned model binding" if role == "worker" else "active registered actor"
    expected_plan = {"later_leaf": latest_plan, "no_plan_contact": None}.get(outcome, plan_seen)
    expected_peer = {"later_leaf": latest_peer, "no_peer_contact": None}.get(outcome, peer_seen)

    if outcome in (401, 403, "no_plan_contact"):
        assert (hold["reason"], hold["owner"], hold["blocker_codes"]) == ("check_access", "pm", [])
        assert "PM session, planning permission and project access" in hold["corrective_action"]
    elif outcome == "timeout":
        assert (hold["reason"], hold["owner"], hold["last_contact"]) == ("retry_read", "runtime", None)
    elif outcome == "profile_denied":
        assert (hold["reason"], hold["owner"], hold["last_contact"]) == ("check_access", other_role, None)
        assert "verify the PM session can read the planned profile" in hold["corrective_action"]
    elif placement == "team_primary":
        assert (hold["owner"], hold["reason"], hold["last_contact"]) == (role, "reconnect_runtime", expected_peer)
    elif placement == "secondary":
        assert (hold["owner"], hold["blocker_codes"]) == (other_role, [issues[other_role]["code"]])
    else:
        assert (hold["owner"], hold["reason"]) == (role, routing_reason)

    if placement == "team_secondary":
        runtime = details[role]
        planning = runtime["routing_detail"]
    elif placement == "team_primary":
        runtime, planning = hold, hold["routing_summary"]
    elif placement in ("mixed_primary", "secondary"):
        planning = details[role]
        runtime = planning["runtime_detail"]
    else:
        planning = hold["routing_summary"] if terminal else hold
        runtime = details.get(role)
    assert (planning["last_contact"], planning["blocker_codes"]) == (expected_plan, [issues[role]["code"]])
    assert ("routing model" if placement.startswith("team_") else plan_action) in planning["corrective_action"]
    if outcome in ("same_actor", "ambiguous_team", "ambiguous_roster"):
        assert runtime is None and peer_seen not in output.out
    else:
        assert (runtime["last_contact"], runtime["blocker_codes"]) == (expected_peer, ["runtime_stale"])
        assert "Reconnect the role's runtime" in runtime["corrective_action"]
        assert "runtime_stale" not in planning["blocker_codes"]
    assert all(value not in output.out + output.err for value in (
        private, peer_key, peer_actor["name"], credential, SESSION_PREFIX, old_plan, old_peer, unverified,
    ))
    assert task_reads == ["/tasks/30", "/tasks/31"] + (["/tasks/32"] if outcome == "later_leaf" else [])
    expected_reads = [(task, path) for task in task_reads for path in (team_path, "/agent/actors")]
    if outcome == "profile_denied":
        expected_reads.append(("/tasks/31", profile_path))
    assert reads == expected_reads
    assert not assignment_attempts and not dispatched


@pytest.mark.parametrize("peer_role", ["worker", "verifier"])
@pytest.mark.parametrize("outcome", ["verified", "ambiguous_team", "ambiguous_roster", "eligible_later"])
async def test_runtime_companion_contact_breaks_routing_hold_ties(peer_role, outcome, tmp_path, monkeypatch, capsys):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 30)
    candidate = views["/tasks/31"]
    if outcome == "eligible_later":
        later = add_earlier_leaf(views, 32)
        later["priority"] += 1
    private = "private routing and team diagnostic"
    earlier["brief"]["routing"]["reviewer"].update(profile_id=None, catalog_key="no-verifier-model")
    earlier["routing_check"].update(consistent=False, issues=[
        dict(code="reviewer_has_no_verifier", field="reviewer", severity="warning", message=private),
    ])
    route = candidate["brief"]["routing"]
    if peer_role == "worker":
        route["first_rung"] = None
        route["reviewer"]["profile_id"] = 29
        owner, blocker, field = "verifier", "reviewer_profile_lacks_model", "reviewer"
        planning, planning_field = "first_rung_missing", "first_rung"
    else:
        route["first_rung"]["catalog_key"] = route["reviewer"]["catalog_key"]
        candidate["routing_check"]["assignee_profile_id"] = 29
        owner, blocker, field = "worker", "assignee_models_unknown", "assignee"
        planning, planning_field = "reviewer_is_first_rung", "reviewer"
    candidate["routing_check"].update(consistent=False, issues=[
        dict(code=planning, field=planning_field, severity="warning", message=private),
        dict(code=blocker, field=field, severity="warning", message=private),
    ])

    team_path = "/agent/team-setup/status"
    team = views[team_path]
    planned = next(row for row in team["members"] if row["role"] == peer_role)
    now = datetime.fromisoformat(team["members"][0]["last_seen_at"])
    plan_seen = planned["last_seen_at"] = (now - timedelta(seconds=2)).isoformat()
    runtime_seen = (now - timedelta(seconds=scope.freshness + 2)).isoformat()
    unverified = (now - timedelta(seconds=3)).isoformat()
    peer_key = "private peer profile key"
    peer = dict(planned, actor_id=18, profile_key=peer_key, last_seen_at=runtime_seen,
                runtime_ready=False, blocker_codes=["runtime_stale", private], corrective_action=private)
    blocked = dict(team, runtime_ready=False, members=[*team["members"], peer])
    roster = views["/agent/actors"]
    actor = next(row for row in roster if row["role"] == peer_role)
    peer_actor = dict(actor, id=18, profile_id=28, last_seen_at=runtime_seen,
                      eligible_model_bindings=[dict(binding, id=48) for binding in actor["eligible_model_bindings"]])
    team["members"].append(dict(peer, runtime_ready=True, last_seen_at=now.isoformat(), blocker_codes=[]))
    ready_peer_actor = dict(peer_actor, last_seen_at=now.isoformat())
    if outcome == "ambiguous_team":
        blocked["members"].append(dict(peer, actor_id=19, profile_key="second-peer-profile", last_seen_at=unverified))

    task_reads, assignment_attempts = [], []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        if path in {"/tasks/30", "/tasks/31", "/tasks/32"}:
            task_reads.append(path)
        if path == "/agent/assignments":
            assignment_attempts.append(request.method)
        if task_reads[-1:] == ["/tasks/31"]:
            if path == team_path:
                return httpx.Response(200, json=blocked)
            if path == "/agent/actors":
                peers = [peer_actor]
                if outcome == "ambiguous_roster":
                    peers.append(dict(peer_actor, id=19, last_seen_at=unverified))
                return httpx.Response(200, json=[*roster, *peers])
            if path == "/team-member-profiles/29":
                return httpx.Response(200, json=dict(id=29, seed_key="unmatched-profile", last_seen_at=unverified))
        if path == "/agent/actors":
            return httpx.Response(200, json=[*roster, ready_peer_actor])
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))
    assert await host(args) == (0 if outcome == "eligible_later" else 2)
    output = capsys.readouterr()
    result = json.loads(output.out)
    assert all(value not in output.out + output.err for value in (private, credential, SESSION_PREFIX, unverified, peer_key))
    if outcome == "eligible_later":
        assert (result["action"], result["task"]) == ("assigned", 32)
        assert task_reads == ["/tasks/30", "/tasks/31", "/tasks/32"] * 2
        assert assignment_attempts == ["POST"] and [command["task_id"] for command in dispatched] == [32]
    else:
        assert (result["action"], result["reason"], result["last_contact"]) == ("hold", "check_routing_eligibility", None)
        assert task_reads == ["/tasks/30", "/tasks/31"] and not assignment_attempts and not dispatched
        if outcome == "verified":
            assert (result["task"], result["owner"], result["blocker_codes"]) == (31, owner, [blocker])
            assert result["role_details"].keys() == {peer_role}
            detail = result["role_details"][peer_role]
            assert (detail["last_contact"], detail["blocker_codes"]) == (plan_seen, [planning])
            runtime = detail["runtime_detail"]
            assert (runtime["last_contact"], runtime["blocker_codes"]) == (runtime_seen, ["runtime_stale"])
            assert "Reconnect the role's runtime" in runtime["corrective_action"]
        else:
            assert (result["task"], result["owner"], result["blocker_codes"]) == (30, "verifier", ["reviewer_has_no_verifier"])
            assert "role_details" not in result and plan_seen not in output.out and runtime_seen not in output.out


@pytest.mark.parametrize("role, field, code, reason", [
    ("worker", "first_rung", "first_rung_not_assignee_model", "verify_binding"),
    ("verifier", "reviewer", "reviewer_has_no_verifier", "check_routing_eligibility"),
])
@pytest.mark.parametrize("blocked_roles", [("worker",), ("verifier",), ("pm",), ("worker", "verifier")])
@pytest.mark.parametrize("failure", [503, "timeout", "ambiguous_team", "disabled_member", 403])
async def test_cold_routing_hold_ranks_attributable_team_blockers(role, field, code, reason, blocked_roles, failure):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    first = add_earlier_leaf(views, 30)
    candidate = views["/tasks/31"]
    later = add_earlier_leaf(views, 32)
    later["priority"] += 1
    issue = dict(code="reviewer_has_no_verifier", field="reviewer", severity="warning")
    first["brief"]["routing"]["reviewer"].update(profile_id=None, catalog_key="no-verifier-model")
    first["routing_check"]["issues"] = [issue]
    private = "private service response"
    candidate["brief"]["routing"][field]["catalog_key"] = "incompatible-model"
    severity = "conflict" if role == "worker" else "warning"
    candidate["routing_check"].update(consistent=severity == "warning", issues=[
        dict(code=code, field=field, severity=severity, message=private),
    ])
    team_path = "/agent/team-setup/status"
    blocked = deepcopy(views[team_path])
    pm, worker, verifier = blocked["members"]
    now = datetime.fromisoformat(pm["last_seen_at"])
    denial_contact = (now - timedelta(seconds=1)).isoformat()
    blocked_contacts = {}
    blocked["runtime_ready"] = False
    for row, seconds in ((pm, 4), (worker, 3), (verifier, 2)):
        member_role = row["role"]
        if member_role in blocked_roles:
            contact = (now - timedelta(seconds=scope.freshness + seconds)).isoformat()
            blocked_contacts[member_role] = contact
            row.update(runtime_ready=False, configured=True, enabled=failure != "disabled_member",
                       blocker_codes=["runtime_stale", private], last_seen_at=contact, corrective_action=private)
            if failure == "ambiguous_team":
                blocked["members"].append(dict(row, actor_id=row["actor_id"] + 10, primary_pm=True,
                                               profile_key=f"other-{member_role}"))
        else:
            row["last_seen_at"] = (now - timedelta(seconds=seconds)).isoformat()

    reads, writes = [], []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        if path in {"/tasks/30", "/tasks/31", "/tasks/32"}:
            reads.append(path)
        if path == "/agent/assignments":
            writes.append(request.method)
        if reads[-1:] == ["/tasks/31"]:
            if path == team_path:
                return httpx.Response(200, json=blocked)
            if path == "/agent/actors":
                if failure == "timeout":
                    raise httpx.ReadTimeout(private, request=request)
                return httpx.Response(403 if failure == 403 else 503,
                                      json=dict(detail=private, last_contact=denial_contact))
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        leaves = views[f"/iterations/{scope.iteration}/tasks"]
        leaves.remove(later)
        attributable = failure in (503, "timeout")
        expected_reason = {503: reason, "timeout": "retry_read", 403: "check_access"}.get(
            failure, "check_routing_eligibility",
        )
        with pytest.raises(Pause, match=f"^{expected_reason}$") as denied:
            await tick(writer, clock=lambda: now)
        hold = denied.value
        assert hold.task == (31 if attributable or failure == 403 else 30)
        expected_contact = pm["last_seen_at"] if failure == 403 else None
        assert hold.contact == expected_contact
        if attributable:
            expected_roles = set(blocked_roles) | ({role} if failure == "timeout" else set())
            assert hold.role_details.keys() == expected_roles
            for blocked_role in blocked_roles:
                detail = hold.role_details[blocked_role]
                assert (detail["last_contact"], detail["blocker_codes"]) == (
                    blocked_contacts[blocked_role], ["runtime_stale"],
                )
                assert "Reconnect the role's runtime" in detail["corrective_action"]
            if failure == "timeout":
                assert (hold.owner, hold.codes) == ("runtime", [])
                assert "retry the routing diagnostic read" in hold.corrective_action
                planning = hold.routing_summary if role in blocked_roles else hold.role_details[role]
                assert (planning["last_contact"], planning["blocker_codes"]) == (None, [code])
                assert planning["corrective_action"]
            else:
                assert (hold.owner, hold.codes) == (role, [code])
                assert hold.corrective_action
        else:
            assert not hold.role_details and hold.routing_summary is None
            assert hold.owner == ("pm" if failure == 403 else "verifier")
        if failure == 403:
            assert hold.codes == []
            assert "PM session, planning permission and project access" in hold.corrective_action
        assert all(value not in str(vars(hold)) for value in (private, denial_contact))
        assert reads == ["/tasks/30", "/tasks/31"] and not writes and not dispatched

        leaves.append(later)
        reads.clear()
        if failure in ("timeout", 403):
            with pytest.raises(Pause, match=f"^{expected_reason}$") as denied:
                await tick(writer, clock=lambda: now)
            assert denied.value.contact == expected_contact
            assert reads == ["/tasks/30", "/tasks/31"] and not writes and not dispatched
        else:
            assert (await tick(writer, clock=lambda: now))["task"] == later["id"]
            assert reads == ["/tasks/30", "/tasks/31", "/tasks/32"] * 2
            assert writes == ["POST"]
            assert [command["task_id"] for command in dispatched] == [later["id"]]


@pytest.mark.parametrize("read, failure, issues, unmatched", [
    ("roster", 503, "binding", False),
    ("roster", 503, "eligibility", False),
    ("roster", 503, "mixed", False),
    ("roster", 503, "mixed", "profile"),
    ("roster", 503, "mixed", "team"),
    ("roster", 503, "mixed", "worker"),
    ("roster", "invalid_json", "mixed", False),
    ("roster", "invalid_shape", "mixed", False),
    ("roster", "timeout", "mixed", False),
    ("team", 503, "mixed", False),
    ("team", "invalid_json", "mixed", False),
    ("team", "invalid_shape", "mixed", False),
    ("team", "timeout", "mixed", False),
    ("team", 403, "mixed", False),
])
async def test_routing_read_failure_retains_verified_specific_diagnostics(read, failure, issues, unmatched):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier = add_earlier_leaf(views, 30)
    candidate = views["/tasks/31"]
    saved_route = deepcopy(candidate["brief"]["routing"])
    assignee_profile = candidate["routing_check"]["assignee_profile_id"]
    earlier["brief"]["routing"]["first_rung"] = None
    earlier["routing_check"]["issues"] = [dict(code="first_rung_missing", field="first_rung", severity="warning")]
    team_path = "/agent/team-setup/status"
    pm, worker, verifier = views[team_path]["members"]
    now = datetime.fromisoformat(pm["last_seen_at"])
    worker["last_seen_at"] = (now - timedelta(seconds=5)).isoformat()
    newer_worker_contact = (now - timedelta(seconds=1)).isoformat()
    verifier["last_seen_at"] = (now - timedelta(seconds=3)).isoformat()
    if unmatched == "profile":
        candidate["brief"]["routing"]["reviewer"]["profile_id"] += 1
    elif unmatched == "worker":
        candidate["routing_check"]["assignee_profile_id"] += 2
    binding_code, eligibility_code = "first_rung_not_assignee_model", "reviewer_profile_lacks_model"
    private = "private routing diagnostic"
    routing_issues = {
        "worker": dict(code=binding_code, field="first_rung", severity="conflict", message=private),
        "verifier": dict(code=eligibility_code, field="reviewer", severity="warning", message=private),
    }
    roles = {"binding": ["worker"], "eligibility": ["verifier"], "mixed": ["worker", "verifier"]}[issues]
    if "worker" in roles:
        candidate["brief"]["routing"]["first_rung"]["catalog_key"] = "other-execution-model"
    if "verifier" in roles:
        candidate["brief"]["routing"]["reviewer"]["catalog_key"] = "other-review-model"
    candidate["routing_check"].update(consistent=False, issues=[routing_issues[role] for role in roles])
    if failure in ("timeout", 403):
        later = add_earlier_leaf(views, 32)
        later["priority"] += 1
        later["brief"]["routing"] = deepcopy(saved_route)
        later["routing_check"].update(consistent=True, issues=[])
    unverified = (now + timedelta(seconds=1)).isoformat()
    recovered = False
    task_reads, calls = [], []
    failed_path = "/agent/actors" if read == "roster" else team_path

    def trace(request):
        path = request.url.path.removeprefix("/api")
        calls.append((request.method, path))
        if path in ("/tasks/30", "/tasks/31", "/tasks/32"):
            task_reads.append(path)
        if not recovered and task_reads[-1:] == ["/tasks/31"]:
            if path == failed_path:
                if failure == "timeout":
                    raise httpx.ReadTimeout(private, request=request)
                if failure == "invalid_json":
                    return httpx.Response(200, text=private)
                return httpx.Response(200 if failure == "invalid_shape" else failure,
                                      json=dict(detail=private, last_contact=unverified, corrective_action=private))
            if path == team_path:
                team = deepcopy(views[team_path])
                team["members"][1]["last_seen_at"] = newer_worker_contact
                if unmatched == "team":
                    team["members"][-1]["enabled"] = False
                return httpx.Response(200, json=team)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, credential), 0)
        primary = "verifier" if unmatched == "worker" else roles[0]
        details = {
            "worker": (newer_worker_contact if read == "roster" else worker["last_seen_at"],
                       binding_code, "planned model binding"),
            "verifier": (verifier["last_seen_at"], eligibility_code, "active registered actor"),
        }
        expected_reason = {"worker": "verify_binding", "verifier": "check_routing_eligibility"}[primary]
        reason = {403: "check_access", "timeout": "retry_read"}.get(failure, expected_reason)
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await tick(writer, clock=lambda: now)
        hold = denied.value
        assert hold.task == candidate["id"]
        if failure == 403:
            assert (hold.owner, hold.contact, hold.codes) == ("pm", pm["last_seen_at"], [])
            assert not hold.role_details
        elif failure == "timeout":
            assert (hold.owner, hold.contact, hold.codes) == ("runtime", None, [])
            assert "retry the routing diagnostic read on a new poll" in hold.corrective_action
        else:
            contact, code, action = details[primary]
            assert (hold.owner, hold.contact, hold.codes) == (primary, contact, [code])
            assert action in hold.corrective_action
        if failure != 403:
            expected_roles = set(roles) if issues == "mixed" else set()
            if unmatched:
                expected_roles.remove("worker" if unmatched == "worker" else "verifier")
            assert hold.role_details.keys() == expected_roles
            for role in expected_roles:
                contact, code, action = details[role]
                detail = hold.role_details[role]
                assert (detail["last_contact"], detail["blocker_codes"]) == (contact, [code])
                assert action in detail["corrective_action"]
        assert all(value not in str(vars(hold)) for value in (private, unverified, credential, writer.session.credential))
        assert task_reads == ["/tasks/30", "/tasks/31"]
        assert calls[-1] == ("GET", failed_path)
        assert ("POST", "/agent/assignments") not in calls and not dispatched

        if failure == 503 and issues == "binding":
            views["/iterations/9/tasks"] = [candidate]
            with pytest.raises(Pause, match="^verify_binding$") as cold:
                await tick(writer, clock=lambda: now)
            assert cold.value.contact is None
            assert ("POST", "/agent/assignments") not in calls and not dispatched
        recovered = True
        candidate["brief"]["routing"] = saved_route
        candidate["routing_check"].update(consistent=True, issues=[], assignee_profile_id=assignee_profile)
        assert (await tick(writer, clock=lambda: now))["task"] == candidate["id"]
    assert calls.count(("POST", "/agent/assignments")) == 1
    assert [command["task_id"] for command in dispatched] == [candidate["id"]]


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
    expected_reads = {
        "server_access": ["29", "30"],
        # The first pass carries the capacity of the task before, so the confirmation is the first to be denied.
        "capacity_access": ["29", "30", "29", "30"],
    }.get(issue, ["29", "30", "31"] * 2)
    assert task_reads == [f"/api/tasks/{number}" for number in expected_reads]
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


@pytest.mark.parametrize("observation_read", [1, 2, 3], ids=["initial", "candidate", "confirmation"])
@pytest.mark.parametrize("future", [False, True])
async def test_writer_observes_contact_at_status_response(observation_read, future):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    writer_path = "/agent/me/pm-harnesses"
    now = datetime.fromisoformat(views["/agent/team-setup/status"]["members"][0]["last_seen_at"])
    prior = (now - timedelta(seconds=1)).isoformat()
    views["/agent/team-setup/status"]["members"][0]["last_seen_at"] = prior
    installation, = views[writer_path]["installations"]
    installation["last_seen_at"] = prior
    calls = []
    writer_reads = 0
    observed = None
    private = "private service access detail"

    def trace(request):
        nonlocal now, writer_reads, observed
        path = request.url.path.removeprefix("/api")
        calls.append((request.method, path))
        if not request.headers["X-Agent-API-Key"].startswith(SESSION_PREFIX):
            return respond(request)
        if path == writer_path:
            writer_reads += 1
            now += timedelta(seconds=1)
            if writer_reads == observation_read:
                observed = (now + timedelta(days=1) if future else now).isoformat()
                installation["last_seen_at"] = observed
                response = respond(request)
                installation["last_seen_at"] = prior
                return response
        deny_at = 1 if observation_read == 1 else 3
        if path == _CAPABILITIES and writer_reads >= deny_at:
            return httpx.Response(403, json=dict(last_contact=observed, detail=private))
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, credential), 0)
        with pytest.raises(Pause, match="^check_access$") as denied:
            await tick(writer, clock=lambda: now)
        expected = observed
        if future:
            # Activation reads status with the installation credential. Only earlier
            # checks in the writer session can establish prior contact here.
            expected = None if observation_read == 1 else prior
        hold = denied.value
        assert observed is not None and (hold.owner, hold.contact) == ("pm", expected)
        assert "PM session" in hold.corrective_action
        assert all(value not in str(vars(hold)) for value in (private, writer.session.credential, credential))
        if future:
            assert observed not in str(vars(hold))
        assert calls[-2:] == [("GET", writer_path), ("GET", _CAPABILITIES)]
        assert ("POST", "/agent/assignments") not in calls

        installation["last_seen_at"] = None
        for owner, contact in ((replace(writer), None), (writer, expected)):
            calls.clear()
            with pytest.raises(Pause, match="^check_access$") as denied:
                await tick(owner, clock=lambda: now)
            assert (denied.value.owner, denied.value.contact) == ("pm", contact)
            assert calls == [("GET", writer_path), ("GET", _CAPABILITIES)]
    assert not dispatched


async def test_writer_expiry_during_status_read_stops_poll():
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    writer_path = "/agent/me/pm-harnesses"
    now = datetime.fromisoformat(views["/agent/team-setup/status"]["members"][0]["last_seen_at"])
    expiry = now + timedelta(seconds=1)
    calls = []

    def trace(request):
        nonlocal now
        if request.headers["X-Agent-API-Key"].startswith(SESSION_PREFIX):
            path = request.url.path.removeprefix("/api")
            calls.append((request.method, path))
            if path == writer_path:
                now = expiry
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        writer = replace(writer, expiry=expiry)
        views[writer_path]["expires_at"] = expiry.isoformat()
        views[writer_path]["installations"][0]["last_seen_at"] = expiry.isoformat()
        with pytest.raises(Pause, match="^writer_changed$") as denied:
            await tick(writer, clock=lambda: now)
    assert denied.value.owner == "operator" and denied.value.contact is None
    assert calls == [("GET", writer_path)] and not dispatched


@pytest.mark.parametrize("role", ["pm", "verifier", "worker"])
@pytest.mark.parametrize("delayed_read, seconds, refreshed", [
    pytest.param(2, 2, False, id="candidate-writer"),
    pytest.param(4, 2, False, id="confirmation-writer"),
    pytest.param("preview", 2, False, id="candidate-preview"),
    pytest.param(5, 2, False, id="dispatch-writer"),
    pytest.param(5, 1, False, id="freshness-limit"),
    pytest.param(5, 2, True, id="confirmation-refresh"),
])
async def test_dispatch_rechecks_selected_team_freshness(role, delayed_read, seconds, refreshed):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    team_path = "/agent/team-setup/status"
    writer_path = "/agent/me/pm-harnesses"
    preview_path = "/agent/tasks/31/routing-preview"
    team = views[team_path]
    member = next(row for row in team["members"] if row["role"] == role)
    now = datetime.fromisoformat(member["last_seen_at"])
    diagnostic_contact = now.isoformat()
    team_contact = member["last_seen_at"] = (now - timedelta(seconds=scope.freshness - 1)).isoformat()
    actor = next(row for row in views["/agent/actors"] if row["role"] == role)
    actor["last_seen_at"] = diagnostic_contact
    installation, = views[writer_path]["installations"]
    installation["last_seen_at"] = diagnostic_contact
    writer_reads = team_reads = 0
    calls = []

    def trace(request):
        nonlocal now, writer_reads, team_reads
        path = request.url.path.removeprefix("/api")
        if not request.headers["X-Agent-API-Key"].startswith(SESSION_PREFIX):
            return respond(request)
        calls.append((request.method, path))
        if path == team_path:
            team_reads += 1
            if delayed_read == 5 and team_reads == (2 if refreshed else 1):
                # The two passes may legitimately observe different team timestamps.
                snapshot = deepcopy(team)
                next(row for row in snapshot["members"] if row["role"] == role)["last_seen_at"] = diagnostic_contact
                return httpx.Response(200, json=snapshot)
        if path == writer_path:
            writer_reads += 1
            if writer_reads == delayed_read:
                now += timedelta(seconds=seconds)
        if path == preview_path and delayed_read == "preview":
            now += timedelta(seconds=seconds)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, credential), 0)
        if seconds == 1 or refreshed:
            assert (await tick(writer, clock=lambda: now))["action"] == "assigned"
            assert calls.count(("POST", "/agent/assignments")) == 1 and len(dispatched) == 1
        else:
            with pytest.raises(Pause, match="^reconnect_runtime$") as denied:
                await tick(writer, clock=lambda: now)
            hold = denied.value
            assert (hold.task, hold.owner, hold.contact) == (31, role, diagnostic_contact)
            assert "Reconnect the role's runtime" in hold.corrective_action
            assert all(value not in str(vars(hold)) for value in (credential, writer.session.credential, team_contact))
            last_call = ("POST", preview_path) if delayed_read == "preview" else ("GET", writer_path)
            assert calls[-1] == last_call
            assert ("POST", "/agent/assignments") not in calls and not dispatched
    assert writer_reads == (6 if seconds == 1 or refreshed else 2 if delayed_read == "preview" else delayed_read)
    expected_previews = {2: 0, 4: 1, "preview": 1, 5: 2}
    assert calls.count(("POST", preview_path)) == expected_previews[delayed_read]


@pytest.mark.parametrize("boundary, capacity_left, runtime_left, assigned", [
    ("preview", 1, 1, None),
    ("expired_preview", 1, 1, None),
    ("approval", 1, 1, None),
    ("feasibility", 1, 1, None),
    ("confirmation_writer", 1, 1, None),
    ("dispatch_writer", 1, 1, None),
    ("preview", 3, 1, 31),
    ("preview", 3, 3, 30),
])
async def test_expired_capacity_stops_before_falling_through_to_another_candidate(
    boundary, capacity_left, runtime_left, assigned,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, capacity_rows, dispatched, respond = workspace()
    add_earlier_leaf(views, 30)
    team_path = "/agent/team-setup/status"
    writer_path = "/agent/me/pm-harnesses"
    preview_path = "/agent/tasks/30/routing-preview"
    approval_path = "/tasks/30/approvals"
    feasibility_path = "/agent/tasks/30/reviewer-feasibility"
    team = views[team_path]
    pm, worker, _ = team["members"]
    now = datetime.fromisoformat(pm["last_seen_at"])
    contact = now.isoformat()
    worker["last_seen_at"] = (now - timedelta(seconds=scope.freshness - runtime_left)).isoformat()
    views["/agent/actors"][1]["last_seen_at"] = contact
    deadline = now + timedelta(seconds=capacity_left)
    window, = capacity_rows[worker["actor_id"]]["windows"]
    window["resets_at"] = deadline.isoformat()
    if boundary == "expired_preview":
        views[preview_path]["expires_at"] = deadline.isoformat()
    if boundary == "feasibility":
        views[feasibility_path].update(status="blocked", blocker_codes=["executor_required_skill_missing"])
    delay_read = {"approval": approval_path, "feasibility": feasibility_path}.get(boundary, preview_path)
    delay_writer_read = {"confirmation_writer": 4, "dispatch_writer": 5}.get(boundary)
    if delay_writer_read:
        delay_read = writer_path
    delayed = False
    writer_reads = 0
    paths, task_reads, assignment_attempts = [], [], []

    def trace(request):
        nonlocal now, delayed, writer_reads
        if not request.headers["X-Agent-API-Key"].startswith(SESSION_PREFIX):
            return respond(request)
        path = request.url.path.removeprefix("/api")
        paths.append(path)
        if path in {"/tasks/30", "/tasks/31"}:
            task_reads.append(path)
        if path == "/agent/assignments":
            assignment_attempts.append(request.method)
        if path == writer_path:
            writer_reads += 1
        if not delayed and path == delay_read and (delay_writer_read is None or writer_reads == delay_writer_read):
            now += timedelta(seconds=2)
            delayed = True
        waited_for_approval = assigned == 31 and task_reads.count("/tasks/30") == 2
        if path == approval_path and (boundary == "approval" or waited_for_approval):
            return httpx.Response(200, json=dict(task_id=30, waiting_on=[12]))
        later_candidate = task_reads[-1:] == ["/tasks/31"]
        if path == "/supplier-capacity" and later_candidate and request.url.params["actor_id"] == str(worker["actor_id"]):
            row = dict(capacity_rows[worker["actor_id"]], windows=[dict(window, resets_at=None)])
            return httpx.Response(200, json=dict(agents=[row]))
        if path == team_path and (later_candidate or waited_for_approval):
            refreshed = deepcopy(team)
            refreshed["members"][1]["last_seen_at"] = now.isoformat()
            return httpx.Response(200, json=refreshed)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, credential), 0)
        if assigned is None:
            with pytest.raises(Pause, match="^refresh_capacity$") as denied:
                await tick(writer, clock=lambda: now)
            hold = denied.value
            assert (hold.task, hold.owner, hold.contact, hold.codes) == (30, "worker", contact, [])
            assert "Refresh the role's quota observations" in hold.corrective_action
            assert all(value not in str(vars(hold)) for value in (credential, writer.session.credential))
            assert task_reads == ["/tasks/30"] * (2 if delay_writer_read else 1)
            assert paths[-1] == delay_read
            assert not assignment_attempts and not dispatched
        else:
            assert (await tick(writer, clock=lambda: now))["task"] == assigned
            expected_reads = ["/tasks/30", "/tasks/31"] if assigned == 31 else ["/tasks/30"]
            assert task_reads == expected_reads * 2
            assert assignment_attempts == ["POST"]
            assert [command["task_id"] for command in dispatched] == [assigned]
    assert delayed


@pytest.mark.parametrize("role", ["worker", "verifier"])
@pytest.mark.parametrize("reason, stop_on, reads", [
    ("review_plan", "/agent/planning/iterations/9/readiness", 1),
    ("finish_current_work", "/agent/actors", 2),
    ("reconcile_server_state", "/agent/planning/iterations/9/readiness", 1),
    ("check_access", "/agent/planning/iterations/9/readiness", 1),
])
@pytest.mark.parametrize("seconds_left", [1, 3], ids=["expired", "still-valid"])
async def test_global_hold_retains_expired_capacity(
    role, reason, stop_on, reads, seconds_left, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, capacity_rows, dispatched, respond = workspace()
    add_earlier_leaf(views, 30)
    pm, *members = views["/agent/team-setup/status"]["members"]
    now = datetime.fromisoformat(pm["last_seen_at"])
    contacts = {}
    for seconds, row in enumerate(members, start=1):
        row["last_seen_at"] = contacts[row["role"]] = (now - timedelta(seconds=seconds)).isoformat()
        if row["role"] == role:
            window, = capacity_rows[row["actor_id"]]["windows"]
            window["resets_at"] = (now + timedelta(seconds=seconds_left)).isoformat()
    private = "private interruption detail"
    unverified = "2024-01-02T03:04:05+00:00"
    calls = []

    def trace(request):
        nonlocal now
        path = request.url.path.removeprefix("/api")
        calls.append(path)
        if path != stop_on or calls.count(path) != reads:
            return respond(request)
        now += timedelta(seconds=2)
        untrusted = dict(detail=private, last_contact=unverified, corrective_action=private)
        if reason == "finish_current_work":
            roster = deepcopy(views[path])
            roster[0].update(running_runs=1, **untrusted)
            return httpx.Response(200, json=roster)
        if reason == "review_plan":
            return httpx.Response(200, json=dict(views[path], checkpoints_done=5, risk_count=1, **untrusted))
        return httpx.Response(403 if reason == "check_access" else 503, json=untrusted)

    async def timed_tick(writer):
        return await tick(writer, clock=lambda: now)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))
    monkeypatch.setattr("app.cli.iteration_coordinator.tick", timed_tick)

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    assert (hold["action"], hold["task"], hold["owner"], hold["reason"], hold["blocker_codes"]) == (
        "hold", 30, "pm", reason, [],
    )
    assert hold["last_contact"] == (None if reason == "review_plan" else pm["last_seen_at"])
    if reason in ("reconcile_server_state", "check_access"):
        assert "planning readiness" in hold["corrective_action"]
    else:
        assert "corrective_action" not in hold
    expired = seconds_left == 1 and reason != "check_access"
    details = hold.get("role_details", {})
    assert details.keys() == ({role} if expired else set())
    if expired:
        detail = details[role]
        assert (detail["last_contact"], detail["blocker_codes"]) == (contacts[role], [])
        assert "Refresh the role's quota observations" in detail["corrective_action"]
    hidden = [private, unverified, credential, SESSION_PREFIX]
    hidden.extend(contact for member, contact in contacts.items() if member not in details)
    assert all(value not in output.out + output.err for value in hidden)
    assert [path for path in calls if path in {"/tasks/30", "/tasks/31"}] == ["/tasks/30"] * reads
    assert calls.count("/supplier-capacity") == 3
    if reason == "finish_current_work":
        confirmation = calls.index("/agent/tasks/30/routing-preview") + 1
        assert calls[confirmation:] == [
            "/agent/me/pm-harnesses",
            "/agent/capabilities",
            "/iterations/9",
            "/projects/4",
            "/iterations/9/tasks",
            "/tasks/30",
            "/agent/team-setup/status",
            "/agent/actors",
            "/agent/me/pm-harnesses",
        ]
    else:
        assert calls[-1] == stop_on
    assert "/agent/assignments" not in calls and not dispatched


@pytest.mark.parametrize("failure", ["timeout", 503, "invalid_json"])
@pytest.mark.parametrize("preview_attempt, expired_roles", [
    pytest.param(1, (), id="still-valid"),
    pytest.param(1, ("worker",), id="selection-expiry"),
    pytest.param(2, ("worker", "verifier"), id="confirmation-expiry"),
])
async def test_uncertain_preview_stops_with_verified_capacity_diagnostics(
    failure, preview_attempt, expired_roles, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, capacity_rows, dispatched, respond = workspace()
    add_earlier_leaf(views, 30)
    pm, *members = views["/agent/team-setup/status"]["members"]
    now = datetime.fromisoformat(pm["last_seen_at"])
    contacts = {}
    for seconds, (row, actor) in enumerate(zip(members, views["/agent/actors"][1:]), start=1):
        role = row["role"]
        contacts[role] = actor["last_seen_at"] = (now - timedelta(seconds=seconds)).isoformat()
        row["last_seen_at"] = (now - timedelta(seconds=seconds + 3)).isoformat()
        window, = capacity_rows[actor["id"]]["windows"]
        window["resets_at"] = (now + timedelta(seconds=1 if role in expired_roles else 3)).isoformat()
    preview = ("POST", "/agent/tasks/30/routing-preview")
    calls = []
    session_credentials = set()
    private = "private service preview detail"
    unverified = "2024-01-02T03:04:05+00:00"

    def trace(request):
        nonlocal now
        credential = request.headers["X-Agent-API-Key"]
        if credential.startswith(SESSION_PREFIX):
            session_credentials.add(credential)
        call = (request.method, request.url.path.removeprefix("/api"))
        calls.append(call)
        if call == preview and calls.count(preview) == preview_attempt:
            now += timedelta(seconds=2)
            if failure == "timeout":
                raise httpx.ReadTimeout(private, request=request)
            if failure == "invalid_json":
                return httpx.Response(200, text=private)
            return httpx.Response(failure, json=dict(detail=private, last_contact=unverified, corrective_action=private))
        return respond(request)

    async def timed_tick(writer):
        return await tick(writer, clock=lambda: now)

    async def unexpected_poll(_):
        pytest.fail("An uncertain preview must stop the host immediately")

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))
    monkeypatch.setattr("app.cli.iteration_coordinator.tick", timed_tick)
    monkeypatch.setattr(asyncio, "sleep", unexpected_poll)

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    assert (hold["action"], hold["reason"], hold["owner"], hold["task"], hold["last_contact"]) == (
        "hold", "reconcile_write", "runtime", 30, None,
    )
    assert hold["blocker_codes"] == [] and "routing_summary" not in hold
    assert "reconcile the outcome of the routing preview request before restarting" in hold["corrective_action"]
    assert hold.get("role_details", {}) == {
        role: dict(last_contact=contacts[role], blocker_codes=[], corrective_action=(
            "Refresh the role's quota observations and verify that the current windows have remaining capacity."
        )) for role in expired_roles
    }
    assert len(session_credentials) == 1
    hidden = (private, unverified, credential, *session_credentials, *(row["last_seen_at"] for row in members),
              *(contact for role, contact in contacts.items() if role not in expired_roles))
    assert all(value not in output.out + output.err for value in hidden)
    assert calls[-1] == preview and calls.count(preview) == preview_attempt
    assert [path for _, path in calls if path in {"/tasks/30", "/tasks/31"}] == ["/tasks/30"] * preview_attempt
    assert ("POST", "/agent/assignments") not in calls and not dispatched


@pytest.mark.parametrize("boundary, writer_read, task_read_count", [("approval", None, 1), ("dispatch_writer", 5, 2)])
@pytest.mark.parametrize("seconds_left", [1, 3], ids=["expired", "still-valid"])
async def test_read_timeout_retains_expired_capacity_at_dispatch_boundaries(boundary, writer_read, task_read_count, seconds_left):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, capacity_rows, dispatched, respond = workspace()
    add_earlier_leaf(views, 30)
    pm, worker, _ = views["/agent/team-setup/status"]["members"]
    now = datetime.fromisoformat(pm["last_seen_at"])
    contact = worker["last_seen_at"] = (now - timedelta(seconds=1)).isoformat()
    window, = capacity_rows[worker["actor_id"]]["windows"]
    window["resets_at"] = (now + timedelta(seconds=seconds_left)).isoformat()
    writer_path = "/agent/me/pm-harnesses"
    interrupted_path = "/tasks/30/approvals" if boundary == "approval" else writer_path
    private = "private service timeout detail"
    calls = []

    def trace(request):
        nonlocal now
        if not request.headers["X-Agent-API-Key"].startswith(SESSION_PREFIX):
            return respond(request)
        path = request.url.path.removeprefix("/api")
        calls.append((request.method, path))
        if path == interrupted_path and (writer_read is None or calls.count(("GET", writer_path)) == writer_read):
            now += timedelta(seconds=2)
            raise httpx.ReadTimeout(private, request=request)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, credential), 0)
        with pytest.raises(Pause, match="^retry_read$") as denied:
            await tick(writer, clock=lambda: now)
    hold = denied.value
    assert (hold.task, hold.owner, hold.contact, hold.codes) == (30, "runtime", None, [])
    assert "retry the interrupted read" in hold.corrective_action
    if seconds_left == 1:
        assert hold.role_details.keys() == {"worker"}
        detail = hold.role_details["worker"]
        assert (detail["last_contact"], detail["blocker_codes"]) == (contact, [])
        assert "Refresh the role's quota observations" in detail["corrective_action"]
    else:
        assert not hold.role_details
    assert not hold.routing_summary
    assert all(value not in str(vars(hold)) for value in (private, credential, writer.session.credential))
    assert [path for _, path in calls if path in {"/tasks/30", "/tasks/31"}] == ["/tasks/30"] * task_read_count
    assert calls[-1] == ("GET", interrupted_path)
    assert ("POST", "/agent/assignments") not in calls and not dispatched


@pytest.mark.parametrize("role, permission", [("worker", "work:execute"), ("verifier", "verification:write")])
@pytest.mark.parametrize("routing_warning", [False, True], ids=["ordinary", "routing-warning"])
@pytest.mark.parametrize("blocker, failure, team_state", [
    pytest.param("actor_scope_mismatch", "timeout", "newer", id="newer-scope-hold"),
    pytest.param("runtime_stale", "timeout", "newer", id="newer-runtime-hold"),
    pytest.param("actor_scope_mismatch", "timeout", "restored", id="restored-scope"),
    pytest.param("runtime_stale", "timeout", "restored", id="restored-runtime"),
    pytest.param("actor_scope_mismatch", 503, "older", id="older-contact"),
    pytest.param("runtime_stale", "invalid_json", "invalid", id="invalid-contact"),
    pytest.param("runtime_stale", "timeout", "future", id="future-contact"),
    pytest.param("actor_scope_mismatch", "timeout", "replacement", id="replacement-actor"),
    pytest.param("actor_scope_mismatch", "timeout", "other_profile", id="changed-profile"),
    pytest.param("actor_scope_mismatch", "timeout", "ambiguous", id="ambiguous-actor"),
    pytest.param("actor_scope_mismatch", "timeout", "unconfirmed", id="confirmation-unavailable"),
])
async def test_later_task_read_preserves_only_corroborated_team_blockers(
    role, permission, routing_warning, blocker, failure, team_state, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    first = add_earlier_leaf(views, 30)
    if routing_warning:
        first["brief"]["routing"]["first_rung"] = None
        first["routing_check"]["issues"] = [dict(code="first_rung_missing", field="first_rung", severity="warning")]
    team_path = "/agent/team-setup/status"
    team = views[team_path]
    pm, *members = team["members"]
    affected = next(row for row in members if row["role"] == role)
    peer = next(row for row in members if row["role"] != role)
    actor = next(row for row in views["/agent/actors"] if row["id"] == affected["actor_id"])
    now = datetime.fromisoformat(pm["last_seen_at"])
    age = scope.freshness + 2 if blocker == "runtime_stale" else 10
    last_seen = (now - timedelta(seconds=age)).isoformat()
    corroborating_seen = (now - timedelta(seconds=age - 1)).isoformat()
    older = (now - timedelta(seconds=age + 1)).isoformat()
    credential = INSTALLATION_PREFIX + "c" * 64
    private = "private service detail"
    unverified = (now + timedelta(seconds=1)).isoformat()
    failure_body = dict(detail=private, last_contact=unverified, corrective_action=private)
    initial_calls, assignment_attempts, session_credentials = [], [], set()
    interrupted = recovered = False

    def restore_team():
        team["runtime_ready"] = True
        affected.update(runtime_ready=True, blocker_codes=[], last_seen_at=now.isoformat())
        if permission not in actor["scopes"]:
            actor["scopes"].append(permission)

    def trace(request):
        nonlocal interrupted
        path = request.url.path.removeprefix("/api")
        request_credential = request.headers["X-Agent-API-Key"]
        if request_credential.startswith(SESSION_PREFIX):
            session_credentials.add(request_credential)
            if not recovered:
                initial_calls.append((request.method, path))
        if path == "/agent/assignments":
            assignment_attempts.append(request.method)
        if not recovered and path == "/tasks/30":
            team["runtime_ready"] = False
            affected.update(runtime_ready=False, blocker_codes=[blocker, private], last_seen_at=last_seen,
                            corrective_action=private)
            if blocker == "actor_scope_mismatch":
                actor["scopes"].remove(permission)
        if not recovered and path == "/tasks/31":
            interrupted = True
            if team_state == "restored":
                restore_team()
            if failure == "timeout":
                raise httpx.ReadTimeout(private, request=request)
            if failure == "invalid_json":
                return httpx.Response(200, text=private)
            return httpx.Response(failure, json=failure_body)
        if interrupted and not recovered and path == team_path:
            if team_state == "unconfirmed":
                return httpx.Response(503, json=failure_body)
            if team_state != "restored":
                blocked_peer = dict(peer, runtime_ready=False, blocker_codes=["runtime_stale"],
                                    last_seen_at=(now - timedelta(minutes=10)).isoformat())
                current = dict(team, members=[dict(pm), blocked_peer])
                contacts = {"older": older, "invalid": failure_body, "future": unverified}
                seen = contacts.get(team_state, corroborating_seen)
                row = dict(affected, last_seen_at=seen)
                if team_state == "replacement":
                    row["actor_id"] += 10
                elif team_state == "other_profile":
                    row["profile_key"] = "replacement-profile"
                elif team_state == "ambiguous":
                    current["members"].append(dict(row, actor_id=row["actor_id"] + 10))
                current["members"].append(row)
                return httpx.Response(200, json=current)
        return respond(request)

    args = coordinator_args(tmp_path, monkeypatch, scope, credential)

    async def recover(_):
        nonlocal recovered
        assert not recovered and not assignment_attempts and not dispatched
        restore_team()
        if routing_warning:
            first["brief"]["routing"]["first_rung"] = dict(catalog_key="worker")
            first["routing_check"]["issues"].clear()
        recovered = args.once = True

    async def timed_tick(writer):
        return await tick(writer, clock=lambda: now)

    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))
    monkeypatch.setattr("app.cli.iteration_coordinator.tick", timed_tick)
    monkeypatch.setattr(asyncio, "sleep", recover)

    assert await host(args) == 0
    output = capsys.readouterr()
    hold, receipt = map(json.loads, output.out.splitlines())
    reason, owner, action = {
        "timeout": ("retry_read", "runtime", "retry the interrupted read"),
        503: ("reconcile_server_state", "pm", "HTTP 503"),
        "invalid_json": ("check_server_data", "runtime", "valid JSON"),
    }[failure]
    assert (hold["action"], hold["task"], hold["reason"], hold["owner"], hold["last_contact"]) == (
        "hold", 31, reason, owner, None,
    )
    assert hold["blocker_codes"] == [] and action in hold["corrective_action"]
    assert "role_details" not in hold and "routing_summary" not in hold
    expected_contact = {"newer": corroborating_seen, "older": last_seen, "invalid": last_seen,
                        "future": last_seen}.get(team_state)
    if expected_contact:
        team_reason, team_action = (("actor_scope_mismatch", "required scopes") if blocker == "actor_scope_mismatch"
                                    else ("reconnect_runtime", "Reconnect the role's runtime"))
        assert set(hold["prior_team_details"]) == {role}
        detail = hold["prior_team_details"][role]
        assert set(detail) == {"task", "reason", "last_contact", "blocker_codes", "corrective_action"}
        assert (detail["task"], detail["reason"], detail["last_contact"], detail["blocker_codes"]) == (
            first["id"], team_reason, expected_contact, [blocker],
        )
        assert team_action in detail["corrective_action"]
    else:
        assert "prior_team_details" not in hold
    reads = ["/tasks/30", team_path] + (["/agent/actors"] if routing_warning else []) + ["/tasks/31", team_path]
    assert initial_calls[-len(reads):] == [("GET", path) for path in reads]
    assert all(method == "GET" for method, _ in initial_calls)
    assert (receipt["action"], receipt["task"]) == ("assigned", first["id"])
    assert assignment_attempts == ["POST"] and [command["task_id"] for command in dispatched] == [first["id"]]
    assert len(session_credentials) == 1
    assert all(value not in output.out + output.err for value in (
        private, unverified, older, last_seen, corroborating_seen, credential, *session_credentials,
    ) if value != expected_contact)


async def _interrupt_after_team_reads(scope, respond, dispatched, now, teams, private, *, read_roster=False):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    team_path = "/agent/team-setup/status"
    credential = INSTALLATION_PREFIX + "c" * 64
    tasks, calls = [], []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        calls.append((request.method, path))
        if path.startswith("/tasks/"):
            tasks.append(path)
        if path == "/tasks/31":
            raise httpx.ReadTimeout(private, request=request)
        if path == team_path and tasks:
            return httpx.Response(200, json=teams[tasks[-1]])
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, credential), 0)
        first_read = len(calls)
        with pytest.raises(Pause, match="^retry_read$") as denied:
            await tick(writer, clock=lambda: now)
    hold = denied.value
    assert (hold.task, hold.owner, hold.contact, hold.codes) == (31, "runtime", None, [])
    assert "retry the interrupted read" in hold.corrective_action
    assert not hold.role_details and hold.routing_summary is None
    expected_reads = []
    for path in teams:
        expected_reads.extend((path, team_path))
        if path == "/tasks/29" and read_roster:
            expected_reads.append("/agent/actors")
    assert calls[-len(expected_reads):] == [("GET", path) for path in expected_reads]
    assert all(method == "GET" for method, _ in calls[first_read:]) and not dispatched
    assert all(value not in str(vars(hold)) for value in (private, credential, writer.session.credential))
    return hold.prior_team_details


@pytest.mark.parametrize("role", ["worker", "verifier"])
@pytest.mark.parametrize("change, expected_codes", [
    ("scope_withdrawn", ["runtime_stale"]),
    ("scope_restored", ["runtime_stale"]),
    ("both_persist", ["actor_scope_mismatch", "runtime_stale"]),
    ("runtime_restored", ["actor_scope_mismatch"]),
    ("no_common_cause", []),
    ("different_actor_key", []),
])
async def test_interrupted_read_corroborates_all_persistent_team_codes(role, change, expected_codes):
    scope, views, _, dispatched, respond = workspace()
    add_earlier_leaf(views, 30)
    team = views["/agent/team-setup/status"]
    now = datetime.fromisoformat(team["members"][0]["last_seen_at"])
    stale_seen = (now - timedelta(seconds=scope.freshness + 2)).isoformat()
    private = "private service detail"
    scope_code, stale = "actor_scope_mismatch", "runtime_stale"
    prior, current = [stale, scope_code], [stale, scope_code]
    if change in {"scope_withdrawn", "no_common_cause"}:
        prior = [stale]
    if change == "scope_restored":
        current = [stale]
    elif change in {"runtime_restored", "no_common_cause"}:
        current = [scope_code]
    teams = {path: deepcopy(team) for path in ("/tasks/30", "/tasks/31")}
    for (path, snapshot), codes in zip(teams.items(), (prior, current)):
        snapshot["runtime_ready"] = False
        row = next(row for row in snapshot["members"] if row["role"] == role)
        seen = stale_seen if stale in codes else now.isoformat()
        row.update(runtime_ready=False, blocker_codes=[*codes, private], last_seen_at=seen,
                   corrective_action=private, actor_key=f"{role}-actor")
        if path == "/tasks/31" and change == "different_actor_key":
            row["actor_key"] = f"replacement-{role}"

    details = await _interrupt_after_team_reads(scope, respond, dispatched, now, teams, private)
    assert details.keys() == ({role} if expected_codes else set())
    if expected_codes:
        detail = details[role]
        reason = scope_code if scope_code in expected_codes else "reconnect_runtime"
        assert (detail["task"], detail["reason"], detail["last_contact"], detail["blocker_codes"]) == (
            30, reason, stale_seen if stale in expected_codes else now.isoformat(), expected_codes,
        )
        assert ("required scopes" in detail["corrective_action"]) == (scope_code in expected_codes)
        assert ("Reconnect the role's runtime" in detail["corrective_action"]) == (stale in expected_codes)


@pytest.mark.parametrize("role", ["worker", "verifier"])
@pytest.mark.parametrize("registration", ["missing", "restored", "ambiguous", "different_profile", "conflicting_actor"])
async def test_interrupted_read_corroborates_missing_required_registration(role, registration):
    scope, views, _, dispatched, respond = workspace()
    add_earlier_leaf(views, 30)
    ready = views["/agent/team-setup/status"]
    now = datetime.fromisoformat(ready["members"][0]["last_seen_at"])
    seen = (now - timedelta(seconds=scope.freshness + 2)).isoformat()
    private = "private registration detail"
    prior = deepcopy(ready)
    prior["runtime_ready"] = False
    member = next(row for row in prior["members"] if row["role"] == role)
    peer = next(row for row in prior["members"] if row["role"] not in ("pm", role))
    peer.update(runtime_ready=False, blocker_codes=["runtime_stale"], last_seen_at=seen)
    member.update(desired=True, configured=False, enabled=False, actor_id=None, last_seen_at=None, runtime_ready=False,
                  blocker_codes=["member_not_configured", private], corrective_action=private, actor_key=f"{role}-actor")
    current = deepcopy(ready)
    if registration != "restored":
        current["runtime_ready"] = False
        row = next(row for row in current["members"] if row["role"] == role)
        row.update(member)
        if registration == "ambiguous":
            current["members"].append(dict(row, profile_key="second-profile", actor_key="second-actor"))
        elif registration == "different_profile":
            row["profile_key"] = "replacement-profile"
        elif registration == "conflicting_actor":
            row.update(actor_id=18, last_seen_at=seen)

    teams = {"/tasks/30": prior, "/tasks/31": current}
    details = await _interrupt_after_team_reads(scope, respond, dispatched, now, teams, private)
    assert seen not in str(details)
    assert details.keys() == ({role} if registration == "missing" else set())
    if registration == "missing":
        detail = details[role]
        assert (detail["task"], detail["reason"], detail["last_contact"], detail["blocker_codes"]) == (
            30, "check_registered_actor", None, ["member_not_configured"],
        )
        assert "one registered actor for this role" in detail["corrective_action"]


@pytest.mark.parametrize("role", ["worker", "verifier"])
@pytest.mark.parametrize("early_identity", ["same", "replacement", "different_profile", "ambiguous_roster"])
async def test_interrupted_read_uses_newest_contact_for_the_exact_team_identity(role, early_identity):
    scope, views, _, dispatched, respond = workspace()
    first = add_earlier_leaf(views, 29)
    add_earlier_leaf(views, 30)
    private = "private service detail"
    first["brief"]["routing"]["first_rung"] = None
    first["routing_check"]["issues"] = [dict(code="first_rung_missing", field="first_rung", severity="warning",
                                             message=private)]
    team = views["/agent/team-setup/status"]
    now = datetime.fromisoformat(team["members"][0]["last_seen_at"])
    older, newest = [(now - timedelta(seconds=age)).isoformat() for age in (10, 5)]
    teams = {path: deepcopy(team) for path in ("/tasks/29", "/tasks/30", "/tasks/31")}
    for path, snapshot in teams.items():
        row = next(row for row in snapshot["members"] if row["role"] == role)
        row.update(last_seen_at=older, corrective_action=private)
        if path != "/tasks/29":
            snapshot["runtime_ready"] = False
            row.update(runtime_ready=False, blocker_codes=["actor_scope_mismatch", private])
    roster = views["/agent/actors"]
    actor = next(actor for actor in roster if actor["role"] == role)
    actor["last_seen_at"] = newest
    early = next(row for row in teams["/tasks/29"]["members"] if row["role"] == role)
    if early_identity == "replacement":
        early["actor_id"] = actor["id"] = 18
    elif early_identity == "different_profile":
        early["profile_key"] = "different-profile"
    elif early_identity == "ambiguous_roster":
        roster.append(dict(actor, id=18))

    details = await _interrupt_after_team_reads(scope, respond, dispatched, now, teams, private, read_roster=True)
    assert details.keys() == {role}
    detail = details[role]
    expected = newest if early_identity == "same" else older
    assert (detail["task"], detail["reason"], detail["last_contact"], detail["blocker_codes"]) == (
        30, "actor_scope_mismatch", expected, ["actor_scope_mismatch"],
    )
    assert "required scopes" in detail["corrective_action"]
    assert (older if expected == newest else newest) not in str(details)


@pytest.mark.parametrize("status", [401, 403])
@pytest.mark.parametrize("observation, fence, installation_seen, expected", [
    pytest.param("shared", "same", "direct", "second", id="older-installation-contact"),
    pytest.param("shared", "same", None, "second", id="missing-installation-contact"),
    pytest.param("older", "same", "direct", "first", id="older-team-contact"),
    pytest.param("legacy", "same", "direct", "first", id="legacy-team-contact"),
    pytest.param("conflict", "same", "direct", "first", id="conflicting-team-contact"),
    pytest.param("shared", "replacement", "direct", "direct", id="replacement-writer"),
    pytest.param("shared", "denied", "direct", "direct", id="unconfirmed-fence"),
    pytest.param("denied", "same", "direct", "first", id="terminal-confirmation-denial"),
])
async def test_interrupted_read_pm_contact_requires_the_same_writer_fence(
    status, observation, fence, installation_seen, expected,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    first = add_earlier_leaf(views, 30)
    writer_path, team_path = "/agent/me/pm-harnesses", "/agent/team-setup/status"
    installation, = views[writer_path]["installations"]
    team = views[team_path]
    pm, _, verifier = team["members"]
    now = datetime.fromisoformat(pm["last_seen_at"])
    contacts = {label: (now - timedelta(seconds=scope.freshness + age)).isoformat()
                for label, age in (("direct", 4), ("first", 3), ("second", 2))}
    installation["last_seen_at"] = contacts["direct"]
    private = "private service access detail"
    unverified = (now + timedelta(seconds=1)).isoformat()
    failure = dict(detail=private, last_contact=unverified, blocker_codes=["runtime_stale"], task=first["id"])
    calls = []
    interrupted = False
    followup = False

    def trace(request):
        nonlocal interrupted
        path = request.url.path.removeprefix("/api")
        calls.append((request.method, path))
        if followup and path == (writer_path if fence == "denied" else _CAPABILITIES):
            return httpx.Response(status, json=failure)
        if path == f"/tasks/{first['id']}":
            team["runtime_ready"] = False
            pm.update(runtime_ready=False, blocker_codes=["runtime_stale"], last_seen_at=contacts["first"])
            verifier.update(runtime_ready=False, blocker_codes=["actor_scope_mismatch"])
            views["/agent/actors"][2]["scopes"].remove("verification:write")
        if path == "/tasks/31":
            interrupted = True
            raise httpx.ReadTimeout(private, request=request)
        if interrupted and path == team_path:
            if observation == "denied":
                return httpx.Response(status, json=failure)
            snapshot = deepcopy(team)
            row = snapshot["members"][0]
            row["last_seen_at"] = contacts["direct" if observation == "older" else "second"]
            if observation == "legacy":
                row["pm_harness_sessions_required"] = False
            elif observation == "conflict":
                snapshot["members"].append(dict(row, role="worker"))
            return httpx.Response(200, json=snapshot)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, credential), 0)
        reason = "check_access" if observation == "denied" else "retry_read"
        with pytest.raises(Pause, match=f"^{reason}$") as stopped:
            await tick(writer, clock=lambda: now)
        hold = stopped.value
        initial = len(calls)
        assert calls[-4:] == [("GET", path) for path in ("/tasks/30", team_path, "/tasks/31", team_path)]
        assert (hold.task, hold.codes, hold.role_details, hold.routing_summary) == (31, [], {}, None)
        if observation == "denied":
            assert (hold.owner, hold.contact, hold.prior_team_details) == ("pm", contacts["first"], {})
        else:
            assert (hold.owner, hold.contact) == ("runtime", None)
            assert hold.prior_team_details["verifier"]["task"] == first["id"]
            if observation == "conflict":
                assert set(hold.prior_team_details) == {"verifier"}
            else:
                pm_detail = hold.prior_team_details["pm"]
                assert (pm_detail["task"], pm_detail["last_contact"], pm_detail["blocker_codes"]) == (
                    first["id"], contacts["direct"], ["runtime_stale"],
                )
            assert contacts["first"] not in str(vars(hold)) and contacts["second"] not in str(vars(hold))
            followup = True
            installation["last_seen_at"] = contacts.get(installation_seen)
            if fence == "replacement":
                writer = replace(writer)
            with pytest.raises(Pause, match="^check_access$") as denied:
                await tick(writer, clock=lambda: now)
            hold = denied.value
            assert (hold.owner, hold.task, hold.contact) == ("pm", None, contacts[expected])
            assert not (hold.codes or hold.role_details or hold.prior_team_details or hold.routing_summary)
            assert calls[initial:] == [("GET", writer_path)] + ([] if fence == "denied" else [("GET", _CAPABILITIES)])
        assert all(text in hold.corrective_action for text in ("PM session", "planning permission", "project access"))
        assert all(value not in str(vars(hold)) for value in (private, unverified, credential, writer.session.credential))
    assert [path for method, path in calls if method == "POST"] == [f"{writer_path}/{scope.installation}/activate"]
    assert not dispatched


@pytest.mark.real_working_day  # the coordinator reads its own clock, so the plan has to hold the real day
@pytest.mark.sqlite
@pytest.mark.parametrize("boundary, failure, reason, owner_role, expired", [
    pytest.param(boundary, failure, reason, owner_role, expired,
                 id=f"{boundary}-{failure}-{'expired' if expired else 'still-valid'}")
    for boundary, failure, reason, owner_role in [
        ("selection", 503, "reconcile_server_state", "pm"),
        ("confirmation", "timeout", "retry_read", "runtime"),
        ("dispatch", 503, "reconcile_server_state", "pm"),
        ("dispatch", "invalid_json", "check_server_data", "runtime"),
    ]
    for expired in (True, False)
] + [
    pytest.param("dispatch", 403, "check_access", "pm", True, id="dispatch-access-stop"),
    pytest.param("candidate_confirmation", "installation", "check_installation", "operator", True,
                 id="confirmation-installation-stop"),
])
async def test_failed_pre_dispatch_reads_preserve_verified_capacity(
    db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch,
    boundary, failure, reason, owner_role, expired,
):
    team, task, project, iteration = await routed_task_workspace(
        db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch)
    controller = team.manifest.controller
    worker, verifier = team.manifest.workers[0], team.manifest.verifiers[0]
    pm, owner, qa = (team.actors[spec.actor_key] for spec in (controller, worker, verifier))
    writer_path = "/api/agent/me/pm-harnesses"
    task_path = f"/api/tasks/{task.id}"
    failure_path = f"{task_path}/approvals" if boundary == "selection" else writer_path
    failure_read = {"selection": 1, "confirmation": 3, "candidate_confirmation": 4, "dispatch": 5}[boundary]
    read = ("GET", failure_path)
    private = "private service read detail"
    unverified = "2024-01-02T03:04:05+00:00"
    service = httpx.ASGITransport(app=app)
    calls = []
    deadline = stopped_at = pm_contact = None
    worker_capacity_reads = 0

    async def serve(request):
        nonlocal deadline, stopped_at, pm_contact, worker_capacity_reads
        path = request.url.path
        call = (request.method, path)
        calls.append(call)
        fail = call == read and calls.count(read) == failure_read
        if fail:
            assert deadline is not None
            stopped_at = deadline + timedelta(seconds=1 if expired else -1)
            if failure == "timeout":
                raise httpx.ReadTimeout(private, request=request)
            if failure == "invalid_json":
                return httpx.Response(200, text=private)
            if isinstance(failure, int):
                return httpx.Response(failure, json=dict(detail=private, last_contact=unverified,
                                                        corrective_action=private))
        response = await service.handle_async_request(request)
        if not response.is_success:
            return response
        await response.aread()
        if path == writer_path:
            status = response.json()
            installation, = status["installations"]
            if fail:
                installation["current"] = False
                return httpx.Response(200, json=status)
            if status["active_installation_id"] == installation["id"]:
                pm_contact = datetime.fromisoformat(installation["last_seen_at"]).isoformat()
        elif path == f"/api/agent/planning/iterations/{iteration.id}/readiness":
            plan = response.json()
            plan.update(checkpoints_done=6, risk_count=0, supplier_quota_issues=[])
            return httpx.Response(200, json=plan)
        elif path == "/api/supplier-capacity":
            forecast = response.json()
            row, = forecast["agents"]
            observed = datetime.now(timezone.utc)
            window = dict(stale=False, remaining="14", reset_pending=False, observed_at=observed.isoformat())
            if row["actor_id"] == owner.id:
                worker_capacity_reads += 1
                if deadline is None:
                    deadline = observed + timedelta(minutes=2)
                reset = deadline
                if boundary == "dispatch" and worker_capacity_reads == 1:
                    # The final writer read should use the confirmation deadline.
                    reset += timedelta(seconds=2 if expired else -2)
                window["resets_at"] = reset.isoformat()
            row.update(account_id=3, account_kind="subscription", status="available", available_units="14",
                       observation={"state": "current"}, windows=[window])
            return httpx.Response(200, json=forecast)
        return response

    async with httpx.AsyncClient(base_url="http://localhost:8001", transport=httpx.MockTransport(serve)) as client:
        await acknowledge_runtimes(client, team, worker, verifier)
        installation, credential = await attach_installation(
            client, pm, team.sink.keys[controller.actor_key], controller.default_model_binding_key, tmp_path, "host")
        writer = await activate(Scope(project.id, iteration.id, pm.id, installation), Connection(client, credential), 0)
        now = datetime.now(timezone.utc)
        worker_seen = owner.last_seen_at = now - timedelta(seconds=10)
        verifier_seen = qa.last_seen_at = now - timedelta(seconds=20)
        await db_session.commit()
        calls.clear()

        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await tick(writer, clock=lambda: stopped_at or datetime.now(timezone.utc))
        hold = denied.value
        assert stopped_at is not None and pm_contact is not None
        assert (hold.task, hold.owner, hold.contact, hold.codes) == (
            task.id, owner_role, pm_contact if owner_role == "pm" else None, [],
        )
        guidance = {
            "reconcile_server_state": "HTTP 503",
            "retry_read": "retry the interrupted read",
            "check_server_data": "valid JSON",
            "check_access": "verify the PM session",
        }.get(reason)
        if guidance is not None:
            assert guidance in hold.corrective_action
        if expired and reason not in ("check_access", "check_installation"):
            assert hold.role_details.keys() == {"worker"}
            detail = hold.role_details["worker"]
            assert (detail["last_contact"], detail["blocker_codes"]) == (worker_seen.isoformat(), [])
            assert "Refresh the role's quota observations" in detail["corrective_action"]
        else:
            assert not hold.role_details
        assert hold.routing_summary is None
        assert all(value not in str(vars(hold)) for value in (
            private, unverified, credential, writer.session.credential, verifier_seen.isoformat(),
        ))
        assert calls[-1] == read and calls.count(read) == failure_read
        assert calls.count(("GET", task_path)) == (1 if boundary in ("selection", "confirmation") else 2)
        assert worker_capacity_reads == (2 if boundary == "dispatch" else 1)
        assert ("POST", "/api/agent/assignments") not in calls

        if boundary == "dispatch" and failure == 503 and expired:
            calls.clear()
            failure_read = 1
            with pytest.raises(Pause, match="^reconcile_server_state$") as next_poll:
                await tick(writer, clock=lambda: stopped_at)
            assert next_poll.value.task is None and not next_poll.value.role_details
            assert calls == [read]


@pytest.mark.parametrize("limit", ["pm", "worker", "verifier", "preview", "review_preview", "window_age"])
@pytest.mark.parametrize("seconds_left", [1, 2, 3])
async def test_dispatch_rechecks_confirmation_capacity_and_preview(limit, seconds_left):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX
    from app.services.supplier_quota_service import STALE_AFTER

    scope, views, capacity_rows, dispatched, respond = workspace()
    writer_path = "/agent/me/pm-harnesses"
    preview_path = "/agent/tasks/31/routing-preview"
    members = {row["role"]: row for row in views["/agent/team-setup/status"]["members"]}
    now = datetime.fromisoformat(members["pm"]["last_seen_at"])
    selected_role = "worker" if limit == "window_age" else limit
    actor_id = members[selected_role]["actor_id"] if selected_role in members else None
    preview = views[preview_path]
    purpose = "execution"
    if limit == "review_preview":
        purpose = "verification"
        views["/tasks/31"]["status"] = "resolved"
        preview["purpose"] = purpose
        preview["eligible_candidates"][0].update(actor_id=17, profile_id=27, model_binding_id=47)
    expires = seconds_left == 1 if limit == "window_age" else seconds_left <= 2
    first_limit = now + timedelta(seconds=3 if expires else 1)
    confirmation_limit = now + timedelta(seconds=seconds_left)
    writer_reads = capacity_reads = preview_reads = 0
    calls = []

    def trace(request):
        nonlocal now, writer_reads, capacity_reads, preview_reads
        if not request.headers["X-Agent-API-Key"].startswith(SESSION_PREFIX):
            return respond(request)
        path = request.url.path.removeprefix("/api")
        calls.append((request.method, path))
        if path == writer_path:
            writer_reads += 1
            if writer_reads == 5:
                now += timedelta(seconds=2)
        if path == preview_path:
            preview_reads += 1
            if actor_id is None:
                deadline = first_limit if preview_reads == 1 else confirmation_limit
                return httpx.Response(200, json=dict(preview, expires_at=deadline.isoformat()))
        if path == "/supplier-capacity" and int(request.url.params["actor_id"]) == actor_id:
            capacity_reads += 1
            deadline = first_limit if capacity_reads == 1 else confirmation_limit
            row = deepcopy(capacity_rows[actor_id])
            original, = row["windows"]
            window = (dict(original, observed_at=(deadline - STALE_AFTER).isoformat()) if limit == "window_age"
                      else dict(original, resets_at=deadline.isoformat()))
            row["windows"].append(window)
            return httpx.Response(200, json=dict(agents=[row]))
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, credential), 0)
        if expires:
            reason = "refresh_routing_preview" if actor_id is None else "refresh_capacity"
            with pytest.raises(Pause, match=f"^{reason}$") as denied:
                await tick(writer, clock=lambda: now)
            hold = denied.value
            assert hold.task == 31
            if actor_id is None:
                assert (hold.owner, hold.contact) == ("pm", None)
                assert "refresh the routing preview" in hold.corrective_action
            else:
                assert (hold.owner, hold.contact) == (selected_role, members[selected_role]["last_seen_at"])
                assert "Refresh the role's quota observations" in hold.corrective_action
            assert all(value not in str(vars(hold)) for value in (credential, writer.session.credential))
            assert calls[-1] == ("GET", writer_path)
            assert ("POST", "/agent/assignments") not in calls and not dispatched
        else:
            receipt = await tick(writer, clock=lambda: now)
            assert (receipt["action"], receipt["purpose"]) == ("assigned", purpose)
            assert calls.count(("POST", "/agent/assignments")) == 1 and len(dispatched) == 1
    assert writer_reads == (5 if expires else 6)
    assert preview_reads == 2
    assert capacity_reads == (0 if actor_id is None else 2)


@pytest.mark.parametrize("phase", ["activation", "poll"])
@pytest.mark.parametrize("status, principal_id, handoff", [
    pytest.param(200, 719_438_621_905, True, id="membership"),
    pytest.param(200, "719438621905", False, id="string-id"),
    pytest.param(200, True, False, id="bool-id"),
    pytest.param(200, 0, False, id="zero-id"),
    pytest.param(200, -1, False, id="negative-id"),
    pytest.param(401, 719_438_621_905, False, id="unauthenticated"),
    pytest.param(403, 719_438_621_905, False, id="forbidden"),
])
def test_pm_access_guidance_at_activation_and_during_poll(
    phase, status, principal_id, handoff, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    tasks = views[f"/iterations/{scope.iteration}/tasks"]
    task, = tasks
    if phase == "poll":
        tasks.clear()
    writer_path = "/agent/me/pm-harnesses"
    caps_path = "/agent/capabilities"
    installation, = views[writer_path]["installations"]
    pm = views["/agent/team-setup/status"]["members"][0]
    first_seen = datetime.fromisoformat(pm["last_seen_at"]) - timedelta(seconds=30)
    installation["last_seen_at"] = first_seen.isoformat()
    contact = (first_seen + timedelta(seconds=1)).isoformat()
    unverified = (first_seen + timedelta(seconds=2)).isoformat()
    detail, next_step = "private membership notice", "private server guidance"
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
        assert phase == "poll" and second_poll is None, "An access denial must stop the host immediately"
        second_poll = len(calls)
        installation["last_seen_at"] = contact
        tasks.append(task)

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
    hidden = [detail, next_step, notice["code"], credential, SESSION_PREFIX, first_seen.isoformat(), unverified]
    if handoff:
        assert f"Give the PM or workspace owner the principal ID {principal_id}." in hold["corrective_action"]
    else:
        assert "principal ID" not in hold["corrective_action"]
        hidden.append("719438621905")
    assert all(value not in output.out + output.err for value in hidden)
    assert ("POST", "/agent/assignments") not in calls and not dispatched
    if phase == "activation":
        assert len(results) == 1 and second_poll is None
        assert hold["owner"] == "operator" and hold.get("last_contact") is None
        expected_guidance = "project membership" if status == 200 else "PM credential, project access"
        assert expected_guidance in hold["corrective_action"]
        assert calls == [("GET", caps_path)]
        return

    first, _ = results
    assert first["action"] == "waiting"
    assert (hold["owner"], hold["task"]) == ("pm", None)
    assert (hold["last_contact"], hold["blocker_codes"]) == (contact, [])
    expected_guidance = "project membership" if status == 200 else "PM session, planning permission and project access"
    assert expected_guidance in hold["corrective_action"]
    assert second_poll is not None and calls[second_poll:] == [("GET", writer_path), ("GET", caps_path)]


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


@pytest.mark.parametrize("observation, direct_offset, next_poll, expected_offset", [
    pytest.param("shared", -1, "same", 0, id="older-installation-contact"),
    pytest.param("shared", None, "same", 0, id="unavailable-installation-contact"),
    pytest.param("shared", 1, "same", 1, id="newer-installation-contact"),
    pytest.param("legacy", -1, "same", -1, id="legacy-team-contact"),
    pytest.param("other_profile", None, "same", None, id="incompatible-team-observation"),
    pytest.param("shared", -1, "replacement", -1, id="replacement-writer"),
    pytest.param("shared", -1, "other_actor", None, id="incompatible-missing-row-identity"),
    pytest.param("shared", -1, "unconfirmed", None, id="unconfirmed-fence"),
])
async def test_missing_pm_row_retains_contact_confirmed_after_an_interrupted_poll(
    observation, direct_offset, next_poll, expected_offset,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    writer_path = "/agent/me/pm-harnesses"
    installation, = views[writer_path]["installations"]
    members = views["/agent/team-setup/status"]["members"]
    pm_row = members[0]
    pm = views["/agent/actors"][0]
    profile = pm["profile_id"]
    views[f"/team-member-profiles/{profile}"] = {}
    seen = datetime.fromisoformat(pm_row["last_seen_at"]) - timedelta(seconds=5)
    timestamps: dict[int | None, str | None] = {
        None: None,
        **{offset: (seen + timedelta(seconds=offset)).isoformat() for offset in (-1, 0, 1, 2)},
    }
    pm_row["last_seen_at"] = timestamps[0]
    pm["last_seen_at"] = timestamps[2]
    installation["last_seen_at"] = timestamps[-1] if direct_offset is not None else None
    if observation == "legacy":
        pm_row["pm_harness_sessions_required"] = False
    if observation == "other_profile":
        pm["profile_id"] += 1
    calls = []
    first_poll = True

    def trace(request):
        call = (request.method, request.url.path.removeprefix("/api"))
        calls.append(call)
        if call == ("GET", writer_path) and request.headers["X-Agent-API-Key"].startswith(SESSION_PREFIX):
            candidate_timeout = first_poll and calls[-2] == ("GET", "/agent/actors")
            confirmation_timeout = not first_poll and next_poll == "unconfirmed"
            if candidate_timeout or confirmation_timeout:
                raise httpx.ReadTimeout("private service timeout detail", request=request)
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match="^retry_read$") as interrupted:
            await tick(writer)
        assert interrupted.value.contact is None and not interrupted.value.role_details
        assert calls[-2:] == [("GET", "/agent/actors"), ("GET", writer_path)]

        first_poll = False
        second_poll_start = len(calls)
        members.remove(pm_row)
        installation["last_seen_at"] = timestamps[direct_offset]
        pm["profile_id"] = profile
        if next_poll == "other_actor":
            pm["id"] += 10
        if next_poll == "replacement":
            writer = replace(writer)
        reason = "retry_read" if next_poll == "unconfirmed" else "check_team_membership"
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await tick(writer)

    hold = denied.value
    assert (hold.task, hold.owner, hold.contact) == (
        (None, "runtime", None) if next_poll == "unconfirmed" else (31, "pm", timestamps[expected_offset])
    )
    if next_poll == "unconfirmed":
        assert calls[second_poll_start:] == [("GET", writer_path)]
    else:
        assert calls[second_poll_start:second_poll_start + 2] == [("GET", writer_path), ("GET", "/agent/capabilities")]
        assert calls[-2:] == [("GET", "/agent/actors"), ("GET", writer_path)]
    assert not hold.role_details
    assert [path for method, path in calls if method == "POST"] == [f"{writer_path}/{scope.installation}/activate"]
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


@pytest.mark.parametrize("feature, topology_read, reason, guidance", [
    pytest.param("actor-task-assignments", None, "check_routing_contract", None, id="actor-task-assignments"),
    pytest.param("reviewer-feasibility-v1", None, "check_routing_contract", None, id="reviewer-feasibility"),
    pytest.param("model-aware-routing-v1", None, "check_routing_contract", None, id="model-aware-routing"),
    pytest.param("model-aware-routing-v1", "ready", "check_routing_contract", None, id="recovered-topology"),
    pytest.param("model-aware-routing-v1", 503, "reconcile_server_state", "HTTP 503", id="topology-unavailable"),
    pytest.param("model-aware-routing-v1", "timeout", "retry_read", "service connectivity", id="topology-timeout"),
    pytest.param("model-aware-routing-v1", "invalid_json", "check_server_data", "valid JSON", id="topology-invalid-json"),
    pytest.param("model-aware-routing-v1", "non_object", "check_server_data", "valid JSON object", id="topology-non-object"),
    pytest.param("model-aware-routing-v1", 401, "check_access", "PM session", id="topology-unauthenticated"),
    pytest.param("model-aware-routing-v1", 403, "check_access", "project access", id="topology-forbidden"),
])
async def test_missing_routing_capability_holds_cold_and_repeated_polls(
    feature, topology_read, reason, guidance, tmp_path, monkeypatch, capsys,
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
    expected_contact = pm["last_seen_at"] if topology_read == "ready" else writer_contact
    caps = views[caps_path]
    caps["features"].remove(feature)
    private = "private routing contract detail"
    caps.update(detail=private, corrective_action=private, last_contact=unverified)
    caps["actor"]["last_seen_at"] = unverified
    routing = caps["model_aware_routing"]
    routing["blocker_codes"].append(private)
    if topology_read is not None:
        routing["effective_mode"] = "off"
        routing["blocker_codes"].append("model_aware_routing_topology_not_ready")
    credential = INSTALLATION_PREFIX + "c" * 64
    calls = []
    second_poll = None

    def trace(request):
        path = request.url.path.removeprefix("/api")
        calls.append((request.method, path))
        if path == team_path:
            if topology_read == "timeout":
                raise httpx.ReadTimeout(private, request=request)
            if topology_read == "invalid_json":
                return httpx.Response(200, content=private.encode())
            if topology_read == "non_object":
                return httpx.Response(200, json=[private, unverified])
            if isinstance(topology_read, int):
                return httpx.Response(topology_read, json=dict(last_contact=unverified, detail=private))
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
    holds = [json.loads(line) for line in output.out.splitlines()]
    terminal = reason == "check_access"
    assert len(holds) == (1 if terminal else 2)
    owner = {"check_access": "pm", "reconcile_server_state": "pm", "check_routing_contract": "operator"}.get(reason, "runtime")
    for hold in holds:
        assert (hold["action"], hold["reason"], hold["owner"], hold["task"]) == (
            "hold", reason, owner, None,
        )
        assert (hold["last_contact"], hold["blocker_codes"]) == (expected_contact, [])
        diagnostic = hold if guidance is None else hold["routing_summary"]
        assert (diagnostic["reason"], diagnostic["owner"], diagnostic["last_contact"], diagnostic["blocker_codes"]) == (
            "check_routing_contract", "operator", expected_contact, [],
        )
        assert f"restore the server's {feature} capability" in diagnostic["corrective_action"]
        if guidance is not None:
            assert guidance in hold["corrective_action"]
        assert "role_details" not in hold
    hidden = (private, credential, SESSION_PREFIX, unverified, older, "model_aware_routing_topology_not_ready")
    assert all(value not in output.out + output.err for value in hidden)
    reads = [("GET", writer_path), ("GET", caps_path)]
    if topology_read is not None:
        reads.append(("GET", team_path))
    assert (second_poll is None) == terminal
    assert calls[:second_poll] == [
        ("GET", caps_path), ("GET", f"/iterations/{scope.iteration}"), ("GET", writer_path),
        ("POST", f"{writer_path}/{scope.installation}/activate"), *reads,
    ]
    if not terminal:
        assert calls[second_poll:] == reads
    assert not dispatched


@pytest.mark.parametrize("feature", ["actor-task-assignments", "reviewer-feasibility-v1", "model-aware-routing-v1"])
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


@pytest.mark.parametrize("advertisement", ["withdrawn", "string", "mixed-list"])
async def test_assignment_capability_hold_at_confirmation_can_recover(advertisement, tmp_path, monkeypatch, capsys):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    writer_path = "/agent/me/pm-harnesses"
    caps_path = "/agent/capabilities"
    advertised = views[caps_path]["features"]
    features = {
        "withdrawn": [feature for feature in advertised if feature != "actor-task-assignments"],
        "string": " ".join(advertised),
        "mixed-list": [*advertised, None],
    }[advertisement]
    installation, = views[writer_path]["installations"]
    pm, *_ = views["/agent/team-setup/status"]["members"]
    installation["last_seen_at"] = pm["last_seen_at"]
    calls = []

    def trace(request):
        call = (request.method, request.url.path.removeprefix("/api"))
        calls.append(call)
        if call == ("GET", caps_path) and calls.count(call) == 3:
            return httpx.Response(200, json=dict(views[caps_path], features=features))
        return respond(request)

    async def next_poll(_):
        assert not args.once
        assert calls.count(("GET", "/tasks/31")) == 1
        assert calls[-2:] == [("GET", writer_path), ("GET", caps_path)]
        assert ("POST", "/agent/assignments") not in calls and not dispatched
        args.once = True

    args = coordinator_args(tmp_path, monkeypatch, scope, INSTALLATION_PREFIX + "c" * 64)
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))
    monkeypatch.setattr(asyncio, "sleep", next_poll)

    assert await host(args) == 0
    hold, assigned = map(json.loads, capsys.readouterr().out.splitlines())
    assert (hold["action"], hold["reason"], hold["owner"], hold["task"]) == (
        "hold", "check_routing_contract", "operator", None,
    )
    assert (hold["last_contact"], hold["blocker_codes"]) == (installation["last_seen_at"], [])
    assert "restore the server's actor-task-assignments capability" in hold["corrective_action"]
    assert (assigned["action"], assigned["task"]) == ("assigned", 31)
    assert calls.count(("POST", "/agent/assignments")) == len(dispatched) == 1


@pytest.mark.parametrize("feature", sorted(_DISPATCH_FEATURES))
@pytest.mark.parametrize("stage", ["selection", "confirmation"])
async def test_dispatch_requires_each_feature_for_the_pinned_roles(feature, stage):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    caps = views[_CAPABILITIES]
    assert len(caps["features"]) == 17 and set(caps["features"]) == _DISPATCH_FEATURES
    primary = views["/tasks/31"]
    alternate = add_earlier_leaf(views, 32)
    team_path = "/agent/team-setup/status"
    pm, worker, verifier = views[team_path]["members"]
    pm_seen = datetime.fromisoformat(pm["last_seen_at"])
    now = pm_seen + timedelta(seconds=1)
    worker["last_seen_at"] = (pm_seen - timedelta(seconds=2)).isoformat()
    verifier["last_seen_at"] = (pm_seen - timedelta(seconds=3)).isoformat()
    roles = [row for row, required in ((worker, WORKER_ROLE_FEATURES), (verifier, REVIEWER_ROLE_FEATURES))
             if feature in required]
    confirmed_read = stage == "confirmation"
    pm_gate = feature in _PM_DISPATCH_FEATURES
    withdraw_on = 3 if confirmed_read else 2
    caps_reads = 0
    calls = []

    def trace(request):
        nonlocal caps_reads
        path = request.url.path.removeprefix("/api")
        calls.append((request.method, path))
        if path == _CAPABILITIES:
            caps_reads += 1
            if caps_reads == withdraw_on:
                features = caps["features"].copy()
                features.remove(feature)
                return httpx.Response(200, json=dict(caps, features=features))
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        calls.clear()
        reason = "check_routing_contract" if pm_gate else "check_queue_capabilities"
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await tick(writer, clock=lambda: now)
        hold = denied.value
        assert caps_reads == withdraw_on
        assert hold.codes == []
        assert not hold.queue_holds
        if pm_gate:
            # A cold PM stop precedes any team contact and the installation has no timestamp.
            assert (hold.task, hold.owner, hold.contact) == (
                None, "operator", pm["last_seen_at"] if confirmed_read else None,
            )
            assert f"restore the server's {feature} capability" in hold.corrective_action
            assert ("in shadow mode" in hold.corrective_action) == (feature == "model-aware-routing-v1")
            assert hold.role_details == {}
        else:
            first, *others = roles
            assert (hold.task, hold.owner, hold.contact) == (primary["id"], first["role"], first["last_seen_at"])
            assert f"restore the server's {feature} capability advertisement" in hold.corrective_action
            assert f"for the {first['role']} queue before dispatch" in hold.corrective_action
            assert set(hold.role_details) == {row["role"] for row in others}
            for row in others:
                detail = hold.role_details[row["role"]]
                assert detail["last_contact"] == row["last_seen_at"] and detail["blocker_codes"] == []
                assert f"restore the server's {feature} capability advertisement" in detail["corrective_action"]
                assert f"for the {row['role']} queue before dispatch" in detail["corrective_action"]
        assert calls.count(("GET", team_path)) == int(confirmed_read) + int(not pm_gate)
        assert calls.count(("GET", "/agent/actors")) == calls.count(("GET", team_path))
        assert calls.count(("GET", "/supplier-capacity")) == 3 * int(confirmed_read)
        assert calls.count(("GET", "/agent/tasks/31/reviewer-feasibility")) == int(confirmed_read)
        assert [path for method, path in calls if method != "GET"] == [
            "/agent/tasks/31/routing-preview",
        ] * int(confirmed_read)
        assert not any(path.startswith((_WORK_QUEUE, _REVIEW_QUEUE)) for _, path in calls)
        assert ("GET", f"/tasks/{alternate['id']}") not in calls
        assert not dispatched and primary["claimed_by"] is alternate["claimed_by"] is None

        calls.clear()
        assigned = await tick(writer, clock=lambda: now)

    assert caps_reads == withdraw_on + 2
    assert (assigned["action"], assigned["task"], assigned["actor"]) == ("assigned", 31, 16)
    assert "queue_holds" not in assigned
    assert dispatched == [dict(task_id=31, actor_id=16, purpose="execution", expected_task_version=5,
                               reviewer_profile_id=27, team_member_id=13)]
    assert [path for method, path in calls if method != "GET"] == [
        "/agent/tasks/31/routing-preview", "/agent/tasks/31/routing-preview", "/agent/assignments",
    ]
    assert not any(path.startswith((_WORK_QUEUE, _REVIEW_QUEUE)) for _, path in calls)
    assert ("GET", f"/tasks/{alternate['id']}") not in calls
    assert primary["claimed_by"] is alternate["claimed_by"] is None


def _declare_alternate_worker_queue(team, worker):
    package = dict(worker["skill_package"], name="external-queue-worker")
    worker.update(actor_key="queue-worker", skill_package=package)
    required = ("my-work-v1", "complete-task-context", "atomic-begin-submit", "fenced-claims", "atomic-renew-v1",
                WORK_DELIVERY_LINKS_FEATURE)
    worker["handoff"] = AgentTeamRuntimeHandoff(
        topology_key=team["topology_key"], topology_revision=team["topology_revision"],
        actor_id=worker["actor_id"], actor_key=worker["actor_key"], role="worker",
        server_url="http://localhost", network_access=dict(mode="loopback_only", summary="Local queue"),
        required_server_features=required, skill_package=package, profile_key=worker["profile_key"],
        profile_revision="current", model_binding_revisions=worker["binding_revisions"],
        supported_assignment_modes=("execution",), runtime_instance_id="queue-worker",
        startup_instructions=("Listen on the assigned queue.",), credential_ref="runtime-store/queue-worker",
    ).model_dump(mode="json")
    return required


async def test_dispatch_uses_alternate_queue_handoff_features():
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    team = views["/agent/team-setup/status"]
    worker = team["members"][1]
    required = _declare_alternate_worker_queue(team, worker)
    advertised = _PM_DISPATCH_FEATURES.union(REVIEWER_ROLE_FEATURES, required)
    features = views[_CAPABILITIES]["features"] = sorted(advertised - {WORK_DELIVERY_LINKS_FEATURE})
    assert WORKER_ROLE_FEATURES - advertised
    calls = []

    def trace(request):
        calls.append((request.method, request.url.path.removeprefix("/api")))
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        calls.clear()
        with pytest.raises(Pause, match="^check_queue_capabilities$") as denied:
            await tick(writer)
        hold = denied.value
        assert (hold.owner, hold.contact, hold.role_details) == ("worker", worker["last_seen_at"], {})
        assert f"restore the server's {WORK_DELIVERY_LINKS_FEATURE} capability advertisement" in hold.corrective_action
        assert all(method == "GET" for method, _ in calls) and not dispatched
        features.append(WORK_DELIVERY_LINKS_FEATURE)
        assigned = await tick(writer)

    assert (assigned["action"], assigned["task"], assigned["actor"]) == ("assigned", 31, worker["actor_id"])
    assert calls.count(("POST", "/agent/assignments")) == len(dispatched) == 1
    assert dispatched[0]["reviewer_profile_id"] == 27
    assert not any(path.startswith((_WORK_QUEUE, _REVIEW_QUEUE)) for _, path in calls)
    assert views["/tasks/31"]["claimed_by"] is None


def mixed_queue_workspace(*, include_earlier=True):
    scope, views, capacity_rows, dispatched, respond = workspace()
    team = views["/agent/team-setup/status"]
    worker = team["members"][1]
    seen = datetime.fromisoformat(worker["last_seen_at"])
    pinned = dict(deepcopy(worker), actor_id=26, actor_key="pinned-worker", profile_key="pinned-profile",
                  last_seen_at=(seen - timedelta(seconds=2)).isoformat())
    team["members"].append(pinned)
    peer = dict(deepcopy(views["/agent/actors"][1]), id=26, profile_id=36)
    peer["eligible_model_bindings"][0].update(id=56, model_catalog_id=26)
    views["/agent/actors"].append(peer)
    capacity_rows[26] = dict(capacity_rows[16], actor_id=26, catalog_entry_id=26)
    if include_earlier:
        first = add_earlier_leaf(views, 30)
        first["routing_check"]["assignee_profile_id"] = 36
        first["assignee"]["id"] = 14
        views["/agent/tasks/30/reviewer-feasibility"].update(executor_actor_id=26, executor_binding_id=56)
        views["/agent/tasks/30/routing-preview"]["eligible_candidates"][0].update(
            actor_id=26, profile_id=36, model_binding_id=56,
        )
    required = _declare_alternate_worker_queue(team, worker)
    views[_CAPABILITIES]["features"] = sorted(_DISPATCH_FEATURES.union(required))
    missing = "agent-discovery-triage-v1"
    assert missing in WORKER_ROLE_FEATURES and missing not in required
    return scope, views, capacity_rows, dispatched, respond


@pytest.mark.parametrize("case,task_reads,candidates", [
    pytest.param("all_features", [30, 30], [30, 30], id="both-leaves-all-features"),
    pytest.param("alternate_only", [31, 31], [31, 31], id="alternate-leaf-withdrawal"),
    pytest.param("mixed", [30, 31, 30, 31], [31, 31], id="both-leaves-withdrawal"),
    pytest.param("restored", [30, 31, 30], [31, 30], id="changed-selection-on-confirmation"),
])
async def test_dispatch_mixed_queue_contracts(case, task_reads, candidates):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = mixed_queue_workspace(include_earlier=case != "alternate_only")
    features = views[_CAPABILITIES]["features"]
    _, worker, _, pinned = views["/agent/team-setup/status"]["members"]
    seen = datetime.fromisoformat(worker["last_seen_at"])
    missing = "agent-discovery-triage-v1"
    if case != "all_features":
        features.remove(missing)
    calls = []
    caps_reads = 0
    previews = []
    feasibility = []
    capacity_reads = []

    def trace(request):
        nonlocal caps_reads
        path = request.url.path.removeprefix("/api")
        calls.append((request.method, path))
        if path == _CAPABILITIES:
            caps_reads += 1
            if case == "restored" and caps_reads == 3:
                features.append(missing)
        if path.endswith("/routing-preview"):
            preview = json.loads(request.content)
            previews.append((
                preview["focus_actor_id"], preview["focus_model_binding_id"], preview["reviewer_profile_id"],
            ))
        if path.endswith("/reviewer-feasibility"):
            params = request.url.params
            feasibility.append(tuple(int(params[key]) for key in (
                "executor_actor_id", "executor_binding_id", "reviewer_profile_id",
            )))
        if path == "/supplier-capacity":
            capacity_reads.append(int(request.url.params["actor_id"]))
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        calls.clear()
        if case == "restored":
            with pytest.raises(Pause, match="^refresh_selection$") as changed:
                await tick(writer, clock=lambda: seen + timedelta(seconds=1))
            assert not changed.value.queue_holds
        else:
            assigned = await tick(writer, clock=lambda: seen + timedelta(seconds=1))
            assert (assigned["action"], assigned["task"], assigned["actor"]) == (
                "assigned", candidates[0], 26 if case == "all_features" else 16,
            )
            if case == "mixed":
                assert assigned["queue_holds"] == [dict(
                    task=30, reason="check_queue_capabilities", owner="worker", last_contact=pinned["last_seen_at"],
                    blocker_codes=[], corrective_action=(
                        f"Have the operator restore the server's {missing} capability advertisement "
                        "for the worker queue before dispatch."
                    ),
                )]
            else:
                assert "queue_holds" not in assigned

    assert caps_reads == 3
    assert [path for method, path in calls if method == "GET" and path in ("/tasks/30", "/tasks/31")] == [
        f"/tasks/{task}" for task in task_reads
    ]
    assert [path for method, path in calls if method == "GET" and path.endswith("/reviewer-feasibility")] == [
        f"/agent/tasks/{task}/reviewer-feasibility" for task in candidates
    ]
    gate_reads = [path for method, path in calls
                  if method == "GET" and path.endswith(("/approvals", "/routing-assessment"))]
    assert gate_reads == [
        path for task in candidates
        for path in (f"/tasks/{task}/approvals", f"/agent/planning/tasks/{task}/routing-assessment")
    ]
    assert capacity_reads == [actor for task in candidates for actor in (15, 26 if task == 30 else 16, 17)]
    assert previews == feasibility == [(26, 56, 27) if task == 30 else (16, 46, 27) for task in candidates]
    expected_posts = [f"/agent/tasks/{task}/routing-preview" for task in candidates]
    if case == "restored":
        assert not dispatched
    else:
        expected_posts.append("/agent/assignments")
        assert dispatched == [dict(
            task_id=candidates[0], actor_id=26 if case == "all_features" else 16, purpose="execution",
            expected_task_version=5, reviewer_profile_id=27, team_member_id=14 if case == "all_features" else 13,
        )]
    assert [path for method, path in calls if method != "GET"] == expected_posts
    assert not any(path.startswith((_WORK_QUEUE, _REVIEW_QUEUE)) for _, path in calls)
    assert all(task["claimed_by"] is None and not task["agent_working"] for task in views["/iterations/9/tasks"])


@pytest.mark.parametrize("scenario,passes,primary,queued_task,written_task,loop", [
    pytest.param("stable-pinned", ("pinned", "pinned"), None, None, 30, "sleep"),
    pytest.param("stable-alternate", ("alternate", "alternate"), None, 30, 31, "sleep"),
    pytest.param("confirmation-withdrawal", ("pinned", "alternate"), "refresh_selection", 30, None, "sleep"),
    pytest.param("confirmation-restoration", ("alternate", "pinned"), "refresh_selection", None, None, "sleep"),
    pytest.param("empty-confirmation", ("alternate", "empty"), "refresh_selection", None, None, "sleep"),
    pytest.param("role-access", ("role-stop",), "check_role_access", 30, None, None),
    pytest.param("two-queue-holds", ("role-stop",), "check_queue_capabilities", 31, None, None),
    pytest.param("denied-read", ("task-stop",), "check_access", 30, None, "stop"),
    pytest.param("timed-out-read", ("task-stop",), "retry_read", 30, None, "sleep"),
    pytest.param("capacity", ("capacity-stop",), "check_capacity_units", 30, None, None),
    pytest.param("changed-version", ("alternate", "alternate"), "refresh_selection", 30, None, None),
    pytest.param("uncertain-preview", ("alternate",), "reconcile_write", 30, None, None),
    pytest.param("lost-assignment", ("alternate", "alternate"), "reconcile_write", 30, 31, "stop"),
    pytest.param("bad-receipt", ("alternate", "alternate"), "reconcile_assignment", 30, 31, "stop"),
    pytest.param("receipt-then-timeout", ("alternate", "alternate"), "retry_read", 30, 31, "sleep"),
    pytest.param("changed-feature", ("alternate", "alternate"), None, 30, 31, None),
    pytest.param("invalidated-writer", ("alternate", "alternate"), "writer_changed", None, None, None),
    pytest.param("conflicting-recipient", ("alternate", "alternate"), None, 30, 31, None),
    pytest.param("replacement-writer", ("pinned", "alternate"), "refresh_selection", 30, None, None),
])
async def test_host_finalizes_current_queue_diagnostics(
    scenario, passes, primary, queued_task, written_task, loop, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    writer_path = "/agent/me/pm-harnesses"
    team_path = "/agent/team-setup/status"
    tasks_path = "/iterations/9/tasks"
    assignment_path = "/agent/assignments"
    missing, other_missing = "agent-discovery-triage-v1", "work-etag-v1"
    private = "PRIVATE_RAW_DIAGNOSTIC"
    withdrawal = {
        "stable-pinned": (), "confirmation-withdrawal": (2,), "confirmation-restoration": (1,),
        "empty-confirmation": (1,), "replacement-writer": (2,),
    }.get(scenario, (1, 2))
    request_stage = {
        "uncertain-preview": "routing_preview", "lost-assignment": "assignment_request",
        "bad-receipt": "assignment_request", "receipt-then-timeout": "assignment_receipt",
    }.get(scenario)

    def candidate_calls(task, actor):
        return [("GET", f"/supplier-capacity?actor_id={a}") for a in (15, actor, 17)] + [
            ("GET", "/agent/planning/iterations/9/readiness"), ("GET", f"/tasks/{task}/approvals"),
            ("GET", f"/agent/planning/tasks/{task}/routing-assessment"),
            ("GET", f"/agent/tasks/{task}/reviewer-feasibility"), ("POST", f"/agent/tasks/{task}/routing-preview"),
        ]

    selection_start = [("GET", path) for path in (writer_path, _CAPABILITIES, "/iterations/9", "/projects/4", tasks_path)]
    earlier = [("GET", path) for path in ("/tasks/30", team_path, "/agent/actors", writer_path)]
    later = [("GET", path) for path in ("/tasks/31", team_path, "/agent/actors", writer_path)]
    scans = {
        "pinned": earlier + candidate_calls(30, 26), "alternate": earlier + later + candidate_calls(31, 16),
        "empty": [], "role-stop": earlier + later, "task-stop": earlier + later[:1],
        "capacity-stop": earlier + later + candidate_calls(31, 16)[:2],
    }
    expected_calls = [call for scan in passes for call in selection_start + scans[scan]]
    if written_task or scenario == "invalidated-writer":
        expected_calls.append(("GET", writer_path))
    if written_task:
        expected_calls.append(("POST", assignment_path))
        if scenario not in {"lost-assignment", "bad-receipt"}:
            expected_calls.append(("GET", writer_path))

    class FirstSleep(Exception):
        pass

    once_output = None
    for once in (True,) if loop is None else (True, False):
        scope, views, capacity_rows, dispatched, respond = mixed_queue_workspace()
        pm, worker, _, pinned = views[team_path]["members"]
        now = datetime.fromisoformat(pm["last_seen_at"]) + timedelta(seconds=1)
        newer = (now - timedelta(seconds=2)).isoformat()
        peer = views["/agent/actors"][-1]
        if scenario == "role-access":
            views["/agent/actors"][1]["project_access"] = False
        if scenario == "two-queue-holds":
            views["/tasks/31"]["routing_check"]["assignee_profile_id"] = 36
            views["/tasks/31"]["assignee"]["id"] = 14
        if scenario == "capacity":
            capacity_rows[16]["available_units"] = "0"

        state = views[writer_path]
        replacement = replace(scope, installation="2" * 32)
        activation_calls, calls, sleeps = [], [], []
        credentials = set()
        phase = -1
        leaf = None
        clean = False

        def trace(request):
            nonlocal phase, leaf
            path = request.url.path.removeprefix("/api")
            credential = request.headers["X-Agent-API-Key"]
            credentials.add(credential)
            if credential.startswith(SESSION_PREFIX):
                query = f"?actor_id={request.url.params['actor_id']}" if path == "/supplier-capacity" else ""
                calls.append((request.method, path + query))
            else:
                activation_calls.append((request.method, path))
            if path == _CAPABILITIES:
                phase += 1
                if not clean and phase in withdrawal:
                    caps = views[path]
                    absent = other_missing if scenario == "changed-feature" and phase == 2 else missing
                    return httpx.Response(200, json=dict(caps, features=[f for f in caps["features"] if f != absent]))
            if path == tasks_path and phase == 2:
                if scenario == "empty-confirmation":
                    return httpx.Response(200, json=[])
                if scenario == "changed-version":
                    views["/tasks/31"]["version"] = 6
                    views["/agent/planning/tasks/31/routing-assessment"]["assessment"]["task_version"] = 6
                    feasibility = views["/agent/tasks/31/reviewer-feasibility"]
                    feasibility["task_version"] = 6
                    feasibility["revisions"]["task"] = "6"
                    views["/agent/tasks/31/routing-preview"].update(current_task_version=6, assessment_task_version=6)
            if path in {"/tasks/30", "/tasks/31"}:
                leaf = path
                if path == "/tasks/31" and scenario == "denied-read":
                    return httpx.Response(403, json={"detail": private})
                if path == "/tasks/31" and scenario == "timed-out-read":
                    raise httpx.ReadTimeout(private, request=request)
            if path == "/agent/actors" and phase == 2:
                if scenario == "changed-feature" and leaf == "/tasks/31":
                    peer["last_seen_at"] = newer
                if scenario == "conflicting-recipient":
                    peer["last_seen_at"] = newer
                    if leaf == "/tasks/31":
                        return httpx.Response(200, json=[*views[path], dict(peer, id=28, name=private)])
            if path.endswith("/reviewer-feasibility"):
                assert request.url.params["executor_actor_id"] == ("26" if leaf == "/tasks/30" else "16")
                assert request.url.params["reviewer_profile_id"] == "27"
            if path.endswith("/routing-preview"):
                body = json.loads(request.content)
                assert body["focus_actor_id"] == (26 if leaf == "/tasks/30" else 16)
                assert body["reviewer_profile_id"] == 27
                if scenario == "uncertain-preview":
                    raise httpx.ReadTimeout(private, request=request)
            if path == assignment_path and scenario in {"lost-assignment", "bad-receipt"}:
                respond(request)
                if scenario == "lost-assignment":
                    raise httpx.ReadTimeout(private, request=request)
                return httpx.Response(201, json={"detail": private})
            if path == writer_path and scenario == "receipt-then-timeout" and dispatched:
                raise httpx.ReadTimeout(private, request=request)
            if path == writer_path and scenario == "invalidated-writer" and calls == expected_calls:
                state["generation"] += 1
            if clean and path == f"{writer_path}/{replacement.installation}/activate":
                assert json.loads(request.content)["expected_generation"] == 1
                state.update(active_installation_id=replacement.installation, generation=2)
                return httpx.Response(200, json=dict(installation_id=replacement.installation, generation=2,
                                                     expires_at=state["expires_at"]))
            return respond(request)

        async def first_sleep(interval):
            sleeps.append(interval)
            raise FirstSleep

        async def timed_tick(writer):
            return await tick(writer, clock=lambda: now)

        client_class = httpx.AsyncClient
        with monkeypatch.context() as patches:
            args = coordinator_args(tmp_path, patches, scope, INSTALLATION_PREFIX + "e" * 64)
            args.once = once
            patches.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))
            patches.setattr("app.cli.iteration_coordinator.tick", timed_tick)
            patches.setattr(asyncio, "sleep", first_sleep)
            if not once and loop == "sleep":
                with pytest.raises(FirstSleep):
                    await host(args)
                assert sleeps == [args.interval]
            else:
                assert await host(args) == (2 if primary else 0)
                assert not sleeps
            raw = capsys.readouterr().out
            output = json.loads(raw)
            comparable = {key: value for key, value in output.items() if key not in {"at", "last_contact", "queue_holds"}}
            if once:
                once_output = comparable
            else:
                assert comparable == once_output
            assert activation_calls == [
                ("GET", _CAPABILITIES), ("GET", "/iterations/9"), ("GET", writer_path),
                ("POST", f"{writer_path}/{scope.installation}/activate"),
            ]
            assert calls == expected_calls
            assert len(dispatched) == calls.count(("POST", assignment_path)) == int(written_task is not None)
            if written_task:
                assert dispatched == [dict(task_id=written_task, actor_id=26 if written_task == 30 else 16,
                                           team_member_id=14 if written_task == 30 else 13, purpose="execution",
                                           expected_task_version=5, reviewer_profile_id=27)]
            assert not any(value in raw for value in (private, "runtime-store/queue-worker", *credentials))
            assert (output["project"], output["iteration"], output["pm"], output["host"], output["generation"]) == (
                scope.project, scope.iteration, scope.pm, scope.installation, 1,
            )

            if primary:
                owner, task, contact = {
                    "check_role_access": ("worker", 31, worker["last_seen_at"]),
                    "check_queue_capabilities": ("worker", 30, pinned["last_seen_at"]),
                    "check_access": ("pm", 31, pm["last_seen_at"]),
                    "check_capacity_units": ("worker", 31, worker["last_seen_at"]),
                    "refresh_selection": ("pm", None, None), "writer_changed": ("operator", None, None),
                    "reconcile_write": ("runtime", 31 if scenario == "uncertain-preview" else None, None),
                    "reconcile_assignment": ("pm", None, None),
                    "retry_read": ("runtime", None if written_task else 31, None),
                }[primary]
                assert (output["action"], output["reason"], output["owner"], output["task"],
                        output["last_contact"], output["blocker_codes"]) == ("hold", primary, owner, task, contact, [])
                guidance = {
                    "refresh_selection": "select again on a new poll before dispatch",
                    "check_queue_capabilities": f"restore the server's {missing} capability",
                    "check_role_access": "check project access, required scopes and team topology",
                    "check_access": "verify the PM session, planning permission and project access",
                    "check_capacity_units": "check the role's remaining quota and allocation",
                    "retry_read": "observed assignment receipt" if written_task else "retry the interrupted read",
                }.get(primary)
                if guidance:
                    assert guidance in output["corrective_action"]
            else:
                assert {k: output[k] for k in ("action", "task", "actor", "assignment", "version", "purpose")} == dict(
                    action="assigned", task=written_task, actor=26 if written_task == 30 else 16,
                    assignment=19, version=5, purpose="execution",
                )
            assert not {"role_details", "routing_summary", "prior_team_details"}.intersection(output)
            if queued_task is None:
                assert "queue_holds" not in output and pinned["last_seen_at"] not in raw
            else:
                feature = other_missing if scenario == "changed-feature" else missing
                seen = {"changed-feature": newer, "conflicting-recipient": None}.get(scenario, pinned["last_seen_at"])
                assert output["queue_holds"] == [dict(
                    task=queued_task, owner="worker", reason="check_queue_capabilities", last_contact=seen,
                    blocker_codes=[], corrective_action=(f"Have the operator restore the server's {feature} capability "
                                                         "advertisement for the worker queue before dispatch."),
                )]
                if scenario in {"changed-feature", "conflicting-recipient"}:
                    assert pinned["last_seen_at"] not in raw
                if scenario == "changed-feature":
                    assert missing not in raw
                if scenario == "conflicting-recipient":
                    assert newer not in raw
            if request_stage:
                assert output["request_stage"] == request_stage
                assert "reconcile" in output["corrective_action"].lower()
            else:
                assert "request_stage" not in output
            if scenario == "receipt-then-timeout":
                assert output["assignment_receipt"] == {"assignment": 19, "task": 31}
            else:
                assert "assignment_receipt" not in output

            if scenario == "replacement-writer":
                clean = True
                state["installations"].append(dict(state["installations"][0], id=replacement.installation))
                args = coordinator_args(tmp_path, patches, replacement, INSTALLATION_PREFIX + "f" * 64,
                                        generation=1, handover=True)
                args.once = True
                activation_calls.clear()
                calls.clear()
                assert await host(args) == 0
                clean_raw = capsys.readouterr().out
                assigned = json.loads(clean_raw)
                assert (assigned["action"], assigned["task"], assigned["actor"], assigned["assignment"],
                        assigned["host"], assigned["generation"]) == ("assigned", 30, 26, 19, replacement.installation, 2)
                assert "queue_holds" not in assigned
                assert activation_calls == [
                    ("GET", _CAPABILITIES), ("GET", "/iterations/9"), ("GET", writer_path),
                    ("POST", f"{writer_path}/{replacement.installation}/activate"),
                ]
                assert calls == (selection_start + scans["pinned"]) * 2 + [
                    ("GET", writer_path), ("POST", assignment_path), ("GET", writer_path),
                ]
                assert dispatched == [dict(task_id=30, actor_id=26, team_member_id=14, purpose="execution",
                                           expected_task_version=5, reviewer_profile_id=27)]
                assert not any(value in clean_raw for value in (private, missing, pinned["last_seen_at"], *credentials))

            assert all(task["claimed_by"] is None and not task["agent_working"] for task in views[tasks_path])


@pytest.mark.parametrize("role, feature", [("worker", "my-work-v1"), ("verifier", "verification-v1")])
@pytest.mark.parametrize("stage", ["selection", "confirmation"])
@pytest.mark.parametrize("current_contact", [True, False], ids=["current-contact", "omitted-contact"])
async def test_queue_capability_withdrawal_holds_dispatch_until_restored(role, feature, stage, current_contact):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    team_path = "/agent/team-setup/status"
    member = next(row for row in views[team_path]["members"] if row["role"] == role)
    seen = member["last_seen_at"]
    now = datetime.fromisoformat(seen) + timedelta(seconds=1)
    alternate = add_earlier_leaf(views, 32)
    caps = views[_CAPABILITIES]
    completed_passes = int(stage == "confirmation")
    withdraw_on = 2 + completed_passes
    caps_reads = 0
    calls = []

    def trace(request):
        nonlocal caps_reads
        path = request.url.path.removeprefix("/api")
        calls.append((request.method, path))
        if path == _CAPABILITIES:
            caps_reads += 1
            if caps_reads == withdraw_on:
                features = caps["features"].copy()
                features.remove(feature)
                return httpx.Response(200, json=dict(caps, features=features))
        if caps_reads == withdraw_on:
            if path == "/agent/actors" and current_contact:
                actors = deepcopy(views[path])
                next(actor for actor in actors if actor["role"] == role)["last_seen_at"] = now.isoformat()
                return httpx.Response(200, json=actors)
            if path == team_path and not current_contact:
                team = deepcopy(views[team_path])
                next(row for row in team["members"] if row["role"] == role).pop("last_seen_at")
                return httpx.Response(200, json=team)
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        calls.clear()
        with pytest.raises(Pause, match="^check_queue_capabilities$") as denied:
            await tick(writer, clock=lambda: now)
        hold = denied.value
        assert (hold.task, hold.owner) == (31, role)
        expected_contact = seen if completed_passes else None
        if current_contact:
            expected_contact = now.isoformat()
        assert hold.contact == expected_contact
        assert f"restore the server's {feature} capability advertisement" in hold.corrective_action
        assert f"{role} queue before dispatch" in hold.corrective_action
        assert caps_reads == withdraw_on
        assert [path for method, path in calls if method == "POST"] == [
            "/agent/tasks/31/routing-preview",
        ] * completed_passes
        assert not any(path.startswith((_WORK_QUEUE, _REVIEW_QUEUE)) for _, path in calls)
        assert ("GET", f"/tasks/{alternate['id']}") not in calls
        assert not dispatched and views["/tasks/31"]["claimed_by"] is None

        assigned = await tick(writer, clock=lambda: now)

    assert caps_reads == withdraw_on + 2
    assert (assigned["action"], assigned["task"], assigned["actor"]) == ("assigned", 31, 16)
    assert calls.count(("POST", "/agent/assignments")) == len(dispatched) == 1
    assert dispatched[0]["reviewer_profile_id"] == 27


@pytest.mark.parametrize("stage,occurrence", [("activation", 1), ("selection", 2), ("confirmation", 3)])
@pytest.mark.parametrize("issue,reason,guidance", [
    ("contract", "check_routing_contract", "workchord-agent/v1"),
    ("malformed_scopes", "check_routing_contract", "authenticated PM actor's scopes"),
    ("inconsistent_scopes", "check_routing_contract", "authenticated PM actor's scopes"),
    ("planning:read", "check_access", "planning:read"),
    ("assignments:write", "check_access", "assignments:write"),
])
async def test_pm_capabilities_stop_before_protected_operations(stage, occurrence, issue, reason, guidance):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    writer_path = "/agent/me/pm-harnesses"
    contact = views["/agent/team-setup/status"]["members"][0]["last_seen_at"]
    views[writer_path]["installations"][0]["last_seen_at"] = contact
    private = "private capability detail"
    caps = dict(deepcopy(views[_CAPABILITIES]), detail=private)
    caps["actor"]["last_seen_at"] = "2024-02-01T00:00:00+00:00"
    if issue == "contract":
        caps["api_contract"] = "workchord-agent/v0"
    elif issue == "malformed_scopes":
        caps["scopes"] = [*caps["scopes"], {"detail": private}]
    else:
        caps["actor"]["scopes"].remove("assignments:write" if issue == "inconsistent_scopes" else issue)
        if issue != "inconsistent_scopes":
            caps["scopes"].remove(issue)

    calls = []

    def trace(request):
        call = (request.method, request.url.path.removeprefix("/api"))
        calls.append(call)
        if call == ("GET", _CAPABILITIES) and calls.count(call) == occurrence:
            return httpx.Response(200, json=caps)
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        connection = Connection(http, INSTALLATION_PREFIX + "c" * 64)
        if stage == "activation":
            with pytest.raises(Pause, match=f"^{reason}$") as denied:
                await activate(scope, connection, 0)
            assert calls == [("GET", _CAPABILITIES)]
        else:
            writer = await activate(scope, connection, 0)
            with pytest.raises(Pause, match=f"^{reason}$") as denied:
                await tick(writer)
            completed_passes = int(stage == "confirmation")
            assert calls.count(("GET", "/agent/tasks/31/reviewer-feasibility")) == completed_passes
            assert calls.count(("POST", "/agent/tasks/31/routing-preview")) == completed_passes
            assert calls[-2:] == [("GET", writer_path), ("GET", _CAPABILITIES)]
        hold = denied.value
        assert hold.contact == (None if stage == "activation" else contact)
        assert guidance in hold.corrective_action
        assert all(value not in str(vars(hold)) for value in (
            private, "workchord-agent/v0", caps["actor"]["last_seen_at"],
        ))
        assert ("POST", "/agent/assignments") not in calls and not dispatched
        assert "planning:read" in views["/agent/actors"][0]["scopes"]
        assert "assignments:write" in views["/agent/actors"][0]["scopes"]

        if stage == "activation":
            writer = await activate(scope, connection, 0)
        assert (await tick(writer))["action"] == "assigned"
    assert len(dispatched) == 1


@pytest.mark.parametrize("stage,occurrence", [("selection", 2), ("confirmation", 3)])
@pytest.mark.parametrize("section,changes,guidance", [
    pytest.param(None, {"api_contract": "workchord-agent/v0"}, "workchord-agent/v1", id="api-contract"),
    pytest.param(None, {"scopes": None}, "authenticated PM actor's scopes", id="malformed-scopes"),
    pytest.param(None, {"access_notice": {"code": "other_notice", "principal_id": 719_438_621_905}},
                 "active PM identity", id="unrelated-notice"),
    pytest.param("actor", {"enabled": False}, "active PM identity", id="disabled-pm"),
    pytest.param("actor", {"role": "worker"}, "active PM identity", id="wrong-role"),
    pytest.param("actor", {"id": 18}, "active PM identity", id="different-pm"),
    pytest.param("actor", {"lifecycle_state": "disabled"}, "active PM identity", id="inactive-pm"),
])
async def test_incompatible_pm_capabilities_stop_host(
    stage, occurrence, section, changes, guidance, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    writer_path = "/agent/me/pm-harnesses"
    installation, = views[writer_path]["installations"]
    pm, *_ = views["/agent/team-setup/status"]["members"]
    contact = installation["last_seen_at"] = pm["last_seen_at"]
    pm["last_seen_at"] = (datetime.fromisoformat(contact) - timedelta(seconds=1)).isoformat()
    unverified = "2025-01-02T03:04:05+00:00"
    private = "private PM capability detail"
    caps = dict(deepcopy(views[_CAPABILITIES]), detail=private, last_contact=unverified)
    caps["actor"]["last_seen_at"] = unverified
    (caps[section] if section else caps).update(changes)
    calls = []

    def trace(request):
        call = (request.method, request.url.path.removeprefix("/api"))
        calls.append(call)
        if call == ("GET", _CAPABILITIES) and calls.count(call) == occurrence:
            return httpx.Response(200, json=caps)
        return respond(request)

    async def unexpected_poll(_):
        pytest.fail("An incompatible PM capability response must stop the host")

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))
    monkeypatch.setattr(asyncio, "sleep", unexpected_poll)

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    assert (hold["action"], hold["reason"], hold["owner"], hold["task"]) == (
        "hold", "check_routing_contract", "operator", None,
    )
    verified_pm_contact = contact if section is None and "access_notice" not in changes else None
    assert (hold["last_contact"], hold["blocker_codes"]) == (verified_pm_contact, [])
    assert guidance in hold["corrective_action"] and "role_details" not in hold
    hidden = [private, unverified, credential, SESSION_PREFIX, "workchord-agent/v0", pm["last_seen_at"],
              "other_notice", "719438621905"]
    if verified_pm_contact is None:
        hidden.append(contact)
    assert all(value not in output.out + output.err for value in hidden)
    assert calls.count(("GET", _CAPABILITIES)) == occurrence
    assert calls[-2:] == [("GET", writer_path), ("GET", _CAPABILITIES)]
    assert calls.count(("GET", "/agent/tasks/31/reviewer-feasibility")) == int(stage == "confirmation")
    assert calls.count(("POST", "/agent/tasks/31/routing-preview")) == int(stage == "confirmation")
    assert ("POST", "/agent/assignments") not in calls and not dispatched


@pytest.mark.parametrize("stage,occurrence", [("activation", 1), ("selection", 2), ("confirmation", 3)])
@pytest.mark.parametrize("failure,reason,guidance", [
    (503, "reconcile_server_state", "HTTP 503"),
    ("timeout", "retry_read", "connectivity"),
    ("invalid_json", "check_server_data", "valid JSON"),
    ("non_object_json", "check_server_data", "valid JSON object"),
])
def test_unreadable_pm_capabilities_stop_host(stage, occurrence, failure, reason, guidance, tmp_path, monkeypatch, capsys):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    writer_path = "/agent/me/pm-harnesses"
    installations = views[writer_path]["installations"]
    installation, = installations
    pm, *_ = views["/agent/team-setup/status"]["members"]
    contact = installation["last_seen_at"] = pm["last_seen_at"]
    pm["last_seen_at"] = (datetime.fromisoformat(contact) - timedelta(seconds=1)).isoformat()
    unverified = "2025-01-02T03:04:05+00:00"
    installations.append(dict(installation, id="2" * 32, last_seen_at=unverified))
    private = "private capability read detail"
    calls = []

    def trace(request):
        call = (request.method, request.url.path.removeprefix("/api"))
        calls.append(call)
        if call == ("GET", _CAPABILITIES) and calls.count(call) == occurrence:
            if failure == "timeout":
                raise httpx.ReadTimeout(private, request=request)
            if failure == "invalid_json":
                return httpx.Response(200, text=private)
            if failure == "non_object_json":
                return httpx.Response(200, json=[dict(detail=private, last_contact=unverified)])
            return httpx.Response(failure, json=dict(detail=private, last_contact=unverified, corrective_action=private))
        return respond(request)

    async def unexpected_poll(_):
        pytest.fail("An unreadable capability response must stop the host")

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))
    monkeypatch.setattr(asyncio, "sleep", unexpected_poll)

    assert coordinate(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    assert (hold["action"], hold["reason"], hold["owner"]) == ("hold", reason, "operator")
    assert hold.get("last_contact") == (None if stage == "activation" else contact)
    assert "PM capability read" in hold["corrective_action"] and guidance in hold["corrective_action"]
    assert all(value not in output.out + output.err for value in (private, unverified, credential, SESSION_PREFIX))
    last_reads = [("GET", _CAPABILITIES)]
    if stage != "activation":
        last_reads.insert(0, ("GET", writer_path))
    assert calls[-len(last_reads):] == last_reads
    assert calls.count(("GET", "/agent/tasks/31/reviewer-feasibility")) == int(stage == "confirmation")
    assert ("POST", "/agent/assignments") not in calls and not dispatched


async def test_activation_requires_the_pm_harness_write_scope():
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, _, respond = workspace()
    caps = views[_CAPABILITIES]
    caps["actor"]["scopes"].remove("planning:write")
    caps["scopes"].remove("planning:write")
    calls = []

    def trace(request):
        calls.append((request.method, request.url.path))
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        with pytest.raises(Pause, match="^check_access$") as denied:
            await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
    assert "planning:write" in denied.value.corrective_action
    assert calls == [("GET", f"/api{_CAPABILITIES}")]


@pytest.mark.parametrize("role,read_scope", [
    ("worker", "assignments:read"), ("worker", "tasks:read"),
    ("verifier", "verification:read"), ("verifier", "assignments:read"), ("verifier", "tasks:read"),
])
async def test_selected_role_requires_a_supported_queue_or_context_read_scope(role_queue, role, read_scope):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    actor = next(a for a in views["/agent/actors"] if a["role"] == role)
    member = next(m for m in views["/agent/team-setup/status"]["members"] if m["role"] == role)
    actor["scopes"] = [permission for permission in actor["scopes"] if not permission.endswith(":read")]
    calls = []

    def trace(request):
        calls.append((request.method, request.url.path))
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match="^actor_scope_mismatch$") as denied:
            await tick(writer)
        assert (denied.value.task, denied.value.owner, denied.value.contact) == (31, role, member["last_seen_at"])
        assert read_scope in denied.value.corrective_action
        assert ("POST", "/api/agent/assignments") not in calls and not dispatched
        actor["scopes"].append(read_scope)
        assert (await tick(writer))["action"] == "assigned"
    assert len(dispatched) == 1

    runtime, handle, caps, _ = role_queue(role)
    caps["actor"]["scopes"] = actor["scopes"].copy()
    caps["scopes"] = actor["scopes"].copy()
    async with runtime.connection.client:
        operation = "begin" if role == "worker" else "review"
        result = await run_queue_operation(runtime, handle, operation)
        assert result is not None
        if role == "verifier":
            assert await run_queue_operation(runtime, result, "verdict")


@pytest.mark.parametrize("duplicate_pm", [False, True])
async def test_select_captures_pm_contact_from_team_when_routing_is_unready(duplicate_pm):
    from app.cli.iteration_coordinator import _PollEvidence, select as select_candidate
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    caps = views[_CAPABILITIES]
    caps["features"].remove("model-aware-routing-v1")
    caps["model_aware_routing"].update(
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
    assert "restore the server's model-aware-routing-v1" in denied.value.corrective_action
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
    ("no_quota_observation", "check_capacity_source"),
    ("paused_session", "wait_session_limit"),
    ("reset_nobody_observed", "refresh_capacity"),
    ("restricted_observation", "refresh_capacity"),
    ("hold_after_early_reset", "wait_quota_hold"),
    ("api_limit_reached", "check_capacity_units"),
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
            "no_quota_observation": dict(observation=None),
            "paused_session": dict(observation={"state": "paused"}),
            # A run after the reset wrote the new window: it looks fresh, but no reading confirmed it.
            "reset_nobody_observed": dict(observation={"state": "reset"}),
            "restricted_observation": dict(observation={"state": "restricted"}),
            # The new window has units left, but the server still holds the account.
            "hold_after_early_reset": dict(observation={"state": "exhausted"}),
            "api_limit_reached": dict(account_kind="api", windows=[], observation={"state": "exhausted"}),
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
        "wait_session_limit": "session limit ends",
        "wait_quota_hold": "quota hold ends",
        "refresh_capacity": "Refresh the role's quota observations",
    }
    assert expected_action[reason] in hold["corrective_action"]
    assert task_reads == ["/api/tasks/29", "/api/tasks/30"]
    assert capacity_reads == [row["actor_id"] for row in members[:members.index(member) + 1]]
    assert request_paths[-1] == "/api/supplier-capacity"
    assert write_paths == [f"/api/agent/me/pm-harnesses/{scope.installation}/activate"]
    assert not dispatched


async def test_approved_free_local_roles_need_no_supplier_account():
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, _, rows, dispatched, respond = workspace()
    for row in rows.values():
        row.update(status="unknown", reason="local_model", account_id=None, account_kind=None, available_units=None,
                   windows=[], observation={"state": "not_applicable"})
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(respond)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        assert (await tick(writer))["action"] == "assigned"
    assert len(dispatched) == 1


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
    None, "ambiguous_status", "wrong_key_for_role", "wrong_profile_id", "conflicting_actor",
    "conflicting_actor_alias", "unrelated_conflicting_actor", "denied", "not_found",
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
    elif issue == "conflicting_actor_alias":
        reviewer["actor_id"] = str(actors[1]["id"])
    elif issue == "unrelated_conflicting_actor":
        other["actor_id"] = actors[1]["id"]
    elif issue in {"denied", "not_found"}:
        status = 403 if issue == "denied" else 404
        profile = {"detail": "sensitive service detail"}

    profile_reads, assignment_attempts = [], []

    def read_profile(request):
        if request.url.path == "/api/agent/assignments":
            assignment_attempts.append(request.method)
        if request.url.path.startswith("/api/team-member-profiles/"):
            profile_reads.append((request.method, request.url.path))
            return httpx.Response(status, json=profile)
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(read_profile)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        reason = "check_routing_eligibility" if routing_warning else "check_registered_actor"
        if issue == "denied":
            reason = "check_access"
        worker_conflict = not routing_warning and issue == "unrelated_conflicting_actor"
        if worker_conflict:
            reason = "check_team_membership"
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await tick(writer)
    assert profile_reads == [("GET", f"/api/team-member-profiles/{verifier['profile_id']}")]
    hold = denied.value
    assert (hold.task, hold.owner) == (31, "worker" if worker_conflict else "verifier")
    contact_known = issue is None or (routing_warning and issue == "unrelated_conflicting_actor")
    assert hold.contact == (reviewer["last_seen_at"] if contact_known else None)
    assert hold.codes == ([code] if routing_warning and issue != "denied" else [])
    guidance = {
        "check_access": "verify the PM session can read",
        "check_registered_actor": "one registered actor for this role",
        "check_routing_eligibility": "active registered actor",
        "check_team_membership": "reconcile the registered actor's role and profile",
    }
    assert guidance[reason] in hold.corrective_action
    assert not assignment_attempts and not dispatched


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
        if failure == "timeout" and routing_warning:
            assert receipt["role_details"].keys() == {"verifier"}
            detail = receipt["role_details"]["verifier"]
            assert detail["last_contact"] is None and detail["blocker_codes"] == ["reviewer_profile_lacks_model"]
            assert "active registered actor" in detail["corrective_action"]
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


@pytest.mark.parametrize("role, permission, code, field, severity", [
    ("worker", "work:execute", "assignee_models_unknown", "assignee", "warning"),
    ("verifier", "verification:write", "reviewer_has_no_verifier", "reviewer", "conflict"),
])
@pytest.mark.parametrize("cause, reason", [
    ("routing", "check_routing_eligibility"),
    ("scope", "check_role_access"),
    ("stale_team", "reconnect_runtime"),
])
async def test_selected_role_hold_reports_advancing_roster_contact(
    role, permission, code, field, severity, cause, reason, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    task = views["/tasks/31"]
    pm, *members = views["/agent/team-setup/status"]["members"]
    row = next(member for member in members if member["role"] == role)
    actor = next(actor for actor in views["/agent/actors"] if actor["role"] == role)
    latest = datetime.fromisoformat(pm["last_seen_at"]) - timedelta(seconds=1)
    team_contact = latest - timedelta(seconds=scope.freshness + 1 if cause == "stale_team" else 1)
    row["last_seen_at"] = team_contact.isoformat()
    private = "private service detail"
    other_contact = (latest + timedelta(milliseconds=500)).isoformat()
    for other in views["/agent/actors"]:
        if other is not actor:
            other["last_seen_at"] = other_contact
    if cause == "routing":
        task["routing_check"].update(consistent=severity == "warning", issues=[
            dict(code=code, field=field, severity=severity, message=private),
            dict(code=private, field=field, severity=severity),
        ])
    elif cause == "scope":
        actor["scopes"].remove(permission)
        actor["scopes"].append(private)

    reads, writes = [], []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        if request.method != "GET":
            writes.append(path)
        if path in {"/agent/team-setup/status", "/agent/actors", "/supplier-capacity"}:
            reads.append(path)
        if path == "/agent/actors":
            assert request.url.params["include_disabled"] == "true"
            assert request.headers["X-Agent-API-Key"].startswith(SESSION_PREFIX)
            actor.update(last_seen_at=latest.isoformat(), detail=private)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    assert (hold["action"], hold["task"], hold["owner"], hold["reason"]) == ("hold", task["id"], role, reason)
    assert (hold["last_contact"], hold["blocker_codes"]) == (latest.isoformat(), [code] if cause == "routing" else [])
    assert hold["corrective_action"]
    assert all(value not in output.out + output.err for value in (
        private, credential, SESSION_PREFIX, other_contact, team_contact.isoformat(),
    ))
    assert reads == ["/agent/team-setup/status", "/agent/actors"]
    assert writes == [f"/agent/me/pm-harnesses/{scope.installation}/activate"]
    assert not dispatched


@pytest.mark.parametrize("role, code, field, severity", [
    ("worker", "assignee_models_unknown", "assignee", "warning"),
    ("verifier", "reviewer_has_no_verifier", "reviewer", "conflict"),
])
@pytest.mark.parametrize("later", [
    "same_actor", "older_contact", "different_actor", "ambiguous_first", "ambiguous_later", "eligible",
])
async def test_retained_routing_hold_refreshes_matching_roster_contact(
    role, code, field, severity, later, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    first = add_earlier_leaf(views, 30)
    second = views["/tasks/31"]
    pm, *members = views["/agent/team-setup/status"]["members"]
    row = next(member for member in members if member["role"] == role)
    seen = datetime.fromisoformat(pm["last_seen_at"]) - timedelta(seconds=5)
    team_contact, first_contact, later_contact = [(seen + timedelta(seconds=i)).isoformat() for i in range(3)]
    if later == "older_contact":
        first_contact, later_contact = later_contact, first_contact
    row["last_seen_at"] = team_contact
    private = "private service detail"
    held_tasks = (first,) if later == "eligible" else (first, second)
    for task in held_tasks:
        task["routing_check"].update(consistent=severity == "warning", issues=[
            dict(code=code, field=field, severity=severity, message=private),
            dict(code=private, field=field, severity=severity),
        ])
    if later == "ambiguous_first":
        second_field = "first_rung" if role == "worker" else "reviewer"
        second["routing_check"].update(consistent=True, issues=[
            dict(code="catalog_entry_unavailable", field=second_field, severity="warning"),
        ])

    first_path, second_path = f"/tasks/{first['id']}", f"/tasks/{second['id']}"
    task_reads, observations, assignment_attempts = [], [], []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        if path in {first_path, second_path}:
            task_reads.append(path)
        if path == "/agent/assignments":
            assignment_attempts.append(request.method)
        if path == "/agent/actors":
            assert request.url.params["include_disabled"] == "true"
            assert request.headers["X-Agent-API-Key"].startswith(SESSION_PREFIX)
            contact = first_contact if task_reads[-1] == first_path else later_contact
            observations.append(contact)
            actors = deepcopy(views[path])
            actor = next(actor for actor in actors if actor["role"] == role)
            actor.update(last_seen_at=contact, detail=private)
            if contact == later_contact and later == "different_actor":
                actor["id"] = 18
            if (contact == first_contact and later == "ambiguous_first"
                    or contact == later_contact and later == "ambiguous_later"):
                actors.append(dict(actor, id=18))
            return httpx.Response(200, json=actors)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    eligible = later == "eligible"
    assert await host(args) == (0 if eligible else 2)
    output = capsys.readouterr()
    result = json.loads(output.out)
    hidden = [private, credential, SESSION_PREFIX, team_contact, first_contact, later_contact]
    if eligible:
        assert (result["action"], result["task"]) == ("assigned", second["id"])
        assert assignment_attempts == ["POST"]
        assert [command["task_id"] for command in dispatched] == [second["id"]]
        assert observations == [first_contact, later_contact] * 2
    else:
        expected = {"same_actor": later_contact, "ambiguous_first": None}.get(later, first_contact)
        assert (result["action"], result["task"], result["owner"], result["reason"]) == (
            "hold", first["id"], role, "check_routing_eligibility",
        )
        assert (result["last_contact"], result["blocker_codes"]) == (expected, [code])
        assert result["corrective_action"]
        assert not assignment_attempts and not dispatched
        assert observations == [first_contact, later_contact]
        if expected is not None:
            hidden.remove(expected)
    assert all(value not in output.out + output.err for value in hidden)


@pytest.mark.parametrize("later_identity", ["matched", "profile_changed", "disabled", "duplicate"])
async def test_joint_poll_evidence_breaks_ties_only_for_the_verified_profile(later_identity):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    earlier, middle = (add_earlier_leaf(views, tid) for tid in (29, 30))
    later = views["/tasks/31"]
    worker_code, verifier_code = "first_rung_not_assignee_model", "reviewer_has_no_verifier"
    for task, field, code in ((earlier, "first_rung", worker_code), (middle, "reviewer", verifier_code),
                              (later, "reviewer", "catalog_entry_unavailable")):
        task["brief"]["routing"][field]["catalog_key"] = "other-model"
        severity = "conflict" if code == worker_code else "warning"
        task["routing_check"].update(consistent=severity == "warning", issues=[dict(code=code, field=field, severity=severity)])
    pm, worker, verifier = views["/agent/team-setup/status"]["members"]
    now = datetime.fromisoformat(pm["last_seen_at"])
    latest = (now - timedelta(seconds=2)).isoformat()
    worker["last_seen_at"] = None
    tasks, attempts = [], []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        if path in {"/tasks/29", "/tasks/30", "/tasks/31"}:
            tasks.append(path)
        if path == "/agent/assignments":
            attempts.append(request.method)
        if path == "/agent/actors" and tasks[-1] == "/tasks/31":
            actors = deepcopy(views[path])
            actor = next(row for row in actors if row["role"] == "worker")
            actor["last_seen_at"] = latest
            if later_identity == "profile_changed":
                actor["profile_id"] = 28
            elif later_identity == "disabled":
                actor["enabled"] = False
            elif later_identity == "duplicate":
                actors.append(dict(actor, id=18))
            return httpx.Response(200, json=actors)
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause) as denied:
            await tick(writer, clock=lambda: now)
    hold = denied.value
    expected = ((29, "worker", latest, [worker_code]) if later_identity == "matched"
                else (30, "verifier", verifier["last_seen_at"], [verifier_code]))
    assert (hold.task, hold.owner, hold.contact, hold.codes) == expected
    assert tasks == ["/tasks/29", "/tasks/30", "/tasks/31"] and not attempts and not dispatched


@pytest.mark.parametrize("detail_role", ["worker", "verifier"])
@pytest.mark.parametrize("code, contact_counts", [
    ("runtime_stale", True), ("actor_scope_mismatch", True),
    ("reviewer_shares_assignee_publisher", False), ("first_rung_missing", False),
])
def test_routing_hold_priority_uses_contact_for_runtime_details(detail_role, code, contact_counts):
    from app.cli.iteration_coordinator import _hold_priority

    hold = Pause("verify_binding", "worker", codes=["first_rung_not_assignee_model"])
    hold._set_role_detail(detail_role, "2024-01-02T03:04:05+00:00", [code], "Check the role.")
    assert _hold_priority(hold) == (4, contact_counts)


@pytest.mark.parametrize("source, later_source", [
    ("routing", "routing"), ("team", "routing"), ("feasibility", "member"),
])
async def test_retained_role_details_refresh_within_one_poll(source, later_source):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    first = add_earlier_leaf(views, 30)
    second = views["/tasks/31"]
    team = views["/agent/team-setup/status"]
    seen = datetime.fromisoformat(team["members"][0]["last_seen_at"]) - timedelta(seconds=10)
    role_contacts = {
        role: [(seen + timedelta(seconds=offset + i)).isoformat() for i in range(2)]
        for role, offset in (("worker", 0), ("verifier", 3))
    }
    worker_issue = dict(code="assignee_models_unknown", field="assignee", severity="warning")
    verifier_issue = dict(code="reviewer_has_no_verifier", field="reviewer", severity="conflict")
    if later_source == "routing":
        second["routing_check"]["issues"] = [worker_issue]
    else:
        views[f"/tasks/{second['id']}/approvals"]["waiting_on"] = [12]
    if source == "routing":
        first["routing_check"].update(consistent=False, issues=[worker_issue, verifier_issue])
        codes = {"worker": worker_issue["code"], "verifier": verifier_issue["code"]}
        reason, owner = "check_routing_eligibility", "worker"
    elif source == "feasibility":
        codes = {"worker": "executor_required_skill_missing", "verifier": "required_skill_missing"}
        views[f"/agent/tasks/{first['id']}/reviewer-feasibility"].update(
            status="blocked", blocker_codes=list(codes.values()),
        )
        reason, owner = "check_pair_capabilities", "pm"
    else:
        codes = dict.fromkeys(role_contacts, "runtime_stale")
        reason, owner = "reconnect_runtime", "worker"
    later_reads = False
    first_path, second_path = f"/tasks/{first['id']}", f"/tasks/{second['id']}"
    assignment_attempts = []

    def trace(request):
        nonlocal later_reads
        path = request.url.path.removeprefix("/api")
        if path in {first_path, second_path}:
            later_reads = path == second_path
        if path == "/agent/team-setup/status" and source == "team" and not later_reads:
            blocked = deepcopy(team)
            blocked["runtime_ready"] = False
            for row in blocked["members"][1:]:
                row.update(runtime_ready=False, blocker_codes=["runtime_stale"],
                           last_seen_at=role_contacts[row["role"]][0])
            return httpx.Response(200, json=blocked)
        if path == "/agent/actors":
            actors = deepcopy(views[path])
            for actor in actors[1:]:
                actor["last_seen_at"] = role_contacts[actor["role"]][later_reads]
            return httpx.Response(200, json=actors)
        if path == "/agent/assignments":
            assignment_attempts.append(request.method)
        return respond(request)

    for row in team["members"][1:]:
        row["last_seen_at"] = role_contacts[row["role"]][0]
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        for observation, leaves in ((1, [first, second]), (0, [first])):
            views[f"/iterations/{scope.iteration}/tasks"] = leaves
            with pytest.raises(Pause, match=f"^{reason}$") as denied:
                await tick(writer)
            hold = denied.value
            assert (hold.task, hold.owner) == (first["id"], owner)
            assert hold.contact == (None if owner == "pm" else role_contacts[owner][observation])
            assert hold.codes == (sorted(codes.values()) if owner == "pm" else [codes[owner]])
            assert hold.role_details.keys() == role_contacts.keys()
            for role, code in codes.items():
                detail = hold.role_details[role]
                assert (detail["last_contact"], detail["blocker_codes"]) == (role_contacts[role][observation], [code])
    assert not assignment_attempts and not dispatched


@pytest.mark.parametrize("evidence", [
    "advancing", "older_roster", "invalid_roster", "future_roster", "invalid_team", "ambiguous", "early_team",
    "pair_feasibility",
])
async def test_mixed_hold_uses_attributable_contacts_from_reads_it_made(evidence):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    task = views["/tasks/31"]
    team = views["/agent/team-setup/status"]
    pm, worker, verifier = team["members"]
    now = datetime.fromisoformat(pm["last_seen_at"])
    age = timedelta(days=1) if evidence == "early_team" else timedelta(seconds=10)
    worker_seen, verifier_seen = now - age, now - age + timedelta(seconds=3)
    worker["last_seen_at"], verifier["last_seen_at"] = worker_seen.isoformat(), verifier_seen.isoformat()
    worker_actor, verifier_actor = views["/agent/actors"][1:]
    latest_worker = (worker_seen + timedelta(seconds=1)).isoformat()
    latest_verifier = (verifier_seen + timedelta(seconds=1)).isoformat()
    roster_seen = {
        "older_roster": (verifier_seen - timedelta(seconds=1)).isoformat(),
        "invalid_roster": {"detail": "private service detail"},
        "future_roster": (now + timedelta(days=1)).isoformat(),
    }.get(evidence, latest_verifier)
    worker_code, verifier_code = "assignee_models_unknown", "reviewer_has_no_verifier"
    reason = "check_routing_eligibility"
    if evidence == "early_team":
        team["runtime_ready"] = False
        for row in (worker, verifier):
            row.update(runtime_ready=False, blocker_codes=["runtime_stale"])
        worker_code = verifier_code = "runtime_stale"
        reason = "reconnect_runtime"
    elif evidence == "pair_feasibility":
        worker_code, verifier_code = "executor_required_skill_missing", "required_skill_missing"
        views["/agent/tasks/31/reviewer-feasibility"].update(
            status="blocked", blocker_codes=[worker_code, verifier_code],
        )
        reason = "check_pair_capabilities"
    else:
        task["routing_check"].update(consistent=False, issues=[
            dict(code=worker_code, field="assignee", severity="warning"),
            dict(code=verifier_code, field="reviewer", severity="conflict"),
        ])
    if evidence == "invalid_team":
        verifier["last_seen_at"] = verifier_seen.replace(tzinfo=None).isoformat()
    reads = []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        if path in {"/agent/team-setup/status", "/agent/actors"}:
            reads.append(path)
        if path == "/agent/actors":
            worker_actor["last_seen_at"] = latest_worker
            verifier_actor["last_seen_at"] = roster_seen
            if evidence == "ambiguous":
                views[path].append(dict(verifier_actor, id=18))
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await tick(writer)
    hold = denied.value
    worker_contact = worker_seen.isoformat() if evidence == "early_team" else latest_worker
    if evidence == "pair_feasibility":
        assert (hold.owner, hold.contact, hold.codes) == ("pm", None, sorted([worker_code, verifier_code]))
    else:
        assert (hold.owner, hold.contact, hold.codes) == ("worker", worker_contact, [worker_code])
    assert hold.role_details.keys() == ({"worker"} if evidence == "ambiguous" else {"worker", "verifier"})
    detail = hold.role_details["worker"]
    assert (detail["last_contact"], detail["blocker_codes"]) == (worker_contact, [worker_code])
    if evidence != "ambiguous":
        verifier_contact = verifier["last_seen_at"]
        if evidence in {"advancing", "invalid_team", "pair_feasibility"}:
            verifier_contact = latest_verifier
        detail = hold.role_details["verifier"]
        assert (detail["last_contact"], detail["blocker_codes"]) == (verifier_contact, [verifier_code])
    assert reads == (["/agent/team-setup/status"] if evidence == "early_team"
                     else ["/agent/team-setup/status", "/agent/actors"])
    assert not dispatched


@pytest.mark.parametrize("source", ["team", "routing"])
@pytest.mark.parametrize("secondary_role", ["worker", "verifier"])
@pytest.mark.parametrize("identity", ["matched", "ambiguous", "missing", "disabled"])
async def test_contactless_secondary_role_gains_detail_only_for_its_actor(source, secondary_role, identity):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    first = add_earlier_leaf(views, 30)
    later = views["/tasks/31"]
    team_path = "/agent/team-setup/status"
    ready = views[team_path]
    blocked = deepcopy(ready)
    pm, *members = ready["members"]
    primary_role = "verifier" if secondary_role == "worker" else "worker"
    seen = datetime.fromisoformat(pm["last_seen_at"])
    primary_contact = (seen - timedelta(seconds=5)).isoformat()
    secondary_contact = (seen - timedelta(seconds=2)).isoformat()
    private = "private service detail"
    for row in members:
        row["last_seen_at"] = secondary_contact if row["role"] == secondary_role else primary_contact
    _, *initial = blocked["members"]
    primary = next(row for row in initial if row["role"] == primary_role)
    secondary = next(row for row in initial if row["role"] == secondary_role)
    primary["last_seen_at"], secondary["last_seen_at"] = primary_contact, None
    roster = deepcopy(views["/agent/actors"])
    actor = next(actor for actor in roster if actor["role"] == secondary_role)
    actor["last_seen_at"] = None
    if source == "team":
        blocked["runtime_ready"] = False
        primary_code, secondary_code = "actor_scope_mismatch", "runtime_unobserved"
        for row, code in ((primary, primary_code), (secondary, secondary_code)):
            row.update(runtime_ready=False, blocker_codes=[code, private], corrective_action=private)
        if identity == "ambiguous":
            initial_duplicate = dict(secondary, role=primary_role, runtime_ready=True)
            blocked["members"].append(initial_duplicate)
        elif identity == "missing":
            secondary["actor_id"] = None
        elif identity == "disabled":
            secondary["enabled"] = False
        reason = "actor_scope_mismatch"
        secondary_action = "Reconnect the role's runtime"
    else:
        issues = {
            "worker": dict(code="assignee_models_unknown", field="assignee", severity="warning", message=private),
            "verifier": dict(code="reviewer_has_no_verifier", field="reviewer", severity="conflict", message=private),
        }
        first["routing_check"].update(consistent=False, issues=[issues[primary_role], issues[secondary_role]])
        primary_code, secondary_code = (issues[role]["code"] for role in (primary_role, secondary_role))
        if identity == "ambiguous":
            roster.append(dict(actor, id=18))
        elif identity == "missing":
            roster.remove(actor)
        elif identity == "disabled":
            actor["enabled"] = False
        reason = "check_routing_eligibility"
        secondary_action = "active registered actor"
    views[f"/tasks/{later['id']}/approvals"]["waiting_on"] = [12]
    task_reads, assignment_attempts = [], []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        if path in {"/tasks/30", "/tasks/31"}:
            task_reads.append(path)
        if path == team_path and task_reads[-1] == "/tasks/30":
            return httpx.Response(200, json=blocked)
        if path == "/agent/actors" and task_reads[-1] == "/tasks/30":
            return httpx.Response(200, json=roster)
        if path == "/agent/assignments":
            assignment_attempts.append(request.method)
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        for leaves in ([first, later], [first]):
            views[f"/iterations/{scope.iteration}/tasks"] = leaves
            with pytest.raises(Pause, match=f"^{reason}$") as denied:
                await tick(writer)
            hold = denied.value
            assert (hold.task, hold.owner, hold.contact, hold.codes) == (
                first["id"], primary_role, primary_contact, [primary_code],
            )
            has_secondary = identity == "matched" and len(leaves) == 2
            assert hold.role_details.keys() == ({primary_role, secondary_role} if has_secondary else {primary_role})
            if has_secondary:
                detail = hold.role_details[secondary_role]
                assert set(detail) == {"last_contact", "blocker_codes", "corrective_action"}
                assert (detail["last_contact"], detail["blocker_codes"]) == (secondary_contact, [secondary_code])
                assert secondary_action in detail["corrective_action"]
            assert private not in json.dumps(hold.role_details)
    assert task_reads == ["/tasks/30", "/tasks/31", "/tasks/30"]
    assert not assignment_attempts and not dispatched


@pytest.mark.parametrize("role", ["worker", "verifier"])
@pytest.mark.parametrize("identity", [
    "matched", "ambiguous", "different", "missing", "disabled", "wrong_role", "roster_unavailable",
])
async def test_retained_team_hold_observes_ready_member_before_roster(role, identity):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    first = add_earlier_leaf(views, 30)
    team_path = "/agent/team-setup/status"
    early, late = (deepcopy(views[team_path]) for _ in range(2))
    early["runtime_ready"] = late["runtime_ready"] = False
    seen = datetime.fromisoformat(early["members"][0]["last_seen_at"]) - timedelta(seconds=5)
    contact, latest, other = [(seen + timedelta(seconds=i)).isoformat() for i in range(3)]
    held = next(row for row in early["members"] if row["role"] == role)
    restored = next(row for row in late["members"] if row["role"] == role)
    blocked = next(row for row in late["members"] if row["role"] not in ("pm", role))
    held.update(runtime_ready=False, blocker_codes=["actor_scope_mismatch"], last_seen_at=contact)
    restored["last_seen_at"] = latest
    blocked.update(runtime_ready=False, blocker_codes=["runtime_stale"], last_seen_at=other)
    if identity == "ambiguous":
        late["members"].append(dict(restored, actor_id=18))
    elif identity == "different":
        restored["actor_id"] = 18
    elif identity == "missing":
        late["members"].remove(restored)
    elif identity == "disabled":
        restored["enabled"] = False
    elif identity == "wrong_role":
        restored["role"] = blocked["role"]
    elif identity == "roster_unavailable":
        late["runtime_ready"] = True
        blocked.update(runtime_ready=True, blocker_codes=[])
    paths = []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        paths.append(path)
        if path == team_path:
            return httpx.Response(200, json=early if paths[-2] == "/tasks/30" else late)
        if path == "/agent/actors":
            assert identity == "roster_unavailable"
            return httpx.Response(503, json={"last_contact": other})
        return respond(request)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match="^actor_scope_mismatch$") as denied:
            await tick(writer)
    hold = denied.value
    assert (hold.task, hold.owner, hold.contact, hold.codes) == (
        first["id"], role, latest if identity in {"matched", "roster_unavailable"} else contact, ["actor_scope_mismatch"],
    )
    assert hold.role_details == {}
    expected_reads = ["/tasks/30", team_path, "/tasks/31", team_path]
    if identity == "roster_unavailable":
        expected_reads.append("/agent/actors")
    assert paths[-len(expected_reads):] == expected_reads
    assert "/agent/assignments" not in paths and not dispatched


@pytest.mark.parametrize("role", ["worker", "verifier"])
@pytest.mark.parametrize("conflict", [
    "duplicate", "wrong_role", "disabled", "replacement", "profile_changed", "ambiguous_team", "future_team", "missing",
])
async def test_retained_mixed_routing_hold_observes_actor_outside_later_profiles(role, conflict):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    first = add_earlier_leaf(views, 29)
    middle = add_earlier_leaf(views, 30)
    last = views["/tasks/31"]
    first["routing_check"].update(consistent=False, issues=[
        dict(code="assignee_models_unknown", field="assignee", severity="warning"),
        dict(code="reviewer_has_no_verifier", field="reviewer", severity="conflict"),
    ])
    other_role = "worker" if role == "verifier" else "verifier"
    roster = views["/agent/actors"]
    actor = next(actor for actor in roster if actor["role"] == role)
    alternate = dict(actor, id=18, profile_id=28)
    field = "first_rung" if role == "worker" else "reviewer"
    for task in (middle, last):
        task["routing_check"]["issues"] = [dict(code="catalog_entry_unavailable", field=field, severity="warning")]
        if role == "worker":
            task["routing_check"]["assignee_profile_id"] = alternate["profile_id"]
        else:
            task["brief"]["routing"]["reviewer"]["profile_id"] = alternate["profile_id"]
    team_path = "/agent/team-setup/status"
    pm, *members = views[team_path]["members"]
    response_time = datetime.fromisoformat(pm["last_seen_at"])
    now = response_time
    future = (response_time + timedelta(seconds=1)).isoformat()
    seen = response_time - timedelta(seconds=10)
    initial, latest, other, unverified = [(seen + timedelta(seconds=i)).isoformat() for i in range(4)]
    for row in members:
        row["last_seen_at"] = initial if row["role"] == role else other
    private = "private service detail"
    task_reads, roster_reads, assignment_attempts = [], [], []

    def trace(request):
        nonlocal now
        path = request.url.path.removeprefix("/api")
        if path in {"/tasks/29", "/tasks/30", "/tasks/31"}:
            task_reads.append(path)
        if path == "/agent/assignments":
            assignment_attempts.append(request.method)
        if path == team_path and task_reads[-1] == "/tasks/30":
            team = deepcopy(views[team_path])
            row = next(row for row in team["members"] if row["role"] == role)
            row.update(last_seen_at={"missing": latest, "future_team": future}.get(conflict, unverified), detail=private)
            if conflict == "ambiguous_team":
                team["members"].append(dict(row))
            return httpx.Response(200, json=team)
        if path != "/agent/actors":
            return respond(request)
        roster_reads.append(task_reads[-1])
        rows = deepcopy(roster)
        tracked = next(row for row in rows if row["role"] == role)
        if task_reads[-1] != "/tasks/29":
            rows.append(dict(alternate, last_seen_at=unverified))
            tracked["last_seen_at"] = latest
        if task_reads[-1] == "/tasks/30":
            tracked["last_seen_at"] = unverified
            if conflict == "duplicate":
                rows.append(dict(tracked, id=19))
            elif conflict == "wrong_role":
                tracked["role"] = other_role
            elif conflict == "disabled":
                tracked["enabled"] = False
            elif conflict == "replacement":
                tracked["id"] = 19
            elif conflict == "profile_changed":
                tracked["profile_id"] = 29
            else:
                rows.remove(tracked)
            if conflict == "future_team":
                now += timedelta(seconds=2)
        return httpx.Response(200, json=rows)

    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        middle_contact = latest if conflict == "missing" else initial
        for leaves, expected in (([first, middle], middle_contact), ([first, middle, last], latest)):
            now = response_time
            views[f"/iterations/{scope.iteration}/tasks"] = leaves
            with pytest.raises(Pause, match="^check_routing_eligibility$") as denied:
                await tick(writer, clock=lambda: now)
            hold = denied.value
            assert (hold.task, hold.owner, hold.contact, hold.codes) == (
                first["id"], "worker", expected if role == "worker" else other, ["assignee_models_unknown"],
            )
            assert hold.role_details.keys() == {"worker", "verifier"}
            assert hold.role_details[role]["last_contact"] == expected
            assert hold.role_details[other_role]["last_contact"] == other
            hidden = (unverified, future, private, writer.session.credential)
            assert all(value not in str(vars(hold)) for value in hidden)
    assert roster_reads == task_reads == ["/tasks/29", "/tasks/30", "/tasks/29", "/tasks/30", "/tasks/31"]
    assert not assignment_attempts and not dispatched


@pytest.mark.parametrize("role", ["worker", "verifier"])
@pytest.mark.parametrize("outcome", [
    404, 503, 401, 403, "timeout", "merged", "different_profile", "replacement", "ambiguous_denial", "conflicting_denial",
])
async def test_missing_registered_role_uses_corroborated_poll_contact(role, outcome):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    first = add_earlier_leaf(views, 30)
    first["brief"]["routing"]["first_rung"] = None
    first["routing_check"]["issues"] = [dict(code="first_rung_missing", field="first_rung", severity="warning")]
    profile_result = {"ambiguous_denial": 401, "conflicting_denial": 403}.get(outcome, outcome)
    if profile_result in (401, 403, "timeout"):
        later = add_earlier_leaf(views, 32)
        later["priority"] += 1
    team_path = "/agent/team-setup/status"
    initial_team = views[team_path]
    member = next(row for row in initial_team["members"] if row["role"] == role)
    actor = next(row for row in views["/agent/actors"] if row["role"] == role)
    now = datetime.fromisoformat(initial_team["members"][0]["last_seen_at"])
    earlier, latest, unverified = [(now - timedelta(seconds=seconds)).isoformat() for seconds in (4, 3, 2)]
    member["last_seen_at"] = earlier
    later_team = deepcopy(initial_team)
    current = next(row for row in later_team["members"] if row["role"] == role)
    current["last_seen_at"] = latest
    if outcome == "ambiguous_denial":
        later_team["members"].append(dict(current, actor_id=18, last_seen_at=unverified))
    elif outcome == "conflicting_denial":
        current["profile_key"] = "different-profile"
    profile_path = f"/team-member-profiles/{actor['profile_id']}"
    private = "private profile read detail"
    tasks, profile_reads, writes = [], [], []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        if path in {"/tasks/30", "/tasks/31", "/tasks/32"}:
            tasks.append(path)
        if path == "/agent/assignments":
            writes.append(request.method)
        if tasks[-1:] == ["/tasks/31"]:
            if path == team_path:
                return httpx.Response(200, json=later_team)
            if path == "/agent/actors":
                roster = [row for row in views[path] if row is not actor]
                if outcome == "replacement":
                    roster.append(dict(actor, id=18, enabled=False, last_seen_at=unverified))
                return httpx.Response(200, json=roster)
            if path == profile_path:
                profile_reads.append(path)
                if outcome == "timeout":
                    raise httpx.ReadTimeout(private, request=request)
                if outcome in ("merged", "different_profile"):
                    profile = dict(id=actor["profile_id"], seed_key=member["profile_key"])
                    if outcome == "merged":
                        profile["merged_into_profile_id"] = 28
                    else:
                        profile["seed_key"] = "different-profile"
                    return httpx.Response(200, json=profile)
                return httpx.Response(profile_result, json=dict(
                    id=actor["profile_id"], seed_key=member["profile_key"], detail=private,
                    last_contact=unverified, last_seen_at=unverified,
                ))
        return respond(request)

    reason = {401: "check_access", 403: "check_access", "timeout": "retry_read",
              "replacement": "check_team_membership"}.get(profile_result, "check_registered_actor")
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64), 0)
        with pytest.raises(Pause, match=f"^{reason}$") as denied:
            await tick(writer, clock=lambda: now)
    hold = denied.value
    expected_contact = latest if outcome in (404, 503, 401, 403, "timeout") else None
    assert (hold.task, hold.owner, hold.contact, hold.codes) == (31, role, expected_contact, [])
    if outcome == "timeout":
        assert "retry the planned profile read" in hold.corrective_action
        detail = hold.role_details[role]
        assert detail["last_contact"] == latest and detail["blocker_codes"] == []
        assert "one registered actor" in detail["corrective_action"]
    else:
        action = {"check_access": "verify the PM session can read", "check_team_membership": "reconcile the registered actor"}
        action = action.get(reason, "one registered actor")
        assert action in hold.corrective_action and not hold.role_details
    hidden = [private, earlier, unverified, writer.session.credential]
    if expected_contact is None:
        hidden.append(latest)
    assert all(value not in str(vars(hold)) for value in hidden)
    assert tasks == ["/tasks/30", "/tasks/31"]
    assert profile_reads == ([] if outcome == "replacement" else [profile_path])
    assert not writes and not dispatched


@pytest.mark.parametrize("role, code, field", [
    ("worker", "assignee_models_unknown", "assignee"),
    ("verifier", "reviewer_profile_lacks_model", "reviewer"),
])
@pytest.mark.parametrize("identity", [
    "omitted", "duplicate", "disabled", "replacement", "profile_changed", "ambiguous_team", "team_conflict",
])
async def test_routing_contact_survives_only_a_corroborated_omission_before_roster_failure(role, code, field, identity):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    first, middle = (add_earlier_leaf(views, tid) for tid in (29, 30))
    for task in (first, middle):
        task["brief"]["routing"]["first_rung"] = None
        task["routing_check"]["issues"] = [dict(code="first_rung_missing", field="first_rung", severity="warning")]
    last = views["/tasks/31"]
    if role == "verifier":
        last["brief"]["routing"]["reviewer"]["catalog_key"] = "incompatible-review-model"
    private = "private service detail"
    last["routing_check"].update(consistent=False, issues=[
        dict(code=code, field=field, severity="warning", message=private),
    ])
    team_path = "/agent/team-setup/status"
    team = views[team_path]
    now = datetime.fromisoformat(team["members"][0]["last_seen_at"])
    row = next(row for row in team["members"] if row["role"] == role)
    initial, latest, unverified = [(now - timedelta(seconds=seconds)).isoformat() for seconds in (5, 3, 1)]
    row["last_seen_at"] = initial
    actor = next(actor for actor in views["/agent/actors"] if actor["role"] == role)
    task_reads, roster_reads, assignment_attempts = [], [], []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        if path in {"/tasks/29", "/tasks/30", "/tasks/31"}:
            task_reads.append(path)
        if path == team_path and task_reads[-1] == "/tasks/30":
            snapshot = deepcopy(team)
            member = next(row for row in snapshot["members"] if row["role"] == role)
            member["last_seen_at"] = latest
            if identity == "ambiguous_team":
                snapshot["members"].append(dict(member, actor_id=18))
            elif identity == "team_conflict":
                member["profile_key"] = "replacement-profile"
            return httpx.Response(200, json=snapshot)
        if path == "/agent/actors":
            roster_reads.append(task_reads[-1])
            if task_reads[-1] == "/tasks/31" or task_reads[-1] == "/tasks/30" and identity == "team_conflict":
                return httpx.Response(503, json=dict(last_contact=unverified, corrective_action=private))
            if task_reads[-1] == "/tasks/30":
                roster = [row for row in views[path] if row is not actor]
                if identity == "duplicate":
                    roster.extend([actor, dict(actor, id=18, last_seen_at=unverified)])
                elif identity == "disabled":
                    roster.append(dict(actor, enabled=False, last_seen_at=unverified))
                elif identity == "replacement":
                    roster.append(dict(actor, id=18, last_seen_at=unverified))
                elif identity == "profile_changed":
                    roster.append(dict(actor, profile_id=28, last_seen_at=unverified))
                return httpx.Response(200, json=roster)
        if path.startswith("/team-member-profiles/"):
            return httpx.Response(404, json=dict(detail=private))
        if path == "/agent/assignments":
            assignment_attempts.append(request.method)
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(trace)) as http:
        writer = await activate(scope, Connection(http, credential), 0)
        for leaves, contact in (([first, middle, last], latest if identity == "omitted" else None), ([last], None)):
            views[f"/iterations/{scope.iteration}/tasks"] = leaves
            with pytest.raises(Pause, match="^check_routing_eligibility$") as denied:
                await tick(writer, clock=lambda: now)
            hold = denied.value
            assert (hold.task, hold.owner, hold.contact, hold.codes) == (last["id"], role, contact, [code])
            assert "active registered actor" in hold.corrective_action
            assert not hold.role_details
            assert all(value not in str(vars(hold)) for value in (private, unverified, credential, writer.session.credential))
    assert roster_reads == task_reads == ["/tasks/29", "/tasks/30", "/tasks/31", "/tasks/31"]
    assert not assignment_attempts and not dispatched


@pytest.mark.parametrize("role", ["worker", "verifier"])
async def test_immediate_capacity_hold_uses_newest_attributable_poll_contact(role, tmp_path, monkeypatch, capsys):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    warning = add_earlier_leaf(views, 29)
    held = add_earlier_leaf(views, 30)
    field = "reviewer" if role == "worker" else "first_rung"
    warning["routing_check"]["issues"] = [
        dict(code="catalog_entry_unavailable", field=field, severity="warning"),
    ]
    team = views["/agent/team-setup/status"]
    row = next(row for row in team["members"] if row["role"] == role)
    seen = datetime.fromisoformat(row["last_seen_at"]) - timedelta(seconds=5)
    contact, latest, unverified = [(seen + timedelta(seconds=i)).isoformat() for i in range(3)]
    row["last_seen_at"] = contact
    actor_id = row["actor_id"]
    private = "private capacity service detail"
    credential = INSTALLATION_PREFIX + "c" * 64
    paths, task_reads, roster_contacts = [], [], []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        paths.append(path)
        if path in {"/tasks/29", "/tasks/30", "/tasks/31"}:
            task_reads.append(path)
        if path == "/agent/actors":
            rows = deepcopy(views[path])
            actor = next(actor for actor in rows if actor["id"] == actor_id)
            actor["last_seen_at"] = latest if task_reads[-1] == "/tasks/29" else contact
            roster_contacts.append(actor["last_seen_at"])
            return httpx.Response(200, json=rows)
        if path == "/supplier-capacity" and request.url.params["actor_id"] == str(actor_id):
            return httpx.Response(503, json=dict(
                last_contact=unverified, blocker_codes=["runtime_stale"], detail=private, corrective_action=private,
            ))
        return respond(request)

    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    assert (hold["action"], hold["task"], hold["owner"], hold["reason"]) == (
        "hold", held["id"], role, "reconcile_server_state",
    )
    assert (hold["last_contact"], hold["blocker_codes"]) == (latest, [])
    assert "capacity endpoint" in hold["corrective_action"]
    assert "role_details" not in hold
    assert all(value not in output.out + output.err for value in (private, credential, SESSION_PREFIX, contact, unverified))
    assert roster_contacts == [latest, contact]
    assert task_reads == ["/tasks/29", "/tasks/30"] and paths[-1] == "/supplier-capacity"
    assert "/agent/assignments" not in paths and not dispatched


@pytest.mark.parametrize("role", ["worker", "verifier"])
@pytest.mark.parametrize("transition", [
    "matching", "newer_roster", "actor_key_changed", "profile_key_changed", "profile_id_changed",
    "replacement", "ambiguous_team",
])
async def test_immediate_capacity_hold_carries_matching_team_contact_into_profile(
    role, transition, tmp_path, monkeypatch, capsys,
):
    from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX

    scope, views, _, dispatched, respond = workspace()
    add_earlier_leaf(views, 30)
    held = views["/tasks/31"]
    team_path = "/agent/team-setup/status"
    ready = views[team_path]
    member = next(row for row in ready["members"] if row["role"] == role)
    now = datetime.fromisoformat(ready["members"][0]["last_seen_at"])
    old, team_seen, roster_seen, unverified = [(now - timedelta(seconds=age)).isoformat() for age in (4, 3, 2, 1)]
    member.update(last_seen_at=old, actor_key=f"{role}-actor")
    initial_team = deepcopy(ready)
    blocked = deepcopy(initial_team)
    blocked["runtime_ready"] = False
    earlier = next(row for row in blocked["members"] if row["role"] == role)
    earlier.update(runtime_ready=False, last_seen_at=team_seen, blocker_codes=["actor_scope_mismatch"])
    if transition == "ambiguous_team":
        blocked["members"].append(dict(earlier, runtime_ready=True))

    roster = views["/agent/actors"]
    actor = next(row for row in roster if row["role"] == role)
    actor["last_seen_at"] = roster_seen if transition == "newer_roster" else old
    current_roster = deepcopy(roster)
    current = next(row for row in current_roster if row["role"] == role)
    prior_profile = transition in {"actor_key_changed", "profile_key_changed", "profile_id_changed"}
    if prior_profile:
        warning = add_earlier_leaf(views, 29)
        field = "reviewer" if role == "worker" else "first_rung"
        warning["routing_check"]["issues"] = [
            dict(code="catalog_entry_unavailable", field=field, severity="warning"),
        ]
    if transition == "actor_key_changed":
        member["actor_key"] = f"new-{role}-actor"
    elif transition == "profile_key_changed":
        member["profile_key"] = f"new-{role}-profile"
    elif transition == "replacement":
        member["actor_id"] = current["id"] = 18
    elif transition == "profile_id_changed":
        current["profile_id"] = 28
        if role == "worker":
            held["routing_check"]["assignee_profile_id"] = 28
        else:
            held["brief"]["routing"]["reviewer"]["profile_id"] = 28
    private = "private capacity service detail"
    calls, task_reads, roster_reads = [], [], []

    def trace(request):
        path = request.url.path.removeprefix("/api")
        calls.append(path)
        if path in {"/tasks/29", "/tasks/30", "/tasks/31"}:
            task_reads.append(path)
        if path == team_path and task_reads[-1] != "/tasks/31":
            return httpx.Response(200, json=blocked if task_reads[-1] == "/tasks/30" else initial_team)
        if path == "/agent/actors":
            roster_reads.append(task_reads[-1])
            if task_reads[-1] == "/tasks/31":
                return httpx.Response(200, json=current_roster)
        if path == "/supplier-capacity" and request.url.params["actor_id"] == str(current["id"]):
            return httpx.Response(503, json=dict(last_contact=unverified, blocker_codes=["runtime_stale"],
                                                detail=private, corrective_action=private))
        return respond(request)

    credential = INSTALLATION_PREFIX + "c" * 64
    args = coordinator_args(tmp_path, monkeypatch, scope, credential)
    args.once = True
    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))

    assert await host(args) == 2
    output = capsys.readouterr()
    hold = json.loads(output.out)
    assert (hold["action"], hold["task"], hold["owner"], hold["reason"]) == (
        "hold", held["id"], role, "reconcile_server_state",
    )
    expected = {"matching": team_seen, "newer_roster": roster_seen}.get(transition, old)
    assert (hold["last_contact"], hold["blocker_codes"]) == (expected, [])
    assert "capacity endpoint" in hold["corrective_action"] and "role_details" not in hold
    hidden = [private, credential, SESSION_PREFIX, unverified, old, team_seen, roster_seen]
    assert all(value not in output.out + output.err for value in hidden if value != expected)
    initial_roster = ["/tasks/29"] if prior_profile else []
    assert task_reads == initial_roster + ["/tasks/30", "/tasks/31"]
    assert roster_reads == initial_roster + ["/tasks/31"] and calls[-1] == "/supplier-capacity"
    assert "/agent/assignments" not in calls and not dispatched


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


# -- answers carried from task to task within one selection pass ------------------------------------------------

_PLAN_PATH = "/agent/planning/iterations/9/readiness"
_TEAM_PATH = "/agent/team-setup/status"
_ROSTER_PATH = "/agent/actors"
_HARNESS_PATH = "/agent/me/pm-harnesses"


def held_workspace(held, *, eligible=True):
    """`held` tasks that wait for their assessment, before one eligible task, all in one plan revision."""
    scope, views, capacity_rows, dispatched, respond = workspace()
    last = views["/tasks/31"]
    last["iteration_revision"] = 1
    for number in range(31 - held if eligible else 32 - held, 31):
        add_earlier_leaf(views, number)
        views[f"/agent/planning/tasks/{number}/routing-assessment"]["state"] = "stale"
    if not eligible:
        views["/agent/planning/tasks/31/routing-assessment"]["state"] = "stale"
    return scope, views, capacity_rows, dispatched, respond


def add_peer(views, capacity_rows, role):
    """A second registered actor of a role, with its own team row and its own capacity answer."""
    actors, members = views[_ROSTER_PATH], views[_TEAM_PATH]["members"]
    actor = next(row for row in actors if row["role"] == role)
    member = next(row for row in members if row["role"] == role)
    peer = deepcopy(actor)
    peer.update(id=actor["id"] + 10, profile_id=actor["profile_id"] + 10)
    peer["eligible_model_bindings"][0].update(id=peer["id"] + 30, model_catalog_id=peer["id"])
    actors.append(peer)
    members.append(dict(deepcopy(member), actor_id=peer["id"], profile_key=f"peer-{role}"))
    capacity_rows[peer["id"]] = dict(deepcopy(capacity_rows[actor["id"]]), actor_id=peer["id"],
                                     catalog_entry_id=peer["id"])
    return peer


def seen_at(views, capacity_rows, at):
    """Give two workspaces the same contact and reading times, so that their holds compare."""
    for row in views[_TEAM_PATH]["members"]:
        row["last_seen_at"] = at
    for row in capacity_rows.values():
        for window in row["windows"]:
            window["observed_at"] = at


def outcome_of(hold):
    return dict(reason=str(hold), owner=hold.owner, task=hold.task, contact=hold.contact, codes=hold.codes,
                action=hold.corrective_action, roles=hold.role_details, summary=hold.routing_summary,
                prior=hold.prior_team_details, queue=hold.queue_holds)


class Polls:
    """One writer against the mock service. Records each request with the pass that sent it."""

    def __init__(self, scope, respond, monkeypatch, *, change=None, clock=None):
        self.scope, self.respond, self.change = scope, respond, change
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self.requests, self.passes, self.keys, self.phase = [], [], [], "dispatch"
        original = iteration_coordinator.select

        async def select(writer, now, evidence, *, selected=None):
            self.phase = "selection" if selected is None else "confirmation"
            try:
                return await original(writer, now, evidence, selected=selected)
            finally:
                self.phase = "dispatch"

        monkeypatch.setattr(iteration_coordinator, "select", select)

    async def serve(self, request):
        path = request.url.path.removeprefix("/api")
        query = request.url.query.decode()
        self.requests.append((request.method, f"{path}?{query}" if query else path))
        self.passes.append(self.phase)
        if path == "/agent/assignments":
            self.keys.append(request.headers["Idempotency-Key"])
        reply = self.change(self, path, request) if self.change else None
        return reply if reply is not None else self.respond(request)

    async def __aenter__(self):
        from app.services.pm_harness_service import INSTALLATION_PREFIX

        self.http = httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(self.serve))
        self.writer = await activate(self.scope, Connection(self.http, INSTALLATION_PREFIX + "c" * 64), 0)
        return self

    async def __aexit__(self, *unused):
        await self.http.aclose()

    async def poll(self):
        self.requests.clear()
        self.passes.clear()
        try:
            return await tick(self.writer, clock=self.clock)
        except Pause as hold:
            return outcome_of(hold)

    def sent(self, path, phase=None):
        return sum(target.split("?")[0] == path and (phase is None or sent_in == phase)
                   for (_, target), sent_in in zip(self.requests, self.passes))

    def capacity_reads(self, phase="selection"):
        return Counter(int(target.rsplit("=", 1)[1]) for (_, target), sent_in in zip(self.requests, self.passes)
                       if target.startswith("/supplier-capacity?") and sent_in == phase)


def without_carrying(monkeypatch):
    """The read behaviour in which every task reads for itself: the reference for holds and writes."""
    from app.cli.iteration_reads import PassAnswers

    monkeypatch.setattr(iteration_coordinator, "PassAnswers", lambda carry, tally=None: PassAnswers(False, tally))


async def both_ways(build, monkeypatch, *, change=None, clock=None, polls=1):
    """Run the same polls without and with carrying, and return what each sent and reported."""
    results, at = [], datetime.now(timezone.utc).isoformat()
    for carrying in (False, True):
        with monkeypatch.context() as patch:
            if not carrying:
                without_carrying(patch)
            scope, views, capacity_rows, dispatched, respond = build()
            seen_at(views, capacity_rows, at)
            service = change(views, capacity_rows) if change else None
            async with Polls(scope, respond, patch, change=service, clock=clock() if clock else None) as run:
                outcomes, requests, passes = [], [], []
                for _ in range(polls):
                    outcomes.append(await run.poll())
                    requests.append(list(run.requests))
                    passes.append(list(run.passes))
            results.append(dict(outcomes=outcomes, requests=requests, passes=passes, keys=list(run.keys),
                                commands=list(dispatched), run=run))
    return results


def paths(requests):
    return Counter(target.split("?")[0] for _, target in requests)


@pytest.mark.parametrize("kinds", [
    pytest.param(None, id="five-actors"),
    pytest.param(("codex", "claude-code", "pi"), id="small-mixed"),
    pytest.param(("future-runtime",) * 3, id="new-runtime"),
])
async def test_held_tasks_share_plan_and_capacity_answers(kinds, monkeypatch):
    def build(eligible):
        def make():
            scope, views, capacity_rows, dispatched, respond = held_workspace(4, eligible=eligible)
            if kinds is None:
                add_peer(views, capacity_rows, "worker")
                add_peer(views, capacity_rows, "verifier")
            else:
                for row, kind in zip(views[_TEAM_PATH]["members"], (kinds[2], kinds[0], kinds[1])):
                    row["kind"] = kind
                views[_HARNESS_PATH]["installations"][0]["kind"] = kinds[2]
            return scope, views, capacity_rows, dispatched, respond
        return make

    # Nothing eligible: the plan is read once instead of four times, each actor's capacity once instead of four.
    base, head = await both_ways(build(False), monkeypatch)
    assert base["outcomes"] == head["outcomes"] and head["outcomes"][0]["reason"] == "refresh_assessment"
    assert (len(base["requests"][0]), len(head["requests"][0])) == (45, 33)
    saved = paths(base["requests"][0]) - paths(head["requests"][0])
    assert saved == Counter({_PLAN_PATH: 3, "/supplier-capacity": 9})
    assert not paths(head["requests"][0]) - paths(base["requests"][0])

    # The same tasks before an eligible one: the confirmation reads everything, and the same command is sent.
    base, head = await both_ways(build(True), monkeypatch)
    assert (len(base["requests"][0]), len(head["requests"][0])) == (117, 101)
    assert base["outcomes"] == head["outcomes"] and head["outcomes"][0]["action"] == "assigned"
    assert base["commands"] == head["commands"] and len(head["commands"]) == 1
    assert base["keys"] == head["keys"]


@pytest.mark.parametrize("held, eligible, resolved", [
    pytest.param(0, True, False, id="assigns-without-held-tasks"),
    pytest.param(1, False, False, id="one-held-task"),
    pytest.param(3, True, True, id="selects-a-review-first"),
])
async def test_poll_of_one_task_sends_every_read(held, eligible, resolved, monkeypatch):
    def build():
        scope, views, capacity_rows, dispatched, respond = held_workspace(held, eligible=eligible)
        if resolved:
            views["/tasks/31"]["status"] = "resolved"
            preview = views["/agent/tasks/31/routing-preview"]
            preview.update(purpose="verification")
            preview["eligible_candidates"][0].update(actor_id=17, profile_id=27, model_binding_id=47)
        return scope, views, capacity_rows, dispatched, respond

    base, head = await both_ways(build, monkeypatch)
    assert head["requests"] == base["requests"] and head["outcomes"] == base["outcomes"]
    assert base["requests"][0]


async def test_each_actor_is_read_once_and_judged_on_its_own_answer(monkeypatch):
    def build():
        scope, views, capacity_rows, dispatched, respond = held_workspace(3, eligible=False)
        peer = add_peer(views, capacity_rows, "worker")
        views["/tasks/29"]["routing_check"]["assignee_profile_id"] = peer["profile_id"]
        return scope, views, capacity_rows, dispatched, respond

    base, head = await both_ways(build, monkeypatch)
    assert head["outcomes"] == base["outcomes"]
    assert head["run"].capacity_reads() == Counter({15: 1, 16: 1, 17: 1, 26: 1})
    assert base["run"].capacity_reads() == Counter({15: 3, 17: 3, 16: 2, 26: 1})


async def test_exhausted_actor_alone_holds_on_a_shared_account(monkeypatch):
    def build():
        scope, views, capacity_rows, dispatched, respond = held_workspace(3, eligible=False)
        peer = add_peer(views, capacity_rows, "worker")
        views["/tasks/30"]["routing_check"]["assignee_profile_id"] = peer["profile_id"]
        # Same account and model as the first worker, with nothing left.
        capacity_rows[peer["id"]].update(account_id=3, catalog_key="worker", available_units="0")
        return scope, views, capacity_rows, dispatched, respond

    base, head = await both_ways(build, monkeypatch)
    assert head["outcomes"] == base["outcomes"]
    hold = head["outcomes"][0]
    assert (hold["reason"], hold["owner"], hold["task"]) == ("check_capacity_units", "worker", 30)
    assert head["run"].capacity_reads()[26] == 1 and head["run"].capacity_reads()[16] == 1


@pytest.mark.parametrize("field, value", [
    ("id", 99), ("revision", 2), ("model_catalog_id", 99),
])
def test_capacity_identity_names_the_binding(field, value):
    from app.cli.iteration_reads import capacity_identity

    binding = dict(id=46, revision=1, model_catalog_id=16)
    assert capacity_identity(binding) != capacity_identity(dict(binding, **{field: value}))


def _change_at_task(number, apply, *, phase="selection"):
    """Change the mock service once, when the task `number` is read in `phase`."""
    def factory(views, capacity_rows):
        done = []

        def change(run, path, request):
            if path == f"/tasks/{number}" and run.phase == phase and not done:
                done.append(True)
                apply(views, capacity_rows)
        return change
    return factory


def _member(views, role):
    return next(row for row in views[_TEAM_PATH]["members"] if row["role"] == role)


def _actor(views, role):
    return next(row for row in views[_ROSTER_PATH] if row["role"] == role)


def _peer_change(**changes):
    def apply(views, capacity_rows):
        views[_ROSTER_PATH][-1].update(changes)
    return apply


def _topology(views, capacity_rows):
    views[_TEAM_PATH]["topology_revision"] = 3
    for actor in views[_ROSTER_PATH]:
        actor["topology_revision"] = 3


_ROSTER_AND_TEAM_CHANGES = [
    pytest.param(_peer_change(enabled=False), id="enabled"),
    pytest.param(_peer_change(lifecycle_state="disabled"), id="lifecycle"),
    pytest.param(_peer_change(scopes=["tasks:read"]), id="scopes"),
    pytest.param(_peer_change(project_access=False), id="project-access"),
    pytest.param(lambda views, rows: views[_ROSTER_PATH][-1]["eligible_model_bindings"][0].update(revision=2),
                 id="binding-revision"),
    pytest.param(lambda views, rows: views[_ROSTER_PATH][-1]["eligible_model_bindings"][0].update(
        model_catalog={"revision": 2}), id="catalog-revision"),
    pytest.param(_peer_change(queue_revision=2), id="queue-revision"),
    pytest.param(lambda views, rows: views[_TEAM_PATH]["members"][-1].update(running_runs=1), id="running-work"),
    pytest.param(_topology, id="topology-revision"),
    pytest.param(lambda views, rows: views[_TEAM_PATH]["members"][-1].update(acknowledgement_state="stale"),
                 id="acknowledgement"),
    pytest.param(lambda views, rows: _member(views, "worker").update(handoff={"runtime_instance_id": "replaced"}),
                 id="runtime-instance"),
]


@pytest.mark.parametrize("apply", _ROSTER_AND_TEAM_CHANGES)
async def test_changed_roster_or_team_status_reads_both_answers_again(apply, monkeypatch):
    def build():
        scope, views, capacity_rows, dispatched, respond = held_workspace(3, eligible=False)
        add_peer(views, capacity_rows, "worker")
        return scope, views, capacity_rows, dispatched, respond

    base, head = await both_ways(build, monkeypatch, change=_change_at_task(30, apply))
    assert head["outcomes"] == base["outcomes"]
    run = head["run"]
    assert run.capacity_reads() == Counter({15: 2, 16: 2, 17: 2})
    assert run.sent(_PLAN_PATH, "selection") == 2


def _contact(key):
    def apply(views, capacity_rows):
        # Another time that is still fresh: a time ahead of the clock would hold the role instead.
        moved = (datetime.fromisoformat(_member(views, "worker")["last_seen_at"]) - timedelta(seconds=1)).isoformat()
        for row in (_member(views, "worker"), _actor(views, "worker")):
            row[key] = 1 if key == "age_seconds" else moved
    return apply


@pytest.mark.parametrize("key", ["last_seen_at", "last_contact", "updated_at", "age_seconds"])
async def test_contact_time_alone_keeps_the_answers(key, monkeypatch):
    base, head = await both_ways(lambda: held_workspace(3, eligible=False), monkeypatch,
                                 change=_change_at_task(30, _contact(key)))
    assert head["outcomes"] == base["outcomes"] and head["outcomes"][0]["reason"] == "refresh_assessment"
    # Every task got as far as its assessment, so each of them needed both answers.
    assert sum("routing-assessment" in target for _, target in head["requests"][0]) == 3
    assert head["run"].capacity_reads() == Counter({15: 1, 16: 1, 17: 1})
    assert head["run"].sent(_PLAN_PATH, "selection") == 1


async def test_task_without_an_iteration_revision_reads_the_plan_for_itself(monkeypatch):
    def build():
        scope, views, capacity_rows, dispatched, respond = held_workspace(3, eligible=False)
        for number in (29, 30, 31):
            del views[f"/tasks/{number}"]["iteration_revision"]
        return scope, views, capacity_rows, dispatched, respond

    base, head = await both_ways(build, monkeypatch)
    assert head["outcomes"] == base["outcomes"]
    assert head["run"].sent(_PLAN_PATH, "selection") == 3
    assert head["run"].capacity_reads() == Counter({15: 1, 16: 1, 17: 1})


def _read_by_the_second_task(apply, *, holds=None):
    """The second task reads a changed roster and team status, and the third reads the old ones again.

    `holds` makes the second task hold on its own before it uses capacity or plan.
    """
    def factory(views, capacity_rows):
        if holds:
            holds(views)
        before = {}

        def change(run, path, request):
            if path == "/tasks/30" and not before:
                before.update({key: deepcopy(views[key]) for key in (_TEAM_PATH, _ROSTER_PATH)})
                apply(views, capacity_rows)
            elif path == "/tasks/31":
                views.update(before)
        return change
    return factory


def _holds_on_its_model_alias(views, number):
    """The task asks for a model alias that no binding of the worker carries."""
    views[f"/tasks/{number}"]["brief"]["routing"]["first_rung"]["configured_model_alias"] = "another-alias"


def _holds_on_its_model(views):
    """The second task holds after the roster and the team status, before capacity and plan."""
    _holds_on_its_model_alias(views, 30)


def _holds_on_its_routing_check(views):
    """A routing hold reads the team status and the roster for itself."""
    views["/tasks/30"]["routing_check"].update(consistent=False, issues=[
        {"severity": "conflict", "code": "first_rung_not_assignee_model", "field": "first_rung"}])


def _team_not_ready(views, capacity_rows):
    """A task that reads this team status holds before it reads the roster."""
    views[_TEAM_PATH]["runtime_ready"] = False
    _member(views, "worker").update(runtime_ready=False, acknowledgement_state="stale",
                                    blocker_codes=["runtime_acknowledgement_stale"])


async def _returned(apply, holds, monkeypatch):
    def build():
        scope, views, capacity_rows, dispatched, respond = held_workspace(3, eligible=False)
        add_peer(views, capacity_rows, "worker")
        return scope, views, capacity_rows, dispatched, respond

    base, head = await both_ways(build, monkeypatch, change=_read_by_the_second_task(apply, holds=holds))
    assert head["outcomes"] == base["outcomes"] and not head["commands"]
    return head["run"]


@pytest.mark.parametrize("holds", [None, _holds_on_its_model], ids=["uses-the-answers", "holds-first"])
@pytest.mark.parametrize("apply", _ROSTER_AND_TEAM_CHANGES)
async def test_change_that_a_task_read_and_that_returned_leaves_nothing_carried(apply, holds, monkeypatch):
    run = await _returned(apply, holds, monkeypatch)
    # Every task that needs the two answers reads them: all three, or the first and the last.
    reads = 2 if holds else 3
    assert run.capacity_reads() == Counter({15: reads, 16: reads, 17: reads})
    assert run.sent(_PLAN_PATH, "selection") == reads


@pytest.mark.parametrize("apply, holds", [
    pytest.param(_peer_change(queue_revision=2), _holds_on_its_routing_check, id="roster-of-a-routing-hold"),
    pytest.param(lambda views, rows: views[_TEAM_PATH]["members"][-1].update(running_runs=1),
                 _holds_on_its_routing_check, id="team-status-of-a-routing-hold"),
    pytest.param(_peer_change(running_runs=1), _holds_on_its_model, id="running-work-in-the-roster"),
    pytest.param(_team_not_ready, None, id="team-status-before-the-roster"),
])
async def test_every_read_of_the_roster_or_team_status_counts(apply, holds, monkeypatch):
    run = await _returned(apply, holds, monkeypatch)
    assert run.capacity_reads() == Counter({15: 2, 16: 2, 17: 2})
    assert run.sent(_PLAN_PATH, "selection") == 2


def _revised_plan(**changes):
    def apply(views, capacity_rows):
        views[_PLAN_PATH]["closure"]["revision"] = 2
        for task in views["/iterations/9/tasks"]:
            task["iteration_revision"] = 2
        for key, value in changes.items():
            if key == "closed_on":
                views[_PLAN_PATH]["closure"]["closed_on"] = value
            else:
                views[_PLAN_PATH][key] = value
    return apply


@pytest.mark.parametrize("changes, reason", [
    pytest.param({}, "refresh_assessment", id="still-favourable"),
    pytest.param({"risk_count": 1}, "review_plan", id="risk"),
    pytest.param({"checkpoints_done": 5}, "review_plan", id="checkpoint"),
    pytest.param({"supplier_quota_issues": [{"code": "supplier_quota_unknown", "account_id": 3}]},
                 "review_plan_quota", id="quota-finding"),
    pytest.param({"closed_on": "2026-01-01"}, "review_plan", id="closed"),
])
async def test_moved_iteration_revision_reads_the_plan_at_the_next_task(changes, reason, monkeypatch):
    base, head = await both_ways(lambda: held_workspace(3, eligible=False), monkeypatch,
                                 change=_change_at_task(30, _revised_plan(**changes)))
    assert head["outcomes"] == base["outcomes"]
    assert head["outcomes"][0]["reason"] == reason
    assert head["run"].sent(_PLAN_PATH, "selection") == 2
    assert head["run"].capacity_reads() == Counter({15: 1, 16: 1, 17: 1})


@pytest.mark.real_working_day  # the coordinator reads its own clock, so the plan has to hold the real day
@pytest.mark.sqlite
@pytest.mark.parametrize("kinds", [
    pytest.param(("effort", "brief", "dependency"), id="task-edits"),
    pytest.param(("approval", "model target"), id="approval-and-model-target"),
    pytest.param(("capacity row", "vacation", "calendar", "project target"), id="capacity-and-dates"),
])
async def test_plan_changes_of_the_service_move_the_revision_a_task_reports(
    kinds, db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch,
):
    """Each plan change made through the service's own routes, between the two tasks of one selection pass."""
    team, routed, project, iteration = await routed_task_workspace(
        db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch)
    controller = team.manifest.controller
    worker, verifier = team.manifest.workers[0], team.manifest.verifiers[0]
    pm = team.actors[controller.actor_key]
    spare = await team_member_factory(iteration=iteration)
    aside, prerequisite = [await task_factory(iteration=iteration, project_id=project.id, is_deferred=True)
                           for _ in range(2)]
    # Two tasks that wait for their assessment. The routed task stays out, so no poll assigns anything.
    routed.is_deferred = True
    for _ in range(2):
        waiting = await task_factory(iteration=iteration, project_id=project.id, priority=1, status="planned",
                                     tags=json.dumps(["agent", "cap:code"]), effort_days=1)
        waiting.assignee_id, waiting.parent_id = routed.assignee_id, routed.parent_id
        waiting.start_date = waiting.end_date = routed.start_date
        await TaskBriefService(db_session).apply_brief(waiting, TaskBrief(
            goal="Update guide", scope="Check instructions", verification="Repeat the example",
            acceptance_criteria=[BriefCriterion(id="example", text="The example is reproducible")],
            routing=TaskRouting(first_rung=RoutingRung(catalog_key=worker.default_model_binding_key),
                                reviewer=RoutingReviewer(catalog_key=verifier.default_model_binding_key,
                                                         profile_id=team.actors[verifier.actor_key].profile_id))),
            enforce=False)
    # A model target needs an account that serves the model.
    quota = SupplierQuotaService(db_session)
    account = await quota.create_account(SupplierAccountCreate(
        name="Disposable subscription", provider="qualification-provider", harness="lab-runtime", kind="subscription"))
    await quota.link_actor(account["id"], team.actors[worker.actor_key].id, SupplierActorLink())
    await db_session.commit()
    today, model = routed.start_date, worker.default_model_binding_key
    ids = dict(iteration=iteration.id, project=project.id, aside=aside.id, prerequisite=prerequisite.id,
               spare=spare.id, calendar=iteration.calendar_id)
    service = httpx.ASGITransport(app=app)

    async with httpx.AsyncClient(base_url="http://localhost:8001", transport=service) as operator_client:
        async def read(path):
            response = await operator_client.get(f"/api{path}", headers=ADMIN)
            assert response.is_success, response.text
            return response.json()

        async def change(method, path, body):
            response = await operator_client.request(method, f"/api{path}", json=body, headers=ADMIN)
            assert response.is_success, (path, response.text)

        async def on_aside(method, suffix, body, **revisions):
            current = await read(f"/tasks/{ids['aside']}")
            await change(method, f"/tasks/{ids['aside']}{suffix}",
                         {**body, **{name: current[field] for name, field in revisions.items()}})

        changes = {
            "effort": partial(on_aside, "PUT", "", {"effort_hours": 3}, expected_version="version"),
            "brief": partial(on_aside, "PUT", "", {"brief": {
                "goal": "Another goal", "scope": "Check instructions", "verification": "Repeat the example",
                "acceptance_criteria": [{"id": "example", "text": "The example is reproducible"}]}},
                expected_version="version"),
            "dependency": partial(on_aside, "POST", "/dependencies", {"depends_on_id": ids["prerequisite"]},
                                  expected_version="version"),
            "approval": partial(on_aside, "POST", "/approvals", {"approver_name": "Owner", "reason": "Approved"},
                                brief_revision="brief_revision", artifact_revision="artifact_revision"),
            "capacity row": partial(change, "POST", f"/iterations/{ids['iteration']}/team",
                                    {"name": "Helper", "position": "Writer"}),
            "vacation": partial(change, "POST", f"/team-members/{ids['spare']}/vacations",
                                {"start_date": str(today), "end_date": str(today)}),
            "calendar": partial(change, "PUT", f"/calendars/{ids['calendar']}", {"name": "Changed", "holidays": []}),
            "project target": partial(change, "PUT", f"/projects/{ids['project']}",
                                      {"target_date": str(today + timedelta(days=30))}),
            "model target": partial(change, "PUT", f"/iterations/{ids['iteration']}/model-targets/{model}",
                                    {"target_utilization_percent": 40}),
        }
        pending, seen = [], []

        async def serve(request):
            path = request.url.path
            found = re.fullmatch(r"/api/tasks/(\d+)", path)
            if found and len(seen) == 1 and pending:
                await pending.pop()()
            response = await service.handle_async_request(request)
            await response.aread()
            if found:
                seen.append(response.json())
            if path == "/api/agent/planning/iterations/%d/readiness" % ids["iteration"]:
                plan = response.json()
                plans.append(plan["closure"]["revision"])
                plan.update(checkpoints_done=6, risk_count=0, supplier_quota_issues=[], has_schedule=True,
                            inverted_dependencies=[])
                return httpx.Response(200, json=plan)
            if path == "/api/supplier-capacity":
                forecast = response.json()
                row, = forecast["agents"]
                row.update(account_id=3, account_kind="subscription", status="available", available_units="14",
                           observation={"state": "current"}, windows=[dict(
                               stale=False, remaining="14", reset_pending=False,
                               observed_at=datetime.now(timezone.utc).isoformat())])
                return httpx.Response(200, json=forecast)
            return response

        plans, moved_versions = [], {}
        async with httpx.AsyncClient(base_url="http://localhost:8001",
                                     transport=httpx.MockTransport(serve)) as client:
            await acknowledge_runtimes(client, team, worker, verifier)
            installation, credential = await attach_installation(
                client, pm, team.sink.keys[controller.actor_key], controller.default_model_binding_key, tmp_path,
                "host")
            writer = await activate(Scope(project.id, iteration.id, pm.id, installation),
                                    Connection(client, credential), 0)

            async def poll():
                seen.clear()
                plans.clear()
                with pytest.raises(Pause) as held:
                    await tick(writer)
                return str(held.value)

            assert await poll() == "refresh_assessment" and len(plans) == 1
            for kind in kinds:
                apply = changes[kind]
                versions = {task["id"]: task["version"] for task in await read(f"/iterations/{ids['iteration']}/tasks")
                            for task in [task, *task["children"]]}
                pending[:] = [apply]
                reason = await poll()
                first, second = seen
                assert not pending and second["iteration_revision"] > first["iteration_revision"], kind
                moved_versions[kind] = second["version"] != versions[second["id"]]
                # A task whose own version moved is held before it needs the plan, with or without carried answers.
                assert len(plans) == (1 if moved_versions[kind] else 2), (kind, reason)
                if not moved_versions[kind]:
                    assert plans[1] == second["iteration_revision"], kind

    # These leave the tasks' versions, so the second task reads the plan again.
    assert not any(moved_versions.get(kind) for kind in ("effort", "brief", "dependency", "approval")), moved_versions


def _capacity(role_id, **changes):
    def apply(views, capacity_rows):
        capacity_rows[role_id].update(deepcopy(changes))
    return apply


def _plan(**changes):
    def apply(views, capacity_rows):
        views[_PLAN_PATH].update(deepcopy(changes))
    return apply


_QUOTA_FINDING = {"supplier_quota_issues": [{"code": "supplier_quota_drift", "account_id": 3}]}
# Changes that move neither the iteration revision nor the roster or team status.
_UNSEEN_CHANGES = [
    pytest.param(_capacity(16, available_units="0"), "check_capacity_units", id="quota-reading"),
    pytest.param(_capacity(16, observation={"state": "paused"}), "wait_session_limit", id="session-limit"),
    pytest.param(_capacity(17, observation={"state": "exhausted"}), "wait_quota_hold", id="dispatch-hold"),
    pytest.param(_capacity(16, status="unavailable"), "check_capacity_availability", id="account-disabled"),
    pytest.param(_capacity(16, account_id=None), "check_capacity_account", id="account-link"),
    pytest.param(_capacity(16, account_kind="api", observation={"state": "unknown"}), "check_capacity_units",
                 id="cost-allocation"),
    pytest.param(_plan(**_QUOTA_FINDING), "review_plan_quota", id="account-limit-or-model-weight"),
    pytest.param(_plan(risk_count=1), "review_plan", id="other-iteration-or-new-day"),
]


@pytest.mark.parametrize("apply, reason", _UNSEEN_CHANGES)
async def test_unseen_change_is_held_by_the_confirmation_pass(apply, reason, monkeypatch):
    """A later task may use the carried answer. The confirmation reads it again and nothing is assigned."""
    at = datetime.now(timezone.utc).isoformat()
    with monkeypatch.context() as patch:
        without_carrying(patch)
        scope, views, capacity_rows, dispatched, respond = held_workspace(2)
        seen_at(views, capacity_rows, at)
        apply(views, capacity_rows)
        async with Polls(scope, respond, patch) as reference:
            expected = await reference.poll()
    assert expected["reason"] == reason and not dispatched

    scope, views, capacity_rows, dispatched, respond = held_workspace(2)
    seen_at(views, capacity_rows, at)
    change = _change_at_task(30, apply)(views, capacity_rows)
    async with Polls(scope, respond, monkeypatch, change=change) as run:
        held = await run.poll()
    assert held == expected and not dispatched
    assert ("POST", "/agent/assignments") not in run.requests
    assert run.sent("/tasks/29", "confirmation") == 1


@pytest.mark.parametrize("apply, reason", _UNSEEN_CHANGES)
async def test_unseen_change_waits_for_the_next_poll_when_nothing_is_eligible(apply, reason, monkeypatch):
    scope, views, capacity_rows, dispatched, respond = held_workspace(3, eligible=False)
    change = _change_at_task(30, apply)(views, capacity_rows)
    async with Polls(scope, respond, monkeypatch, change=change) as run:
        first = await run.poll()
        written = [method for method, path in run.requests if method != "GET"]
        second = await run.poll()
    assert first["reason"] == "refresh_assessment" and written == [] and not dispatched
    assert second["reason"] == reason


def _revoke_work_scope(views, capacity_rows):
    _actor(views, "worker")["scopes"].remove("work:execute")


def _revoke_grant(views, capacity_rows):
    _actor(views, "worker")["project_access"] = False


def _leave_team(views, capacity_rows):
    views[_TEAM_PATH]["members"].remove(_member(views, "worker"))


def _stale_acknowledgement(views, capacity_rows):
    _member(views, "worker").update(runtime_ready=False, acknowledgement_state="stale",
                                    blocker_codes=["runtime_acknowledgement_stale"])


@pytest.mark.parametrize("apply, reason", [
    pytest.param(_revoke_work_scope, "check_role_access", id="scope"),
    pytest.param(_revoke_grant, "check_role_access", id="grant"),
    pytest.param(_leave_team, "check_team_membership", id="team"),
    pytest.param(_stale_acknowledgement, "reconnect_runtime", id="acknowledgement"),
])
async def test_withdrawn_role_holds_at_the_next_task(apply, reason, monkeypatch):
    base, head = await both_ways(lambda: held_workspace(2), monkeypatch, change=_change_at_task(30, apply))
    assert head["outcomes"] == base["outcomes"]
    hold = head["outcomes"][0]
    assert (hold["reason"], hold["task"]) == (reason, 30)
    assert not head["commands"] and not base["commands"]


@pytest.mark.parametrize("apply", [
    pytest.param(lambda views, rows: _actor(views, "pm")["scopes"].remove("planning:read"), id="scope"),
    pytest.param(lambda views, rows: _actor(views, "pm").update(project_access=False), id="grant"),
])
async def test_withdrawn_pm_access_holds_at_the_next_task(apply, monkeypatch):
    base, head = await both_ways(lambda: held_workspace(2), monkeypatch, change=_change_at_task(30, apply))
    assert head["outcomes"] == base["outcomes"]
    hold = head["outcomes"][0]
    assert (hold["reason"], hold["task"], hold["owner"]) == ("check_role_access", 30, "pm")
    assert not head["commands"]


def _refuse_after_first_task(route):
    """403 on one route from the moment the second task is read, and from then on."""
    def factory(views, capacity_rows):
        refused = []

        def change(run, path, request):
            if path == "/tasks/30":
                refused.append(True)
            if path == route and refused:
                return httpx.Response(403, json={"detail": "private service detail"})
        return change
    return factory


@pytest.mark.parametrize("route", ["/supplier-capacity", _PLAN_PATH])
async def test_refused_read_holds_no_later_than_the_confirmation(route, monkeypatch):
    scope, views, capacity_rows, dispatched, respond = held_workspace(2)
    async with Polls(scope, respond, monkeypatch, change=_refuse_after_first_task(route)(views, capacity_rows)) as run:
        held = await run.poll()
    assert held["reason"] == "check_access" and not dispatched
    assert ("POST", "/agent/assignments") not in run.requests
    assert run.sent(route, "selection") == (3 if route == "/supplier-capacity" else 1)

    scope, views, capacity_rows, dispatched, respond = held_workspace(3, eligible=False)
    async with Polls(scope, respond, monkeypatch, change=_refuse_after_first_task(route)(views, capacity_rows)) as run:
        first = await run.poll()
        written = [method for method, path in run.requests if method != "GET"]
        second = await run.poll()
    assert first["reason"] == "refresh_assessment" and written == [] and not dispatched
    # The refusal is still in place: the next poll reads for itself.
    assert second["reason"] == "check_access"


@pytest.mark.parametrize("route", ["/supplier-capacity", _PLAN_PATH])
@pytest.mark.parametrize("failure", ["timeout", "server_error", "not_json", "wrong_shape", "another_record"])
async def test_failed_read_is_never_carried(route, failure, monkeypatch):
    def broken(views, capacity_rows):
        failed = []

        def change(run, path, request):
            if path != route or failed:
                return None
            failed.append(True)
            if failure == "timeout":
                raise httpx.ReadTimeout("private service detail", request=request)
            if failure == "server_error":
                return httpx.Response(503, json={"detail": "private service detail"})
            if failure == "not_json":
                return httpx.Response(200, text="private service detail")
            if failure == "wrong_shape":
                return httpx.Response(200, json=["private service detail"])
            if path == _PLAN_PATH:
                return httpx.Response(200, json=dict(views[_PLAN_PATH], iteration_id=10))
            return httpx.Response(200, json={"agents": [capacity_rows[16]]})
        return change

    base, head = await both_ways(lambda: held_workspace(2), monkeypatch, change=broken, polls=2)
    assert head["outcomes"] == base["outcomes"]
    assert head["outcomes"][0]["reason"] != "assigned" and head["outcomes"][1]["action"] == "assigned"
    assert head["requests"][0] == base["requests"][0]
    assert any(target.split("?")[0] == route for _, target in head["requests"][1])


@pytest.mark.parametrize("route", ["/supplier-capacity", _PLAN_PATH, _TEAM_PATH])
async def test_rate_limited_read_holds_without_another_request(route, monkeypatch):
    def limited(views, capacity_rows):
        def change(run, path, request):
            if path == route:
                return httpx.Response(429, json={"detail": "private service detail"}, headers={"Retry-After": "60"})
        return change

    base, head = await both_ways(lambda: held_workspace(2), monkeypatch, change=limited)
    assert head["outcomes"] == base["outcomes"]
    assert head["outcomes"][0]["reason"] == "reconcile_server_state"
    assert head["requests"] == base["requests"] and not head["commands"]


@pytest.mark.parametrize("expiry", ["reset", "age"])
@pytest.mark.parametrize("refreshed", [False, True], ids=["old-reading", "new-reading"])
async def test_carried_capacity_that_expired_is_read_again(expiry, refreshed, monkeypatch):
    """Between two tasks the worker's window ends. Only the fresh answer decides."""
    from app.services.supplier_quota_service import STALE_AFTER

    later = [False]

    def clock():
        return lambda: datetime.now(timezone.utc) + timedelta(seconds=30 if later[0] else 0)

    def change(views, capacity_rows):
        later[0], start = False, datetime.now(timezone.utc)
        window = capacity_rows[16]["windows"][0]
        if expiry == "reset":
            window.update(observed_at=start.isoformat(), resets_at=(start + timedelta(seconds=10)).isoformat())
        else:
            window.update(observed_at=(start - STALE_AFTER + timedelta(seconds=10)).isoformat())

        def apply(views, capacity_rows):
            later[0] = True
            if refreshed:
                capacity_rows[16]["windows"] = [dict(stale=False, remaining="14", reset_pending=False,
                                                     observed_at=start.isoformat())]

        return _change_at_task(31, apply)(views, capacity_rows)

    base, head = await both_ways(lambda: held_workspace(1), monkeypatch, change=change, clock=clock)
    assert head["outcomes"] == base["outcomes"]
    hold_or_result = head["outcomes"][0]
    if refreshed:
        assert hold_or_result["action"] == "assigned" and len(head["commands"]) == 1
    else:
        assert (hold_or_result["reason"], hold_or_result["owner"], hold_or_result["task"]) == (
            "refresh_capacity", "worker", 31)
        assert not head["commands"]
    # One more read for that actor at the later task, none for the others.
    assert head["run"].capacity_reads() == Counter({15: 1, 16: 2, 17: 1})


async def test_no_answer_outlives_its_writer_or_process(tmp_path, monkeypatch, capsys):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, capacity_rows, dispatched, respond = held_workspace(3, eligible=False)
    async with Polls(scope, respond, monkeypatch) as run:
        first = await run.poll()
        sent = list(run.requests)
        views[_HARNESS_PATH].update(generation=2)
        run.writer = Writer(scope, Connection(run.http, "replacement-session"), 2, run.writer.expiry)
        assert await run.poll() == first
        assert run.requests == sent

    client_class = httpx.AsyncClient
    seen = []

    def trace(request):
        seen.append((request.method, request.url.path, request.url.query))
        return respond(request)

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(trace), **kw))
    runs = []
    for _ in range(2):
        views[_HARNESS_PATH].update(active_installation_id=None, generation=0)
        args = coordinator_args(tmp_path, monkeypatch, scope, INSTALLATION_PREFIX + "c" * 64)
        args.once = True
        files = {path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()}
        seen.clear()
        assert await host(args) == 2
        runs.append(list(seen))
        assert {path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()} == files
    assert runs[0] == runs[1]


async def test_writers_of_two_projects_read_only_for_themselves(monkeypatch):
    def second_workspace():
        scope, views, capacity_rows, dispatched, respond = held_workspace(3, eligible=False)
        views["/iterations/10"] = dict(views.pop("/iterations/9"), id=10, project_id=5)
        views["/projects/5"] = dict(views.pop("/projects/4"), id=5)
        views["/iterations/10/tasks"] = views.pop("/iterations/9/tasks")
        for task in views["/iterations/10/tasks"]:
            task.update(project_id=5, iteration_id=10)
        views["/agent/planning/iterations/10/readiness"] = dict(views.pop(_PLAN_PATH), iteration_id=10)
        return Scope(5, 10, scope.pm, scope.installation), views, capacity_rows, dispatched, respond

    refused = []

    def refuse(run, path, request):
        if refused and path == "/supplier-capacity":
            return httpx.Response(403, json={"detail": "private service detail"})

    first_scope, *_, first_respond = held_workspace(3, eligible=False)
    second_scope, *_, second_respond = second_workspace()
    async with Polls(first_scope, first_respond, monkeypatch) as first:
        async with Polls(second_scope, second_respond, monkeypatch, change=refuse) as second:
            alone = [await first.poll(), list(first.requests)]
            for run, scope in ((second, second_scope), (first, first_scope)):
                assert (await run.poll())["reason"] == "refresh_assessment"
                # Each writer's own first pass reads everything, whatever the other has just read.
                assert len(run.requests) == len(alone[1])
                assert run.sent("/supplier-capacity") == 3
                assert run.sent(f"/iterations/{scope.iteration}") == 1
            refused.append(True)
            held, judged = await asyncio.gather(second.poll(), first.poll())
    assert held["reason"] == "check_access" and judged == alone[0]
    assert all("/9" not in target and "/4" not in target for _, target in second.requests)
    assert all("/10" not in target and "/5" not in target for _, target in first.requests)


async def test_two_polls_of_one_writer_share_nothing_and_a_handover_stops_both(monkeypatch):
    scope, views, capacity_rows, dispatched, respond = held_workspace(2)
    async with Polls(scope, respond, monkeypatch) as alone:
        await alone.poll()
    expected = Counter(target for _, target in alone.requests)

    for handed_over in (False, True):
        scope, views, capacity_rows, dispatched, respond = held_workspace(2)
        arrived, both = [], asyncio.Event()

        class Gate(Polls):
            async def serve(self, request):
                if request.url.path == "/api/supplier-capacity" and not both.is_set():
                    arrived.append(True)
                    if len(arrived) == 2:
                        if handed_over:
                            views[_HARNESS_PATH].update(generation=2)
                        both.set()
                    await asyncio.wait_for(both.wait(), 5)
                return await super().serve(request)

        async with Gate(scope, respond, monkeypatch) as run:
            run.requests.clear()
            results = await asyncio.gather(tick(run.writer), tick(run.writer), return_exceptions=True)
        if handed_over:
            assert [str(result) for result in results] == ["writer_changed"] * 2
            assert not dispatched and ("POST", "/agent/assignments") not in run.requests
        else:
            assert [result["action"] for result in results] == ["assigned"] * 2
            # Both send their own reads, and the one command under one key is one assignment.
            assert Counter(target for _, target in run.requests) == expected + expected
            assert len(set(run.keys)) == 1 and dispatched[0] == dispatched[1]


async def test_confirmation_and_the_write_send_every_read(monkeypatch):
    scope, views, capacity_rows, dispatched, respond = held_workspace(1)
    async with Polls(scope, respond, monkeypatch) as run:
        assert (await run.poll())["action"] == "assigned"
    start = run.passes.index("confirmation")

    def task_reads(number):
        return [
            f"/tasks/{number}", _TEAM_PATH, "/agent/actors?include_disabled=true", _HARNESS_PATH,
            "/supplier-capacity?actor_id=15", "/supplier-capacity?actor_id=16", "/supplier-capacity?actor_id=17",
            _PLAN_PATH, f"/tasks/{number}/approvals", f"/agent/planning/tasks/{number}/routing-assessment",
        ]

    feasibility = next(target for _, target in run.requests[start:] if "reviewer-feasibility" in target)
    expected = [
        _HARNESS_PATH, "/agent/capabilities", "/iterations/9", "/projects/4", "/iterations/9/tasks",
        *task_reads(30), *task_reads(31), feasibility, "/agent/tasks/31/routing-preview",
        _HARNESS_PATH, "/agent/assignments", _HARNESS_PATH,
    ]
    assert [target for _, target in run.requests[start:]] == expected
    assert [(method, target) for method, target in run.requests[start:] if method != "GET"] == [
        ("POST", "/agent/tasks/31/routing-preview"), ("POST", "/agent/assignments")]


def _version_moves(views, capacity_rows):
    views["/tasks/31"]["version"] = 6


def _approval_waits(views, capacity_rows):
    views["/tasks/31/approvals"]["waiting_on"] = [12]


def _reviewer_ineligible(views, capacity_rows):
    views["/agent/tasks/31/reviewer-feasibility"].update(
        status="blocked", observed_skill_levels={"python": 2}, blocker_codes=["required_skill_level_insufficient"])


def _assessment_changes(views, capacity_rows):
    views["/agent/planning/tasks/31/routing-assessment"]["assessment"]["id"] = 9
    views["/agent/tasks/31/reviewer-feasibility"].update(assessment_id=9)
    views["/agent/tasks/31/reviewer-feasibility"]["revisions"]["assessment"] = "9"
    views["/agent/tasks/31/routing-preview"]["assessment_id"] = 9


@pytest.mark.parametrize("apply, reason", [
    pytest.param(_version_moves, "refresh_task", id="version"),
    pytest.param(_approval_waits, "await_owner_approval", id="approval"),
    pytest.param(_reviewer_ineligible, "check_independent_reviewer", id="reviewer"),
    pytest.param(_assessment_changes, "refresh_selection", id="assessment"),
])
async def test_change_before_the_confirmation_is_not_written(apply, reason, monkeypatch):
    change = _change_at_task(31, apply, phase="confirmation")
    base, head = await both_ways(lambda: held_workspace(0), monkeypatch, change=change)
    assert head["outcomes"] == base["outcomes"] and head["outcomes"][0]["reason"] == reason
    assert not head["commands"] and ("POST", "/agent/assignments") not in head["requests"][0]

    # Behind a held task, whose answers the first pass carried, the poll reports what it would without them.
    base, head = await both_ways(lambda: held_workspace(1), monkeypatch, change=change)
    assert head["outcomes"] == base["outcomes"] and "assignment" not in head["outcomes"][0]
    assert not head["commands"] and ("POST", "/agent/assignments") not in head["requests"][0]


def _change_after(number, read, apply, *, undo=None):
    """Change the mock service once, after the task `number` has made its `read` in the selection pass.

    `read` is a path, and None stands for the task itself. The reply to that read shows the old state. `undo`
    restores it when the next task is read.
    """
    def factory(views, capacity_rows):
        task, due, done = [None], [], []

        def change(run, path, request):
            if done:
                if undo and path == f"/tasks/{number + 1}":
                    undo(views, capacity_rows)
                return
            if run.phase != "selection":
                return
            if due:
                done.append(apply(views, capacity_rows))
                return
            if path.startswith("/tasks/") and path.count("/") == 2:
                task[0] = int(path.rsplit("/", 1)[1])
            if task[0] == number and path == (read or f"/tasks/{number}"):
                due.append(True)
        return change
    return factory


_OWN_READS = pytest.mark.parametrize("read", [None, _TEAM_PATH, _ROSTER_PATH], ids=["task", "team-status", "roster"])


def _posted(result):
    return [requests for requests in result["requests"] if ("POST", "/agent/assignments") in requests]


@_OWN_READS
async def test_plan_edit_behind_a_tasks_own_read_costs_the_eligible_task_one_poll(read, monkeypatch):
    base, head = await both_ways(lambda: held_workspace(1), monkeypatch,
                                 change=_change_after(31, read, _revised_plan()), polls=2)
    assert base["outcomes"][0]["action"] == "assigned"
    assert head["outcomes"][0]["reason"] == "refresh_selection"
    assert len(_posted(head)) == 1 and head["outcomes"][1]["action"] == "assigned"
    assert head["commands"] == base["commands"][:1] and head["keys"] == base["keys"][:1]


@_OWN_READS
async def test_bad_plan_behind_a_tasks_own_read_is_reported_by_the_confirmation(read, monkeypatch):
    base, head = await both_ways(lambda: held_workspace(1), monkeypatch,
                                 change=_change_after(31, read, _revised_plan(risk_count=1)))
    assert not base["commands"] and not head["commands"] and not _posted(head)
    # The base holds at the task whose read the change followed, the confirmation at the first task it looks at.
    assert [(result["outcomes"][0]["reason"], result["outcomes"][0]["task"]) for result in (base, head)] == [
        ("review_plan", 31), ("review_plan", 30)]


@_OWN_READS
async def test_bad_plan_behind_a_held_task_is_reported_by_a_later_task(read, monkeypatch):
    base, head = await both_ways(lambda: held_workspace(2), monkeypatch,
                                 change=_change_after(30, read, _revised_plan(risk_count=1)))
    assert not base["commands"] and not head["commands"] and not _posted(head)
    assert [(result["outcomes"][0]["reason"], result["outcomes"][0]["task"]) for result in (base, head)] == [
        ("review_plan", 30), ("review_plan", 31)]
    assert head["run"].sent(_PLAN_PATH, "selection") == 2 and not head["run"].sent(_PLAN_PATH, "confirmation")


@_OWN_READS
async def test_bad_plan_behind_the_last_held_task_waits_for_the_next_poll(read, monkeypatch):
    base, head = await both_ways(lambda: held_workspace(3, eligible=False), monkeypatch,
                                 change=_change_after(31, read, _revised_plan(risk_count=1)), polls=2)
    assert [outcome["reason"] for outcome in base["outcomes"]] == ["review_plan"] * 2
    assert [outcome["reason"] for outcome in head["outcomes"]] == ["refresh_assessment", "review_plan"]
    assert all(method == "GET" for requests in head["requests"] for method, _ in requests)


def _disabled(role):
    def apply(views, capacity_rows):
        actor = _actor(views, role)
        actor["enabled"] = False
        capacity_rows[actor["id"]]["status"] = "unavailable"
    return apply


def _second_model(views, role):
    """Give the actor of a role a second model, which is not its default."""
    bindings = _actor(views, role)["eligible_model_bindings"]
    bindings.append(dict(bindings[0], id=99, model_catalog_key="other", model_catalog_id=99, is_default=False))
    _member(views, role)["binding_revisions"]["other"] = 1


def _default_moves(role):
    """The actor's default moves to its second model, which is then the one that capacity answers for."""
    def apply(views, capacity_rows):
        actor = _actor(views, role)
        if len(actor["eligible_model_bindings"]) == 1:
            _second_model(views, role)
        first, second = actor["eligible_model_bindings"]
        first["is_default"], second["is_default"] = False, True
        capacity_rows[actor["id"]].update(catalog_key="other", catalog_entry_id=99)
    return apply


_CHANGES_OF_AN_ACTOR = [
    pytest.param(role, change(role), of_capacity, of_member, id=f"{role}-{name}")
    for role in ("pm", "worker", "verifier")
    for name, change, of_capacity, of_member in (
        ("disabled", _disabled, "check_capacity_availability", "check_role_access"),
        ("default-model", _default_moves, "check_capacity_source", "verify_binding"),
    )
]


def _held_by(result, poll=0):
    hold = result["outcomes"][poll]
    return hold["reason"], hold["owner"], hold["task"]


@pytest.mark.parametrize("number", [31, 30], ids=["behind-its-own-read", "behind-a-held-tasks-read"])
@pytest.mark.parametrize("role, apply, of_capacity, of_member", _CHANGES_OF_AN_ACTOR)
async def test_eligible_task_is_not_assigned_with_an_actor_that_a_change_made_unfit(
    role, apply, of_capacity, of_member, number, monkeypatch,
):
    base, head = await both_ways(lambda: held_workspace(2), monkeypatch,
                                 change=_change_after(number, _ROSTER_PATH, apply))
    assert not base["commands"] and not head["commands"] and not _posted(head)
    assert _held_by(base) == (of_capacity, role, number)
    # Behind its own read, the confirmation is the first to read the roster again. Behind a held task, the
    # eligible task reads it itself.
    assert _held_by(head)[:2] == (of_member, role)
    assert head["run"].sent(_ROSTER_PATH, "confirmation") == (3 if number == 31 else 0)


@pytest.mark.parametrize("role, apply, of_capacity, of_member", _CHANGES_OF_AN_ACTOR)
async def test_actor_change_behind_a_held_tasks_roster_read_is_reported_by_a_later_task(
    role, apply, of_capacity, of_member, monkeypatch,
):
    base, head = await both_ways(lambda: held_workspace(3, eligible=False), monkeypatch,
                                 change=_change_after(30, _ROSTER_PATH, apply))
    assert _held_by(base) == (of_capacity, role, 30)
    assert _held_by(head) == (of_member, role, 31)
    assert not base["commands"] and not head["commands"]


@pytest.mark.parametrize("role, apply, of_capacity, of_member", _CHANGES_OF_AN_ACTOR)
async def test_actor_change_behind_the_last_roster_read_waits_for_the_next_poll(
    role, apply, of_capacity, of_member, monkeypatch,
):
    base, head = await both_ways(lambda: held_workspace(3, eligible=False), monkeypatch,
                                 change=_change_after(31, _ROSTER_PATH, apply), polls=2)
    assert _held_by(base)[:2] == (of_capacity, role)
    assert [outcome["reason"] for outcome in head["outcomes"]] == ["refresh_assessment", of_member]
    assert head["outcomes"][1]["owner"] == role
    assert all(method == "GET" for requests in head["requests"] for method, _ in requests)


def _assert_assigned_one_poll_earlier(base, head, role):
    """The base holds the whole poll on the capacity of the second task and assigns in its next poll."""
    assert _held_by(base)[1:] == (role, 30)
    assert base["outcomes"][1]["action"] == head["outcomes"][0]["action"] == "assigned"
    assert head["outcomes"][0]["task"] == 31
    assert head["commands"][0] == base["commands"][0] and head["keys"][0] == base["keys"][0]

    # The confirmation pass began after the change and sent every read itself, then came the one write.
    def held_task(number):
        return [f"/tasks/{number}", _TEAM_PATH, "/agent/actors?include_disabled=true", _HARNESS_PATH]

    requests = [(target, phase) for (_, target), phase in zip(head["requests"][0], head["passes"][0])]
    confirmation = [target for target, phase in requests if phase == "confirmation"]
    feasibility = next(target for target in confirmation if "reviewer-feasibility" in target)
    assert confirmation == [
        _HARNESS_PATH, "/agent/capabilities", "/iterations/9", "/projects/4", "/iterations/9/tasks",
        *held_task(29), *held_task(30), *held_task(31),
        "/supplier-capacity?actor_id=15", "/supplier-capacity?actor_id=16", "/supplier-capacity?actor_id=17",
        _PLAN_PATH, "/tasks/31/approvals", "/agent/planning/tasks/31/routing-assessment", feasibility,
        "/agent/tasks/31/routing-preview",
    ]
    assert [target for target, phase in requests if phase == "dispatch"] == [
        _HARNESS_PATH, "/agent/assignments", _HARNESS_PATH]


@pytest.mark.parametrize("role", ["worker", "verifier"])
async def test_change_of_an_actor_that_the_eligible_task_does_not_plan_does_not_delay_it(role, monkeypatch):
    def build():
        scope, views, capacity_rows, dispatched, respond = held_workspace(2)
        peer = add_peer(views, capacity_rows, role)
        for number in (29, 30):
            if role == "worker":
                views[f"/tasks/{number}"]["routing_check"]["assignee_profile_id"] = peer["profile_id"]
            else:
                views[f"/tasks/{number}"]["brief"]["routing"]["reviewer"]["profile_id"] = peer["profile_id"]
        return scope, views, capacity_rows, dispatched, respond

    def peer_disabled(views, capacity_rows):
        peer = views[_ROSTER_PATH][-1]
        peer["enabled"] = False
        capacity_rows[peer["id"]]["status"] = "unavailable"

    base, head = await both_ways(build, monkeypatch, change=_change_after(30, _ROSTER_PATH, peer_disabled), polls=2)
    assert base["outcomes"][0]["reason"] == "check_capacity_availability"
    _assert_assigned_one_poll_earlier(base, head, role)


@pytest.mark.parametrize("role", ["worker", "verifier"])
async def test_change_that_gives_the_eligible_task_its_model_does_not_delay_it(role, monkeypatch):
    """The actor's default is the model that the held tasks plan, and then the one that the last task plans."""
    def build():
        scope, views, capacity_rows, dispatched, respond = held_workspace(2)
        _second_model(views, role)
        choice = "first_rung" if role == "worker" else "reviewer"
        views["/tasks/31"]["brief"]["routing"][choice]["catalog_key"] = "other"
        binding = "executor_binding_id" if role == "worker" else "reviewer_binding_id"
        views["/agent/tasks/31/reviewer-feasibility"][binding] = 99
        if role == "worker":
            views["/agent/tasks/31/routing-preview"]["eligible_candidates"][0]["model_binding_id"] = 99
        return scope, views, capacity_rows, dispatched, respond

    base, head = await both_ways(build, monkeypatch,
                                 change=_change_after(30, _ROSTER_PATH, _default_moves(role)), polls=2)
    assert base["outcomes"][0]["reason"] == "check_capacity_source"
    _assert_assigned_one_poll_earlier(base, head, role)


def _second_reviewer_disabled(views, capacity_rows):
    views[_ROSTER_PATH][-1]["enabled"] = False
    capacity_rows[views[_ROSTER_PATH][-1]["id"]]["status"] = "unavailable"


@pytest.mark.parametrize("apply, first_of_base, reported", [
    pytest.param(_second_reviewer_disabled, ("check_capacity_availability", "verifier", 31),
                 ("verify_binding", "worker", 29), id="the-hold-that-ranks-first"),
    pytest.param(_revised_plan(risk_count=1), ("review_plan", "pm", 31), ("review_plan", "pm", 30),
                 id="a-plan-hold-that-stops-at-once"),
])
async def test_confirmation_reports_the_hold_that_the_next_poll_of_the_base_reports(
    apply, first_of_base, reported, monkeypatch,
):
    """An earlier task holds for a reason of its own, while the change arrives behind the last task's roster read."""
    def build():
        scope, views, capacity_rows, dispatched, respond = held_workspace(2)
        peer = add_peer(views, capacity_rows, "verifier")
        _holds_on_its_model_alias(views, 29)
        for number in (30, 31):
            views[f"/tasks/{number}"]["brief"]["routing"]["reviewer"]["profile_id"] = peer["profile_id"]
        views["/agent/tasks/31/reviewer-feasibility"].update(
            reviewer_profile_id=peer["profile_id"], reviewer_actor_id=peer["id"],
            reviewer_binding_id=peer["eligible_model_bindings"][0]["id"])
        views["/agent/tasks/31/routing-preview"]["reviewer_profile_id"] = peer["profile_id"]
        return scope, views, capacity_rows, dispatched, respond

    base, head = await both_ways(build, monkeypatch, change=_change_after(31, _ROSTER_PATH, apply), polls=2)
    assert (_held_by(base), _held_by(base, 1), _held_by(head)) == (first_of_base, reported, reported)
    assert head["outcomes"][0] == base["outcomes"][1]
    assert not head["commands"] and not _posted(head)


async def test_change_that_ends_before_a_read_would_show_it_is_not_seen(monkeypatch):
    """The worker's units run out and return between two reads of them. Only the confirmation is relied on."""
    change = _change_after(30, _ROSTER_PATH, _capacity(16, available_units="0"),
                           undo=_capacity(16, available_units="14"))
    base, head = await both_ways(lambda: held_workspace(2), monkeypatch, change=change)
    assert (base["outcomes"][0]["reason"], base["outcomes"][0]["task"]) == ("check_capacity_units", 30)
    assert head["outcomes"][0]["action"] == "assigned" and len(head["commands"]) == 1
    # The assignment rests on a pass that read all four answers for the task it names.
    assert head["run"].capacity_reads("confirmation") == Counter({15: 3, 16: 3, 17: 3})
    assert head["run"].sent(_PLAN_PATH, "confirmation") == 3


# -- the read tally ----------------------------------------------------------------------------------------------

_TALLY_FIELDS = {"read", "pass", "sent", "reused", "failed", "throttled", "ms"}


def _tally_names():
    from app.cli.iteration_reads import READ_NAMES

    return {name for name, _ in READ_NAMES} | {"other"}


async def _hosted(tmp_path, monkeypatch, capsys, scope, serve, *, report=True, origin="https://service.test"):
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    client_class = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client_class(transport=httpx.MockTransport(serve), **kw))
    args = coordinator_args(tmp_path, monkeypatch, scope, INSTALLATION_PREFIX + "c" * 64, origin=origin)
    args.once, args.report_reads = True, report
    capsys.readouterr()
    code = await host(args)
    captured = capsys.readouterr()
    return code, captured.out + captured.err


async def test_tally_matches_what_the_service_received(tmp_path, monkeypatch, capsys):
    sent_by = {}
    for carrying in (False, True):
        with monkeypatch.context() as patch:
            if not carrying:
                without_carrying(patch)
            scope, views, capacity_rows, dispatched, respond = held_workspace(4)
            received, phase = Counter(), ["activation"]
            original = iteration_coordinator.select

            async def select(writer, clock, evidence, *, selected=None, original=original, phase=phase):
                phase[0] = "selection" if selected is None else "confirmation"
                try:
                    return await original(writer, clock, evidence, selected=selected)
                finally:
                    phase[0] = "dispatch"

            patch.setattr(iteration_coordinator, "select", select)

            def serve(request, respond=respond, received=received, phase=phase):
                path = request.url.path.removeprefix("/api")
                if phase[0] != "activation" and path != "/agent/assignments":
                    received[re.sub(r"/\d+", "/{id}", path), phase[0]] += 1
                return respond(request)

            code, output = await _hosted(tmp_path, patch, capsys, scope, serve)
            assert code == 0
            sent_by[carrying] = received, json.loads(output)["reads"]

    from app.cli.iteration_reads import read_name

    for carrying, (received, rows) in sent_by.items():
        assert all(set(row) == _TALLY_FIELDS for row in rows)
        counted = Counter({(row["read"], row["pass"]): row["sent"] for row in rows})
        expected = Counter()
        for (route, phase), count in received.items():
            expected[read_name(route.replace("{id}", "7"), None), phase] += count
        assert counted == expected and not any(row["failed"] or row["throttled"] for row in rows)
    off = Counter({(row["read"], row["pass"]): row["sent"] for row in sent_by[False][1]})
    on = sent_by[True][1]
    reused = Counter({(row["read"], row["pass"]): row["reused"] for row in on if row["reused"]})
    assert reused == off - Counter({(row["read"], row["pass"]): row["sent"] for row in on})
    assert reused == Counter({("supplier_capacity", "selection"): 12, ("planning_readiness", "selection"): 4})
    assert not any(row["reused"] for row in sent_by[False][1])


async def test_tally_starts_again_with_each_poll_and_separates_throttled_reads(monkeypatch):
    from app.cli.iteration_reads import ReadTally
    from app.services.pm_harness_service import INSTALLATION_PREFIX

    scope, views, capacity_rows, dispatched, respond = held_workspace(2, eligible=False)
    reply = [None]

    def serve(request):
        if reply[0] and request.url.path == "/api/supplier-capacity":
            return reply[0]
        return respond(request)

    tally = ReadTally()
    async with httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(serve)) as http:
        writer = await activate(scope, Connection(http, INSTALLATION_PREFIX + "c" * 64, tally), 0)

        async def poll():
            tally.new_poll()
            with pytest.raises(Pause):
                await tick(writer)
            return {(row["read"], row["pass"]): row for row in tally.rows()}

        first, second = await poll(), await poll()
        reply[0] = httpx.Response(429, json={})
        limited = await poll()
        reply[0] = httpx.Response(503, json={})
        failed = await poll()

    key = "supplier_capacity", "selection"
    assert {k: v["sent"] for k, v in first.items()} == {k: v["sent"] for k, v in second.items()}
    assert ("capabilities", "selection") in first and first["capabilities", "selection"]["sent"] == 1
    assert (limited[key]["sent"], limited[key]["throttled"], limited[key]["failed"]) == (1, 1, 0)
    assert (failed[key]["sent"], failed[key]["throttled"], failed[key]["failed"]) == (1, 0, 1)


async def test_read_report_names_reads_and_numbers_only(tmp_path, monkeypatch, capsys):
    """Secrets, server texts, the origin and task titles reach no printed line."""
    marks = {"detail": "MARK-server-detail", "host": "mark-origin.test", "title": "MARK-task-title"}
    printed, secrets_seen = [], set()
    names = _tally_names()
    for case in ("assigned", "held", "failed", "throttled"):
        scope, views, capacity_rows, dispatched, respond = held_workspace(2, eligible=case != "held")
        for task in views["/iterations/9/tasks"]:
            task["title"] = marks["title"]

        def serve(request, respond=respond, case=case):
            secrets_seen.add(request.headers["X-Agent-API-Key"])
            if case in ("failed", "throttled") and request.url.path == "/api/supplier-capacity":
                return httpx.Response(503 if case == "failed" else 429, json={"detail": marks["detail"]})
            return respond(request)

        with monkeypatch.context() as patch:
            code, output = await _hosted(tmp_path, patch, capsys, scope, serve, origin=f"https://{marks['host']}")
        assert code == (0 if case == "assigned" else 2), output
        printed.append(output)
        line = json.loads(output)
        assert line["reads"]
        for row in line["reads"]:
            assert set(row) == _TALLY_FIELDS
            assert row["read"] in names and row["pass"] in ("selection", "confirmation", "dispatch")
            assert all(type(row[field]) is int for field in _TALLY_FIELDS - {"read", "pass"})
        assert any(row["throttled" if case == "throttled" else "failed"] for row in line["reads"]) is (
            case in ("failed", "throttled"))
    assert len(secrets_seen) == 5
    assert all(value not in "".join(printed) for value in (*marks.values(), *secrets_seen))


async def test_single_run_ends_without_the_assignment_when_the_plan_moved(tmp_path, monkeypatch, capsys):
    scope, views, capacity_rows, dispatched, respond = held_workspace(1)
    seen = []

    def serve(request):
        path = request.url.path.removeprefix("/api")
        # The edit arrives after the eligible task's own read, so the selection still holds the earlier plan.
        if path == _TEAM_PATH and "/tasks/31" in seen:
            _revised_plan()(views, capacity_rows)
        seen.append(path)
        return respond(request)

    code, output = await _hosted(tmp_path, monkeypatch, capsys, scope, serve, report=False)
    assert (code, json.loads(output)["reason"]) == (2, "refresh_selection") and not dispatched


def test_route_without_a_name_is_reported_as_other():
    from app.cli.iteration_reads import ReadTally

    tally, route = ReadTally(), "/agent/marked-route/7?marked=value"
    with tally.request(route, None):
        pass
    tally.reused(route)
    row, = tally.rows()
    assert (row["read"], row["sent"], row["reused"]) == ("other", 1, 1)
    assert "marked" not in json.dumps(row)


async def test_line_without_the_flag_has_no_reads(tmp_path, monkeypatch, capsys):
    scope, views, capacity_rows, dispatched, respond = held_workspace(2)
    code, output = await _hosted(tmp_path, monkeypatch, capsys, scope, respond, report=False)
    files = sorted(path.name for path in tmp_path.rglob("*") if path.is_file())
    assert code == 0 and set(json.loads(output)) == {
        "action", "task", "version", "assignment", "actor", "purpose", "project", "iteration", "pm", "host",
        "generation", "at",
    }
    assert files == ["host.toml"]


def test_coordinate_accepts_the_report_flag():
    args = build_parser().parse_args(["coordinate", "--instance-profile", "p", "--expected-generation", "0"])
    assert args.report_reads is False
    args = build_parser().parse_args([
        "coordinate", "--instance-profile", "p", "--expected-generation", "0", "--report-reads"])
    assert args.report_reads is True
