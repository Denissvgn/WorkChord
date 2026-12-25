"""Manual work without an agent submission is reviewed criterion by criterion against its current brief."""

import json
from contextlib import asynccontextmanager
from types import SimpleNamespace

import httpx
import pytest
from sqlalchemy import select

from app.config import get_settings
from app.main import app
from app.models.agent import AgentActor, AgentModelCatalogEntry, AgentRun
from app.models.identity import ProjectMembership, WorkspaceMembership
from app.models.iteration import Iteration
from app.models.project import Project
from app.schemas.task_brief import BriefCriterion, TaskBrief
from app.services.identity_service import IdentityService
from app.services.task_brief_service import TaskBriefService
from tests.test_agent_team_setup_qualification import provision_ready_topology, routing_base
from tests.test_manual_provenance_record import FIRST, HEAD, PR_URL, mock_github, plain_commits, provenance_body
from tests.test_review_provenance_transports import databases, fence
from tests.test_team_pm_dispatch import db_session_factory  # noqa: F401
from tests.test_team_pm_recovery import recovery_api

VERDICT = "agent_submit_review_verdict", "/api/agent/me/reviews/verdict"
STALE = "verification_criterion_stale"


class ManualReview:
    """One task that a person, a worker, the PM and the assigned verifier act on through public commands."""

    def __init__(self, call, human, task_id, team, factory):
        self.call, self.human, self.task_id, self.factory = call, human, task_id, factory
        self.receipts = 0
        manifest = team.manifest
        roles = {"pm": manifest.controller, "worker": manifest.workers[0], "reviewer": manifest.verifiers[0]}
        self.actors = SimpleNamespace(**{role: team.actors[row.actor_key] for role, row in roles.items()})
        self.keys = SimpleNamespace(**{role: team.sink.keys[row.actor_key] for role, row in roles.items()})
        self.model, self.review_model = (f"runtime-{roles[role].default_model_binding_key}" for role in ("worker", "reviewer"))

    def receipt(self, name):
        self.receipts += 1
        return f"{name}-{self.receipts}"

    async def read(self, suffix=""):
        response = await self.human.get(f"/api/tasks/{self.task_id}{suffix}")
        assert response.status_code == 200, response.text
        return response.json()

    async def person(self, path, body, *, method="POST"):
        version = (await self.read())["version"]
        response = await self.human.request(method, f"/api/tasks/{self.task_id}/{path}",
                                            json={"expected_version": version, **body})
        assert response.status_code == 200, response.text

    async def command(self, action):
        await self.person("commands", {"action": action, "reason": "A person does this work"})

    async def record_evidence(self, *artifacts):
        criteria = (await self.read())["brief"]["acceptance_criteria"]
        await self.person("progress", {"artifacts": artifacts, "criteria": [
            {"criterion_id": item["id"], "criterion_revision": item["revision"], "state": "completed",
             "evidence": "Checked by hand"} for item in criteria]})

    async def finish(self, *artifacts, status_route=False):
        """A person records the evidence and moves active work to Implemented."""
        await self.record_evidence(*artifacts)
        if status_route:
            await self.person("status", {"status": "resolved"}, method="PUT")
        else:
            await self.command("resolve_manual")

    async def change_brief(self, text):
        brief = (await self.read())["brief"]
        brief["acceptance_criteria"][0]["text"] = text
        await self.person("brief", {"brief": brief}, method="PUT")

    async def agent_begins(self):
        await self.call("agent_create_assignment", "/api/agent/assignments", self.keys.pm, payload={
            "task_id": self.task_id, "actor_id": self.actors.worker.id,
            "expected_task_version": (await self.read())["version"],
            "reviewer_profile_id": self.actors.reviewer.profile_id}, receipt=self.receipt("dispatch"))
        queue = await self.call("agent_get_my_work", "/api/agent/me/work", self.keys.worker)
        return await self.call("agent_begin_my_work", "/api/agent/me/work/begin", self.keys.worker, payload={
            "assignment_id": queue["next"]["assignment"]["id"], "queue_revision": queue["queue_revision"],
            "model": self.model}, receipt=self.receipt("begin"))

    async def agent_submits(self):
        begun = await self.agent_begins()
        return await self.call("agent_submit_my_work", "/api/agent/me/work/submit", self.keys.worker, payload={
            **fence(begun), "summary": "Configured by the agent", "evidence": {"checks": "complete"},
            "criterion_progress": [
                {"criterion_id": item["id"], "criterion_revision": item["revision"], "state": "completed",
                 "evidence": "Checked by the agent"} for item in begun["task"]["brief"]["acceptance_criteria"]],
        }, receipt=self.receipt("submit"))

    async def withdraw(self, assignment, actor):
        async with self.factory() as stored:
            queue_revision = (await stored.get(AgentActor, actor.id)).queue_revision
        await self.call("agent_update_assignment", f"/api/agent/assignments/{assignment['id']}", self.keys.pm,
                        assignment_id=assignment["id"], method="PATCH", receipt=self.receipt("withdraw"),
                        payload={"state": "cancelled", "reason": "This work takes another path",
                                 "expected_queue_revision": queue_revision})

    async def request_review(self):
        return await self.call("agent_create_assignment", "/api/agent/assignments", self.keys.pm, payload={
            "task_id": self.task_id, "actor_id": self.actors.reviewer.id, "purpose": "verification",
            "expected_task_version": (await self.read())["version"],
            "reviewer_profile_id": self.actors.reviewer.profile_id}, receipt=self.receipt("request-review"))

    async def read_review(self):
        """The verdict body a reviewer builds from its own review queue, with one finding per criterion."""
        [item] = (await self.call("agent_get_my_reviews", "/api/agent/me/reviews", self.keys.reviewer))["items"]
        return {"assignment_id": item["assignment"]["id"], "expected_task_version": item["task"]["version"],
                "reason": "Inspected every criterion", "evidence": {"criteria": [
                    {"id": criterion["id"], "revision": criterion["revision"], "result": "checked", "note": "Inspected"}
                    for criterion in item["task"]["brief"]["acceptance_criteria"]]}}

    async def verdict(self, body, verdict, *, error=None):
        return await self.call(*VERDICT, self.keys.reviewer, payload={**body, "verdict": verdict},
                               receipt=self.receipt(verdict), error=error)

    async def verdict_events(self):
        timeline = await self.read("/timeline")
        return [item["payload"] for item in timeline["items"] if item["title"] == "agent.verification_verdict"]


@asynccontextmanager
async def manual_review(transport, db, factory, task_factory, team_member_factory, monkeypatch, *, strict=False):
    monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "off")
    get_settings.cache_clear()
    team = await provision_ready_topology(db)
    base = await routing_base(db, topology=team, actor_key=team.manifest.workers[0].actor_key, task_factory=task_factory,
                              team_member_factory=team_member_factory, title="Configure the service by hand")
    project = Project(name="Manual delivery", require_different_review_publisher=strict)
    db.add(project)
    for row, publisher in ((team.manifest.controller, "planning-maker"), (team.manifest.workers[0], "execution-maker"),
                           (team.manifest.verifiers[0], "review-maker")):
        model = await db.scalar(select(AgentModelCatalogEntry).where(AgentModelCatalogEntry.key == row.default_model_binding_key))
        model.publisher_key = publisher
    await db.flush()
    base.task.project_id = (await db.get(Iteration, base.task.iteration_id)).project_id = project.id
    base.task.effort_hours = 8
    briefs = TaskBriefService(db)
    brief = TaskBrief(goal="Configure the service", scope="One service", verification="Inspect it", acceptance_criteria=[
        BriefCriterion(id="behavior", text="The service answers"), BriefCriterion(id="format", text="The settings are documented")])
    await briefs.apply_brief(base.task, brief, enforce=False)
    brief.acceptance_criteria[0].text = "The service answers within a second"
    await briefs.apply_brief(base.task, brief, enforce=False)
    await db.commit()
    async with recovery_api(transport, factory, monkeypatch) as call, httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001") as human:
        yield ManualReview(call, human, base.task.id, team, factory)


BRIEF_CRITERIA = {"behavior": 2, "format": 1}


def revisions(body):
    return {item["id"]: item["revision"] for item in body["evidence"]["criteria"]}


def with_findings(body, *findings):
    return {**body, "evidence": {"criteria": list(findings)}}


def assert_manual_record(event, body, verdict, *, brief_revision):
    """The stored verdict names the brief and its findings, and no delivery that never existed."""
    assert (event["verdict"], event["evidence"], event["brief_revision"]) == (verdict, body["evidence"], brief_revision)
    assert event["reviewed_task_version"] == body["expected_task_version"]
    assert event["reviewed_submission"] is None and event["reviewed_candidate_digest"] is None
    assert event["review_selection"] is None and event["rework_actor_id"] is None and event["rework_assignment_id"] is None
    assert not {"run_id", "commit_url", "commit_sha", "pr_url", "merge_approval_id"} & set(event)


@databases
@pytest.mark.parametrize("transport", ["rest", "mcp"])
@pytest.mark.parametrize("verdict", ["pass", "reject"])
@pytest.mark.usefixtures("deployed_agent_skill_release")
async def test_manual_work_takes_one_finding_per_current_criterion(
        db_session, db_session_factory, task_factory, team_member_factory, monkeypatch, transport, verdict):  # noqa: F811
    async with manual_review(transport, db_session, db_session_factory, task_factory, team_member_factory,
                             monkeypatch) as work:
        await work.command("start_manual")
        await work.finish()
        await work.request_review()
        body = await work.read_review()
        assert revisions(body) == BRIEF_CRITERIA
        behavior, documented = body["evidence"]["criteria"]
        for refused in (
            with_findings(body, {**behavior, "revision": 1}, documented),
            with_findings(body, {**behavior, "revision": 3}, documented),
            with_findings(body, behavior, {**documented, "id": "unknown"}),
            with_findings(body, {"id": "behavior", "result": "checked"}),
            {**body, "evidence": {"criterion_id": "behavior", "criterion_revision": 1}},
        ):
            await work.verdict(refused, verdict, error=STALE)
        assert (await work.read())["status"] == "resolved"
        assert await work.verdict_events() == [] and await work.read("/reviews") == []
        assert await work.read_review() == body

        answer = await work.verdict(body, verdict)
        assert answer["review_assignment"]["state"] == "fulfilled" and answer["rework_assignment"] is None
        [event], [record] = await work.verdict_events(), await work.read("/reviews")
        task = await work.read()
        assert_manual_record(event, body, verdict, brief_revision=task["brief_revision"])
        assert record["verdict"] == ("accept" if verdict == "pass" else "reject")
        assert (record["brief_revision"], json.loads(record["evidence"])) == (task["brief_revision"], body["evidence"])
        assert (await work.read("/reviews/current"))["review"] == record
        if verdict == "pass":
            assert task["status"] == "closed" and answer.get("rework_handoff") is None
            assert task["delivery_evidence"]["submission"] is None
            assert task["delivery_evidence"]["review"]["state"] == "accepted"
        else:
            handoff = answer["rework_handoff"]
            assert task["status"] == "active" and handoff["worker_actor_id"] is None
            assert (handoff["state"], handoff["owner_role"], handoff["owner_actor_id"], handoff["reason_codes"]) == (
                "held", "pm", work.actors.pm.id, ["rework_submission_owner_unavailable"])
            [waiting] = (await work.call("agent_list_recovery_tasks", "/api/agent/recovery", work.keys.pm))["items"]
            assert waiting["task"]["id"] == work.task_id and waiting["rework_handoff"] == handoff
        for key in (work.keys.worker, work.keys.reviewer):
            assert (await work.call("agent_get_my_work", "/api/agent/me/work", key))["state"] == "no_work"
        async with db_session_factory() as stored:
            assert not await stored.scalar(select(AgentRun.id).where(AgentRun.task_id == work.task_id))


@databases
@pytest.mark.parametrize("verdict", ["pass", "reject"])
@pytest.mark.usefixtures("deployed_agent_skill_release")
async def test_manual_findings_follow_the_same_evidence_rules_as_submitted_work(
        db_session, db_session_factory, task_factory, team_member_factory, monkeypatch, verdict):  # noqa: F811
    """A verdict may leave a criterion without a finding, or carry no structured finding at all."""
    async with manual_review("rest", db_session, db_session_factory, task_factory, team_member_factory,
                             monkeypatch) as work:
        await work.command("start_manual")
        await work.finish()
        await work.request_review()
        body = await work.read_review()
        body = with_findings(body, body["evidence"]["criteria"][1]) if verdict == "pass" else {
            **body, "evidence": {"inspection": "The service does not answer"}}
        await work.verdict(body, verdict)
        [event] = await work.verdict_events()
        assert_manual_record(event, body, verdict, brief_revision=(await work.read())["brief_revision"])


@databases
@pytest.mark.parametrize("transport", ["rest", "mcp"])
@pytest.mark.parametrize("verdict", ["pass", "reject"])
@pytest.mark.parametrize("executor", ["person", "agent"])
@pytest.mark.usefixtures("deployed_agent_skill_release")
async def test_a_brief_that_changed_after_the_review_was_read(
        db_session, db_session_factory, task_factory, team_member_factory, monkeypatch, transport, verdict,  # noqa: F811
        executor):
    async with manual_review(transport, db_session, db_session_factory, task_factory, team_member_factory,
                             monkeypatch) as work:
        if executor == "person":
            await work.command("start_manual")
            await work.finish()
        else:
            await work.agent_submits()
        assignment = await work.request_review()
        outdated = await work.read_review()
        await work.change_brief("The service answers within half a second")
        await work.record_evidence()
        # The old assignment no longer matches the task, whatever its findings name.
        await work.verdict(outdated, verdict, error="stale")
        await work.withdraw(assignment, work.actors.reviewer)
        await work.request_review()
        reread = await work.read_review()
        assert revisions(outdated) == BRIEF_CRITERIA and revisions(reread) == {**BRIEF_CRITERIA, "behavior": 3}
        await work.verdict({**reread, "evidence": outdated["evidence"]}, verdict, error=STALE)
        assert await work.verdict_events() == []
        if executor == "person":
            # Following the refusal's advice, reading the review again, gives the findings it accepts.
            await work.verdict(await work.read_review(), verdict)
            [event] = await work.verdict_events()
            assert_manual_record(event, reread, verdict, brief_revision=(await work.read())["brief_revision"])


async def agent_stopped(work):
    """An agent began the task and stopped without a submission."""
    begun = await work.agent_begins()
    await work.call("agent_fail_my_work", "/api/agent/me/work/fail", work.keys.worker, payload={
        **fence(begun), "status": "failed", "summary": "Stopped", "error": "The service is not reachable",
        "evidence": {"attempt": "interrupted"}}, receipt=work.receipt("fail"))


async def agent_rejected(work):
    """An agent's submission was rejected and the PM took the rework back for a person."""
    await work.agent_submits()
    await work.request_review()
    answer = await work.verdict(await work.read_review(), "reject")
    await work.withdraw(answer["rework_assignment"], work.actors.worker)


async def agent_accepted_and_reopened(work):
    """An agent's submission was accepted, and a person reopened the task to continue it."""
    await work.agent_submits()
    await work.request_review()
    await work.verdict(await work.read_review(), "pass")
    await work.command("reopen")


async def person_rejected(work):
    """A person's work was rejected once."""
    await work.command("start_manual")
    await work.finish()
    await work.request_review()
    await work.verdict(await work.read_review(), "reject")


@databases
@pytest.mark.parametrize("verdict", ["pass", "reject"])
@pytest.mark.parametrize("history", [agent_stopped, agent_rejected, agent_accepted_and_reopened, person_rejected])
@pytest.mark.usefixtures("deployed_agent_skill_release")
async def test_work_a_person_finished_after_an_earlier_attempt_uses_the_current_brief(
        db_session, db_session_factory, task_factory, team_member_factory, monkeypatch, verdict, history):  # noqa: F811
    async with manual_review("rest", db_session, db_session_factory, task_factory, team_member_factory,
                             monkeypatch) as work:
        await history(work)
        earlier = await work.verdict_events()
        assert (await work.read())["status"] == "active"
        await work.change_brief("The service answers within half a second")
        await work.finish(status_route=(await work.read())["execution_mode"] != "manual")
        await work.request_review()
        body = await work.read_review()
        behavior, documented = body["evidence"]["criteria"]
        assert revisions(body) == {**BRIEF_CRITERIA, "behavior": 3}
        # The earlier attempt was made for revision 2; it is not the work under review.
        await work.verdict(with_findings(body, {**behavior, "revision": 2}, documented), verdict, error=STALE)
        answer = await work.verdict(body, verdict)
        assert answer["task"]["status"] == ("closed" if verdict == "pass" else "active")
        events = await work.verdict_events()
        [event] = [item for item in events if item["assignment_id"] == body["assignment_id"]]
        assert_manual_record(event, body, verdict, brief_revision=(await work.read())["brief_revision"])
        # The earlier verdicts keep what they recorded.
        assert [item for item in events if item != event] == earlier
        if verdict == "pass":
            assert (await work.read())["delivery_evidence"]["submission"] is None
        else:
            handoff = answer["rework_handoff"]
            assert handoff["worker_actor_id"] is None and "rework_submission_owner_unavailable" in handoff["reason_codes"]
            assert handoff["rejected_candidates"] == 1 + sum(item["verdict"] == "reject" for item in earlier)


@databases
@pytest.mark.parametrize("verdict", ["pass", "reject"])
@pytest.mark.parametrize("strict", [False, True], ids=["compatible", "different-publisher"])
@pytest.mark.usefixtures("deployed_agent_skill_release")
async def test_recorded_manual_provenance_names_only_the_candidate_it_recorded(
        db_session, db_session_factory, task_factory, team_member_factory, monkeypatch, verdict, strict):  # noqa: F811
    """Only a project that requires another publisher binds the record as a candidate; findings use the brief in both."""
    async with manual_review("rest", db_session, db_session_factory, task_factory, team_member_factory,
                             monkeypatch, strict=strict) as work:
        worker = await IdentityService(db_session).actor_context(work.actors.worker)
        db_session.add_all([WorkspaceMembership(principal_id=worker.principal_id, role="member"), ProjectMembership(
            principal_id=worker.principal_id, project_id=(await work.read())["project_id"], role="executor")])
        await db_session.commit()
        await work.person("status", {"status": "active"}, method="PUT")
        await work.finish(PR_URL, status_route=True)
        task = await work.read()
        body = provenance_body(task, {"kind": "agent", "actor_id": work.actors.worker.id})
        mock_github(monkeypatch, plain_commits(FIRST, HEAD))
        recorded = await work.human.post(f"/api/agent/planning/tasks/{work.task_id}/manual-provenance", json=body, headers={
            "X-Agent-API-Key": work.keys.pm, "Idempotency-Key": "record", "X-Correlation-ID": "record",
            "X-Agent-Rationale": "Record who delivered this work"})
        assert recorded.status_code == 201, recorded.text
        assignment = await work.request_review()
        review = await work.read_review()
        assert revisions(review) == BRIEF_CRITERIA
        if strict:
            candidate = assignment["review_selection"]["candidate"]
            review.update(observed_model=work.review_model, reviewed_candidate_digest=candidate["digest"])
        behavior, documented = review["evidence"]["criteria"]
        await work.verdict(with_findings(review, {**behavior, "revision": 1}, documented), verdict, error=STALE)
        await work.verdict(review, verdict)
        [event] = await work.verdict_events()
        if not strict:
            assert_manual_record(event, review, verdict, brief_revision=task["brief_revision"])
            return
        reviewed = event["reviewed_submission"]
        assert (reviewed["run_id"], reviewed["actor_id"], reviewed["submitted_task_version"]) == (None, None, None)
        assert (reviewed["commit_url"], reviewed["pr_url"]) == (body["head_commit_url"], body["pr_url"])
        assert reviewed["candidate_digest"] == candidate["digest"] and reviewed["brief_revision"] == task["brief_revision"]
        assert {item["id"]: item["revision"] for item in reviewed["criteria"]} == BRIEF_CRITERIA
