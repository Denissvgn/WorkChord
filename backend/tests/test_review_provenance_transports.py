"""Exercise strict review, interruption and return through the registered worker and PM protocols."""

from datetime import timedelta
import hashlib
import json

import httpx
import pytest
from sqlalchemy import func, select

from app.config import get_settings
from app.models.agent import AgentActor, AgentIdempotencyRecord, AgentModelCatalogEntry, AgentRun, AgentTaskAssignment, TaskEvent
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.task import Task
from app.models.task_brief import TaskProgressRecord, TaskReviewRecord
from app.models.task_merge_approval import TaskMergeApproval
from app.schemas.task_brief import BriefCriterion, TaskBrief
from app.schemas.task_routing import RoutingRung, TaskRouting
from app.services.github_status_service import GitHubStatusService
from app.services.review_provenance import recover_terminal_observation
from app.services.task_brief_service import TaskBriefService
from app.utils.time import utc_now
from tests.test_agent_team_setup_qualification import provision_ready_topology, routing_base
from tests.test_team_pm_dispatch import db_session_factory
from tests.test_team_pm_recovery import recovery_api
from tests.support.merge import record_verified_merge


databases = pytest.mark.parametrize("db_session_factory", [
    pytest.param("sqlite", marks=pytest.mark.sqlite),
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.allow_network]),
], indirect=True)


def fence(receipt):
    return {"assignment_id": receipt["assignment"]["id"], "run_id": receipt["run"]["id"],
            "claim_id": receipt["claim_id"], "claim_generation": receipt["claim_generation"],
            "expected_task_version": receipt["task"]["version"]}


@databases
@pytest.mark.parametrize("transport", ["rest", "mcp"])
@pytest.mark.parametrize("outcome", ["sealed_pass", "sealed_rework", "unknown"])
@pytest.mark.usefixtures("deployed_agent_skill_release")
async def test_strict_recovery_and_provider_review(db_session, db_session_factory, task_factory,
                                                   team_member_factory, monkeypatch, transport, outcome):
    sealed = outcome != "unknown"
    monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "shadow")
    get_settings.cache_clear()
    db = db_session
    team = await provision_ready_topology(db)
    member, verifier = team.manifest.workers[0], team.manifest.verifiers[0]
    worker, reviewer = team.actors[member.actor_key], team.actors[verifier.actor_key]
    worker_profile_id = worker.profile_id
    pm_key = team.sink.keys[team.manifest.controller.actor_key]
    worker_key, reviewer_key = team.sink.keys[member.actor_key], team.sink.keys[verifier.actor_key]
    base = await routing_base(db, topology=team, actor_key=member.actor_key, team_member_factory=team_member_factory,
                              task_factory=task_factory, title="Review the delivered change")
    task = base.task
    project = Project(name="Release tools", require_different_review_publisher=True)
    db.add(project)
    await db.flush()
    iteration = await db.get(Iteration, task.iteration_id)
    task.project_id = iteration.project_id = project.id
    task.effort_hours = 8
    for key, publisher in ((member.default_model_binding_key, "first-publisher"), (verifier.default_model_binding_key, "second-publisher")):
        model = await db.scalar(select(AgentModelCatalogEntry).where(AgentModelCatalogEntry.key == key))
        model.publisher_key = publisher
    await db.commit()
    first_sha, head_sha = "a" * 40, "b" * 40
    url = "https://github.com/example/project/"
    pulls = {"head": {"sha": head_sha}, "commits": 2}
    commits = [{"sha": sha, "commit": {"author": {"email": "bot@example.test"}, "message": "Update"}}
               for sha in (first_sha, head_sha)]
    reads = []

    def response(request):
        reads.append(request.url.path)
        return httpx.Response(200, json=commits if request.url.path.endswith("/commits") else pulls)
    async def github(cls, session):
        return GitHubStatusService(session, transport=httpx.MockTransport(response))
    monkeypatch.setattr(GitHubStatusService, "from_runtime", classmethod(github))
    async with recovery_api(transport, db_session_factory, monkeypatch) as call:
        assign = "agent_create_assignment", "/api/agent/assignments"
        begin = "agent_begin_my_work", "/api/agent/me/work/begin"
        requeue = "agent_requeue_recovery", f"/api/agent/recovery/{task.id}/requeue"
        work = "agent_get_my_work", "/api/agent/me/work"
        original = await call(*assign, pm_key, payload={"task_id": task.id, "actor_id": worker.id,
            "expected_task_version": task.version}, receipt="first-assignment")
        decision = await call(*work, worker_key)
        await call(*begin, worker_key, payload={"assignment_id": original["id"], "queue_revision": decision["queue_revision"],
            "model": "unbound-model"}, receipt="decline-unbound-model", error="execution_publisher_unverifiable")
        async with db_session_factory() as audit:
            unclaimed = await audit.get(Task, task.id)
            assert unclaimed.claimed_by is None and unclaimed.claim_id is None
            assert (await audit.get(AgentTaskAssignment, original["id"])).state == "queued"
            assert not await audit.scalar(select(AgentRun.id).where(AgentRun.task_id == task.id))
        claim = await call(*begin, worker_key, payload={"assignment_id": original["id"], "queue_revision": decision["queue_revision"],
            "model": f"runtime-{member.default_model_binding_key}"}, receipt="first-begin")
        if sealed:
            claim = await call("agent_renew_my_work", "/api/agent/me/work/renew", worker_key,
                payload={**fence(claim), "interruption_checkpoint": {"output_state": "no_output", "observed_model": f"runtime-{member.default_model_binding_key}"}},
                receipt="sealed-renew")
            decision = await call(*work, worker_key)
            assert decision["state"] == "attention_required"
            assert "execution_interrupted" in decision["recovery_codes"]
            pending, = (await call("agent_list_recovery_tasks", "/api/agent/recovery", pm_key))["items"]
            assert pending["running_run_ids"] == [claim["run"]["id"]]
            assert "execution_interrupted" in pending["recovery_codes"]
        else:
            async with db_session_factory() as clock:
                interrupted = await clock.get(Task, task.id)
                interrupted.claim_expires_at = utc_now() - timedelta(minutes=1)
                await clock.commit()
        recovery = await call(*requeue, pm_key, task_id=task.id, payload={"actor_id": worker.id,
            "expected_task_version": claim["task"]["version"], "expected_claim_generation": claim["claim_generation"],
            "expected_live_assignment_ids": [original["id"]], "expected_running_run_ids": [claim["run"]["id"]],
            "reason": "Resume the interrupted scope"}, receipt="recover-interruption")
        async with db_session_factory() as audit:
            interrupted_run = await audit.get(AgentRun, claim["run"]["id"])
            terminal, sources = await recover_terminal_observation(audit, interrupted_run)
            assert (terminal is not None and bool(sources)) == sealed
            assert interrupted_run.execution_provenance["terminal_model"]["output_state"] == ("no_output" if sealed else "unknown")
            # PM recovery ended the run, so it records the actor's profile as the terminal command would.
            assert interrupted_run.execution_provenance["terminal_profile_id"] == worker_profile_id
            if sealed:
                interrupted_run.execution_provenance = {key: value for key, value in interrupted_run.execution_provenance.items()
                                                        if key != "interruption_checkpoint"}
                reconstructed, source_ids = await recover_terminal_observation(audit, interrupted_run)
                assert reconstructed == terminal and source_ids == sources
        decision = await call(*work, worker_key)
        next_run = await call(*begin, worker_key, payload={"assignment_id": recovery["assignment"]["id"],
            "queue_revision": decision["queue_revision"], "model": f"runtime-{member.default_model_binding_key}"}, receipt="next-begin")
        submitted = await call("agent_submit_my_work", "/api/agent/me/work/submit", worker_key, payload={
            **fence(next_run), "observed_model": f"runtime-{member.default_model_binding_key}", "summary": "Ready for review",
            "evidence": {"tests": "passed"}, "commit_url": url+"commit/"+head_sha, "pr_url": url+"pull/1",
            "commit_urls": [url+"commit/"+first_sha, url+"commit/"+head_sha]}, receipt="submit-candidate")
        request = {"task_id": task.id, "actor_id": reviewer.id, "expected_task_version": submitted["task"]["version"], "purpose": "verification"}
        if not sealed:
            await call(*assign, pm_key, payload=request, receipt="unresolved-review", error="terminal_model")
            returned = await call(*requeue, pm_key, task_id=task.id, payload={"actor_id": worker.id,
                "return_for_evidence": True, "expected_task_version": submitted["task"]["version"],
                "expected_claim_generation": next_run["claim_generation"], "expected_live_assignment_ids": [],
                "expected_running_run_ids": [], "reason": "Collect missing runtime evidence"}, receipt="return-for-evidence")
            assert returned["task"]["status"] == "active"
            async with db_session_factory() as audit:
                assert not await audit.scalar(select(TaskEvent.id).where(TaskEvent.task_id==task.id, TaskEvent.event_type=="agent.verification_verdict"))
            return
        assignment = await call(*assign, pm_key, payload=request, receipt="assign-review")
        candidate = assignment["review_selection"]["candidate"]
        verdict = {"assignment_id": assignment["id"], "expected_task_version": submitted["task"]["version"],
                   "observed_model": f"runtime-{verifier.default_model_binding_key}", "reviewed_candidate_digest": candidate["digest"],
                   "evidence": {"tests": "passed", "criteria": "The original prose review remains valid"}, "verdict": "pass"}
        pulls["head"]["sha"] = first_sha
        await call("agent_submit_review_verdict", "/api/agent/me/reviews/verdict", reviewer_key,
                   payload=verdict, receipt="stale-head", error="verification_candidate_stale")
        if outcome == "sealed_rework":
            reject = {"assignment_id": assignment["id"], "expected_task_version": submitted["task"]["version"],
                      "observed_model": f"runtime-{verifier.default_model_binding_key}", "evidence": {"defect": "changed PR head"},
                      "verdict": "reject", "reason": "Rebuild the changed candidate", "rework_actor_id": worker.id}
            await call("agent_submit_review_verdict", "/api/agent/me/reviews/verdict", reviewer_key,
                payload={**reject, "reviewed_candidate_digest": "0" * 64}, receipt="wrong-review-candidate",
                error="verification_candidate_stale")
            await call("agent_submit_review_verdict", "/api/agent/me/reviews/verdict", reviewer_key,
                payload={**reject, "observed_model": f"runtime-{member.default_model_binding_key}"}, receipt="wrong-reviewer-model",
                error="verification_publisher_unverifiable")
            result = await call("agent_submit_review_verdict", "/api/agent/me/reviews/verdict", reviewer_key,
                payload=reject, receipt="return-changed-head")
            assert result["task"]["status"] == "active" and result["rework_assignment"]["actor_id"] == worker.id
            return
        pulls["head"]["sha"] = head_sha
        async with db_session_factory() as session:
            await record_verified_merge(session, task.id)
            await session.commit()
        submit_verdict = "agent_submit_review_verdict", "/api/agent/me/reviews/verdict", reviewer_key

        async def recorded():
            async with db_session_factory() as audit:
                current = await audit.get(Task, task.id)
                return (current.status, current.version, (await audit.get(AgentTaskAssignment, assignment["id"])).state,
                        *[await audit.scalar(select(func.count()).select_from(model))
                          for model in (TaskEvent, TaskReviewRecord, TaskMergeApproval, AgentIdempotencyRecord)])

        # Where GitHub is not read, the pass is refused with that cause and leaves nothing behind.
        before = await recorded()
        reads.clear()
        monkeypatch.setenv("GITHUB_ANONYMOUS_READS", "false")
        get_settings.cache_clear()
        await call(*submit_verdict, payload=verdict, receipt="accepted-current", error="github_reads_not_configured")
        assert reads == [] and await recorded() == before
        monkeypatch.setenv("GITHUB_ANONYMOUS_READS", "true")
        get_settings.cache_clear()
        accepted = await call(*submit_verdict, payload=verdict, receipt="accepted-current")
        assert accepted["task"]["status"] == "closed" and reads
        # The same command sent again gets its recorded answer, even after reads were turned off.
        monkeypatch.setenv("GITHUB_ANONYMOUS_READS", "false")
        get_settings.cache_clear()
        assert await call(*submit_verdict, payload=verdict, receipt="accepted-current") == accepted


@databases
@pytest.mark.parametrize("transport", ["rest", "mcp"])
@pytest.mark.parametrize("mode", ["off", "shadow", "degraded_shadow", "enforced"])
@pytest.mark.usefixtures("deployed_agent_skill_release")
async def test_open_pr_rework_follows_effective_policy(db_session, db_session_factory, task_factory,
                                                       team_member_factory, monkeypatch, transport, mode):
    configured = "shadow" if mode == "degraded_shadow" else mode
    monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "off" if mode == "enforced" else configured)
    get_settings.cache_clear()
    team = await provision_ready_topology(db_session)
    member, spare = team.manifest.workers[:2]
    verifier = team.manifest.verifiers[0]
    worker, reviewer, pm = (team.actors[entry.actor_key] for entry in (member, verifier, team.manifest.controller))
    worker_key, reviewer_key, pm_key = (team.sink.keys[entry.actor_key] for entry in (member, verifier, team.manifest.controller))
    worker_model, reviewer_model = member.default_model_binding_key, verifier.default_model_binding_key
    base = await routing_base(db_session, topology=team, actor_key=member.actor_key, team_member_factory=team_member_factory,
                              task_factory=task_factory, title="Review a candidate with criterion evidence")
    task = base.task
    project = Project(name="Delivery fixtures", require_different_review_publisher=True)
    db_session.add(project)
    await db_session.flush()
    task.project_id = (await db_session.get(Iteration, task.iteration_id)).project_id = project.id
    task.effort_hours = 8
    for key, publisher in ((worker_model, "execution-publisher"), (reviewer_model, "review-publisher")):
        catalog = await db_session.scalar(select(AgentModelCatalogEntry).where(AgentModelCatalogEntry.key == key))
        catalog.publisher_key = publisher
    await TaskBriefService(db_session).apply_brief(task, TaskBrief(
        goal="Deliver inspectable behavior", scope="One change", verification="Inspect the candidate",
        acceptance_criteria=[BriefCriterion(id="behavior", text="Behavior matches the contract")],
        routing=TaskRouting(first_rung=RoutingRung(catalog_key=worker_model), escalate_after_failed_runs=3),
    ), enforce=False)
    await db_session.commit()
    task_id = task.id

    repository = "https://github.com/example/delivery-fixture"
    pr_url = f"{repository}/pull/1"
    provider_head = None
    provider_reads = []

    def provider(request):
        assert request.method == "GET" and request.url.host == "api.github.com"
        provider_reads.append(request.url.path)
        return httpx.Response(200, json={"head": {"sha": provider_head}, "state": "open", "commits": 1})

    async def github(cls, session):
        return GitHubStatusService(session, transport=httpx.MockTransport(provider))

    monkeypatch.setattr(GitHubStatusService, "from_runtime", classmethod(github))
    async with recovery_api(transport, db_session_factory, monkeypatch) as call:
        dispatch = "agent_create_assignment", "/api/agent/assignments"
        work = "agent_get_my_work", "/api/agent/me/work"
        begin = "agent_begin_my_work", "/api/agent/me/work/begin"
        submit = "agent_submit_my_work", "/api/agent/me/work/submit"
        verdict = "agent_submit_review_verdict", "/api/agent/me/reviews/verdict"
        recover = "agent_list_recovery_tasks", "/api/agent/recovery"
        context = "agent_get_complete_task_context", f"/api/agent/tasks/{task_id}/context"
        await call(*dispatch, pm_key, payload={"task_id": task_id, "actor_id": worker.id,
                   "expected_task_version": task.version, "reviewer_profile_id": reviewer.profile_id}, receipt="dispatch-candidate")
        if mode == "degraded_shadow":
            async with db_session_factory() as state:
                (await state.get(AgentActor, team.actors[spare.actor_key].id)).last_seen_at = utc_now() - timedelta(days=2)
                await state.commit()
        expected_mode = "off" if mode == "degraded_shadow" else mode
        run_ids, artifact_revisions = [], []
        previous_digest, previous_fence = None, None
        for attempt in range(1, 2 if mode == "enforced" else 4):
            queue = await call(*work, worker_key)
            assert queue["state"] == "start_assigned"
            next_id = queue["next"]["assignment"]["id"]
            start = {"assignment_id": next_id, "queue_revision": queue["queue_revision"], "model": f"runtime-{worker_model}"}
            if attempt > 1:
                await call(*begin, worker_key, payload={**start, "queue_revision": queue["queue_revision"] - 1},
                           receipt=f"stale-queue-{attempt}", error="Queue revision conflict")
            begun = await call(*begin, worker_key, payload=start, receipt=f"begin-candidate-{attempt}")
            assert begun["assignment"]["actor_id"] == worker.id
            assert begun["assignment"]["team_member_id"] == base.member.id
            run_ids.append(begun["run"]["id"])
            provider_head = format(attempt, "x") * 40
            commit_url = f"{repository}/commit/{provider_head}"
            submission = {"observed_model": f"runtime-{worker_model}", "summary": f"Candidate {attempt}", "evidence": {"check": attempt},
                          "commit_url": commit_url, "pr_url": pr_url, "commit_urls": [commit_url], "artifact_links": [pr_url],
                          "criterion_progress": [{"criterion_id": "behavior", "criterion_revision": 1,
                                                  "state": "completed", "evidence": f"Candidate evidence {attempt}"}]}
            if previous_fence is not None:
                assert begun["claim_generation"] > previous_fence["claim_generation"]
                await call(*submit, worker_key, payload={**previous_fence, **submission},
                           receipt=f"stale-fence-{attempt}", error="Work is not active")
            previous_fence = fence(begun)
            submitted = await call(*submit, worker_key, payload={**previous_fence, **submission}, receipt=f"submit-candidate-{attempt}")
            assert await call(*submit, worker_key, payload={**previous_fence, **submission}, receipt=f"submit-candidate-{attempt}") == submitted
            artifact_revisions.append(submitted["task"]["artifact_revision"])
            review = await call(*dispatch, pm_key, payload={"task_id": task_id, "actor_id": reviewer.id, "purpose": "verification",
                                "reviewer_profile_id": reviewer.profile_id, "expected_task_version": submitted["task"]["version"]},
                                receipt=f"review-candidate-{attempt}")
            selection = review["review_selection"]
            candidate = selection["candidate"]
            assert candidate["commit_url"] == commit_url and candidate["pr_url"] == pr_url
            assert candidate["run_id"] == run_ids[-1] and candidate["artifact_revision"] == artifact_revisions[-1]
            assert candidate["digest"] != previous_digest and selection["reviewer"]["actor_id"] == reviewer.id
            assert {row["run_id"] for row in selection["contributors"]} == set(run_ids)
            if mode == "enforced":
                monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "enforced")
                get_settings.cache_clear()
            capabilities = await call("agent_get_capabilities", "/api/agent/capabilities", worker_key)
            assert "typed-rework-recovery" in capabilities["features"]
            assert capabilities["model_aware_routing"]["effective_mode"] == expected_mode
            request = {"assignment_id": review["id"], "verdict": "reject", "reason": "Clarify the behavior",
                       "expected_task_version": submitted["task"]["version"], "observed_model": f"runtime-{reviewer_model}",
                       "reviewed_candidate_digest": candidate["digest"], "rework_actor_id": worker.id,
                       "evidence": {"criterion_id": "behavior", "criterion_revision": 1, "finding": f"Defect {attempt}"}}
            if mode == "off" and attempt == 1:
                await call(*verdict, reviewer_key, payload={**request, "evidence": {**request["evidence"], "criterion_id": "unknown"}},
                           receipt="unknown-strict-criterion", error="verification_criterion_stale")
            await call(*verdict, reviewer_key, payload={**request, "expected_task_version": request["expected_task_version"] - 1},
                       receipt=f"stale-task-{attempt}", error="version")
            if previous_digest is not None:
                await call(*verdict, reviewer_key, payload={**request, "reviewed_candidate_digest": previous_digest},
                           receipt=f"stale-candidate-{attempt}", error="verification_candidate_stale")
            if attempt == 2:
                provider_head = "1" * 40
                await call(*verdict, reviewer_key, payload={"assignment_id": review["id"], "verdict": "pass",
                           "expected_task_version": submitted["task"]["version"], "observed_model": f"runtime-{reviewer_model}",
                           "reviewed_candidate_digest": candidate["digest"], "evidence": {"check": "Inspected candidate"}},
                           receipt="provider-head-drift", error="verification_candidate_stale")
                provider_head = format(attempt, "x") * 40
            previous_digest = candidate["digest"]
            rejected = await call(*verdict, reviewer_key, payload=request, receipt=f"reject-candidate-{attempt}")
            assert await call(*verdict, reviewer_key, payload=request, receipt=f"reject-candidate-{attempt}") == rejected
            if attempt == 1:
                first_request, first_rejection = request, rejected
            assert rejected["task"]["status"] == "active" and rejected["task"]["version"] > submitted["task"]["version"]
            assert rejected["review_assignment"]["state"] == "fulfilled"
            disposition = rejected["rework_handoff"]
            assert disposition["effective_mode"] == expected_mode
            assert (disposition["rejected_candidates"], disposition["failed_run_limit"]) == (attempt, 3)
            rework = rejected["rework_assignment"]
            queue = await call(*work, worker_key)
            assert queue["current"] is None and queue["queue_revision"] > begun["queue_revision"]
            if mode == "enforced" or attempt == 3:
                assert disposition["state"] == "held" and disposition["owner_actor_id"] == pm.id
                assert disposition["owner_role"] == "pm"
                recovery, = (await call(*recover, pm_key))["items"]
                assert recovery["rework_handoff"] == disposition
                if mode == "enforced":
                    assert rework["actor_id"] == worker.id and queue["state"] == "wait"
                    assert disposition["reason_codes"] == ["routing_selection_pending"]
                    await call(*begin, worker_key, payload={**start, "assignment_id": rework["id"],
                               "queue_revision": queue["queue_revision"]}, receipt="blocked-legacy-begin", error="routing_selection_pending")
                    await call("agent_update_assignment", f"/api/agent/assignments/{rework['id']}", pm_key, method="PATCH",
                               assignment_id=rework["id"], payload={"state": "cancelled", "reason": "Release held ownership",
                               "expected_queue_revision": queue["queue_revision"]}, receipt="release-held-rework")
                    released, = (await call(*recover, pm_key))["items"]
                    assert released["live_assignments"] == [] and released["task"]["version"] == rejected["task"]["version"]
                    assert released["rework_handoff"]["owner_actor_id"] == pm.id
                    assert released["recovery_codes"] == ["rework_assignment_missing"]
                else:
                    assert rework is None and recovery["live_assignments"] == [] and queue["state"] == "no_work"
                    assert disposition["reason_codes"] == ["rework_retry_budget_exhausted"]
            else:
                assert disposition["state"] == "ready" and disposition["owner_actor_id"] == worker.id
                assert queue["state"] == "start_assigned" and queue["next"]["assignment"]["id"] == rework["id"]
                assert queue["next"]["assignment"]["reviewer_profile_id"] == reviewer.profile_id
                assert not (await call(*recover, pm_key))["items"]
                detail = await call(*context, worker_key, task_id=task_id)
                finding = [row["payload"] for row in detail["timeline"] if row["title"] == "agent.verification_verdict"][-1]
                assert detail["start_ready"] and finding["evidence"] == request["evidence"]
                assert finding["reviewed_submission"]["criteria"] == [{"id": "behavior", "revision": 1}]
                assert finding["reviewed_submission"]["commit_url"] == commit_url
                assert finding["reviewed_submission"]["candidate_digest"] == candidate["digest"]
        assert await call(*verdict, reviewer_key, payload=first_request, receipt="reject-candidate-1") == first_rejection

    async with db_session_factory() as audit:
        runs = (await audit.scalars(select(AgentRun).where(AgentRun.task_id == task_id).order_by(AgentRun.id))).all()
        history = (await audit.scalars(select(TaskReviewRecord).where(TaskReviewRecord.task_id == task_id).order_by(TaskReviewRecord.id))).all()
        progress = (await audit.scalars(select(TaskProgressRecord).where(TaskProgressRecord.task_id == task_id).order_by(TaskProgressRecord.id))).all()
        task = await audit.get(Task, task_id)
        assert [(run.id, run.actor_id, run.status, run.pr_url) for run in runs] == [(rid, worker.id, "succeeded", pr_url) for rid in run_ids]
        assert [row.artifact_revision for row in history] == [row.artifact_revision for row in progress] == artifact_revisions
        assert [json.loads(row.evidence)["finding"] for row in history] == [f"Defect {i}" for i in range(1, len(runs) + 1)]
        assert task.claimed_by is None and task.claim_id is None and task.version == rejected["task"]["version"]
        assert provider_reads == ([] if mode == "enforced" else ["/repos/example/delivery-fixture/pulls/1"])


@databases
@pytest.mark.parametrize("transport", ["rest", "mcp"])
@pytest.mark.parametrize("case", ["fallback_budget", "worker_mismatch", "missing_receipt", "passing_rework"])
@pytest.mark.usefixtures("deployed_agent_skill_release")
async def test_compatibility_review_uses_receipted_worker_and_evidence(
    db_session, db_session_factory, task_factory, team_member_factory, monkeypatch, transport, case,
):
    monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "off")
    get_settings.cache_clear()
    team = await provision_ready_topology(db_session)
    member, spare = team.manifest.workers[:2]
    verifier, controller = team.manifest.verifiers[0], team.manifest.controller
    worker, alternate, reviewer, pm = (team.actors[row.actor_key] for row in (member, spare, verifier, controller))
    worker_key, alternate_key, reviewer_key, pm_key = (team.sink.keys[row.actor_key] for row in (member, spare, verifier, controller))
    base = await routing_base(db_session, topology=team, actor_key=member.actor_key, team_member_factory=team_member_factory,
                              task_factory=task_factory, title="Review the compatibility submission")
    task = base.task
    project = Project(name="Compatibility review", require_different_review_publisher=False)
    db_session.add(project)
    await db_session.flush()
    task.project_id = (await db_session.get(Iteration, task.iteration_id)).project_id = project.id
    task.effort_hours = 8
    briefs = TaskBriefService(db_session)
    brief = TaskBrief(goal="Deliver an inspectable result", scope="One output", verification="Check behavior and format", acceptance_criteria=[
        BriefCriterion(id="behavior", text="Produce the result"), BriefCriterion(id="format", text="Use the expected format"),
    ])
    await briefs.apply_brief(task, brief, enforce=False)
    brief.acceptance_criteria[0].text = "Produce the exact result"
    await briefs.apply_brief(task, brief, enforce=False)
    await db_session.commit()
    assert "routing" not in task.brief and task.brief["acceptance_criteria"][0]["revision"] == 2

    dispatch = "agent_create_assignment", "/api/agent/assignments"
    work = "agent_get_my_work", "/api/agent/me/work"
    begin = "agent_begin_my_work", "/api/agent/me/work/begin"
    submit = "agent_submit_my_work", "/api/agent/me/work/submit"
    reviews = "agent_get_my_reviews", "/api/agent/me/reviews"
    verdict = "agent_submit_review_verdict", "/api/agent/me/reviews/verdict"
    recover = "agent_list_recovery_tasks", "/api/agent/recovery"
    context = "agent_get_complete_task_context", f"/api/agent/tasks/{task.id}/context"
    async with recovery_api(transport, db_session_factory, monkeypatch) as call:
        capabilities = await call("agent_get_capabilities", "/api/agent/capabilities", worker_key)
        assert "typed-rework-recovery" in capabilities["features"]
        assert capabilities["model_aware_routing"]["effective_mode"] == "off"
        await call(*dispatch, pm_key, payload={"task_id": task.id, "actor_id": worker.id,
                   "expected_task_version": task.version, "reviewer_profile_id": reviewer.profile_id}, receipt="dispatch-compatibility")
        run_ids = []
        for attempt in range(1, 3 if case in {"fallback_budget", "passing_rework"} else 2):
            queue = await call(*work, worker_key)
            assert queue["state"] == "start_assigned"
            begun = await call(*begin, worker_key, payload={"assignment_id": queue["next"]["assignment"]["id"],
                "queue_revision": queue["queue_revision"], "model": f"runtime-{member.default_model_binding_key}"}, receipt=f"begin-compatibility-{attempt}")
            run_ids.append(begun["run"]["id"])
            commit = f"https://github.com/example/result/commit/{str(attempt) * 40}"
            pr = "https://github.com/example/result/pull/1"
            packet = {**fence(begun), "summary": "Candidate for inspection", "evidence": {"checks": "complete"},
                      "commit_url": commit, "pr_url": pr, "criterion_progress": [
                          {"criterion_id": criterion, "criterion_revision": revision, "state": "completed", "evidence": "Inspected"}
                          for criterion, revision in [("behavior", 2), ("format", 1)]]}
            submitted = await call(*submit, worker_key, payload=packet, receipt=f"submit-compatibility-{attempt}")
            assert await call(*submit, worker_key, payload=packet, receipt=f"submit-compatibility-{attempt}") == submitted
            review = await call(*dispatch, pm_key, payload={"task_id": task.id, "actor_id": reviewer.id, "purpose": "verification",
                "expected_task_version": submitted["task"]["version"], "reviewer_profile_id": reviewer.profile_id},
                receipt=f"dispatch-review-{attempt}")
            assert review["review_selection"] is None
            queued_review, = (await call(*reviews, reviewer_key))["items"]
            assert queued_review["assignment"]["id"] == review["id"]
            findings = {"criteria": [{"id": "behavior", "revision": 2, "result": "fail", "note": "Correct the exact result"},
                                     {"id": "format", "revision": 1, "result": "pass", "note": "Format verified"}]}
            request = {"assignment_id": review["id"], "expected_task_version": submitted["task"]["version"], "verdict": "reject",
                       "reason": "Correct the exact result", "evidence": findings}
            async with db_session_factory() as audit:
                receipt = await audit.scalar(select(AgentIdempotencyRecord).where(
                    AgentIdempotencyRecord.target_id == submitted["assignment"]["id"], AgentIdempotencyRecord.operation == "work.submit"))
                submission_sha256 = receipt.request_hash
                if case == "missing_receipt":
                    await audit.delete(receipt)
                    await audit.commit()
            basis = {"task_id": task.id, "task_version": submitted["task"]["version"], "run_id": begun["run"]["id"],
                     "brief_revision": submitted["task"]["brief_revision"], "artifact_revision": submitted["task"]["artifact_revision"],
                     "submission_sha256": submission_sha256, "commit_url": commit, "pr_url": pr, "base_commit_url": None}
            expected_digest = hashlib.sha256(json.dumps(basis, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            if case == "passing_rework" and attempt == 2:
                passing = {**request, "verdict": "pass", "reason": "Verified the corrected candidate",
                           "reviewed_candidate_digest": expected_digest}
                current_findings = [{**item, "result": "pass", "note": "Verified"} for item in findings["criteria"]]
                outdated = {**current_findings[0], "revision": 1}
                await call(*verdict, reviewer_key, payload={**passing, "expected_task_version": request["expected_task_version"] - 1,
                           "evidence": {"criteria": current_findings}}, receipt="stale-accept-version", error="version")
                for name, evidence in (
                    ("superseded", {"criteria": [outdated, current_findings[1]]}),
                    ("flat-superseded", {"criterion_id": "behavior", "criterion_revision": 1}),
                    ("unknown", {"criteria": [{**current_findings[0], "id": "unknown"}]}),
                    ("malformed", {"criteria": current_findings[0]}),
                ):
                    await call(*verdict, reviewer_key, payload={**passing, "evidence": evidence},
                               receipt=f"accept-{name}", error="verification_criterion_stale")
                without_digest = {key: value for key, value in passing.items() if key != "reviewed_candidate_digest"}
                await call(*verdict, reviewer_key, payload={**without_digest, "evidence": {"criteria": [outdated]}},
                           receipt="accept-stale-without-digest", error="verification_criterion_stale")
                assert (await call(*reviews, reviewer_key))["items"] == [queued_review]
                async with db_session_factory() as audit:
                    current = await audit.get(Task, task.id)
                    assert (current.status, current.version) == ("resolved", submitted["task"]["version"])
                    assert (await audit.get(AgentTaskAssignment, review["id"])).state == "queued"
                    assert not await audit.scalar(select(AgentIdempotencyRecord.id).where(
                        AgentIdempotencyRecord.operation == "verification.verdict", AgentIdempotencyRecord.target_id == review["id"]))
                    records = (await audit.scalars(select(TaskReviewRecord).where(TaskReviewRecord.task_id == task.id))).all()
                    assert [row.verdict for row in records] == ["reject"]
                passing["evidence"] = {"criteria": current_findings}
                async with db_session_factory() as session:
                    await record_verified_merge(session, task.id)
                    await session.commit()
                accepted = await call(*verdict, reviewer_key, payload=passing, receipt="accept-superseded")
                assert accepted["task"]["status"] == "closed" and accepted["review_assignment"]["state"] == "fulfilled"
                assert accepted["review_assignment"]["actor_id"] == first_rejection["review_assignment"]["actor_id"] == reviewer.id
                assert await call(*verdict, reviewer_key, payload=passing, receipt="accept-superseded") == accepted
                assert await call(*verdict, reviewer_key, payload=first_request, receipt="reject-compatibility-1") == first_rejection
                assert (await call(*reviews, reviewer_key))["items"] == []
                break
            if case in {"fallback_budget", "passing_rework"}:
                if attempt == 1:
                    await call(*verdict, reviewer_key, payload={**request, "evidence": {
                        "criterion_id": "missing-criterion", "criterion_revision": 999, "finding": "Unknown"}},
                        receipt="unknown-criterion", error="verification_criterion_stale")
                    superseded = {**findings["criteria"][0], "revision": 1}
                    await call(*verdict, reviewer_key, payload={**request, "evidence": {"criteria": [superseded]}},
                               receipt="superseded-criterion", error="verification_criterion_stale")
                else:
                    for identity in ("a" * 64, first_digest):
                        await call(*verdict, reviewer_key, payload={**request, "reviewed_candidate_digest": identity},
                                   receipt=f"unverified-identity-{identity}", error="verification_candidate_stale")
                async with db_session_factory() as audit:
                    current = await audit.get(Task, task.id)
                    assert (current.status, current.version) == ("resolved", submitted["task"]["version"])
                    assert (await audit.get(AgentTaskAssignment, review["id"])).state == "queued"
                    records = (await audit.scalars(select(TaskReviewRecord).where(TaskReviewRecord.task_id == task.id))).all()
                    assert len(records) == attempt - 1
                    events = (await audit.scalars(select(TaskEvent.id).where(
                        TaskEvent.task_id == task.id, TaskEvent.event_type == "agent.verification_verdict"))).all()
                    assert len(events) == attempt - 1
            elif case == "worker_mismatch":
                request["rework_actor_id"] = alternate.id
                request["reviewed_candidate_digest"] = expected_digest
            else:
                await call(*verdict, reviewer_key, payload={**request, "reviewed_candidate_digest": "a" * 64},
                           receipt="missing-candidate-identity", error="verification_candidate_stale")
                await call(*verdict, reviewer_key, payload=request, receipt="missing-criterion-revision", error="verification_criterion_stale")
                request["evidence"] = {"inspection": "Correct the exact result"}

            rejected = await call(*verdict, reviewer_key, payload=request, receipt=f"reject-compatibility-{attempt}")
            assert rejected["task"]["status"] == "active"
            assert rejected["review_assignment"]["state"] == "fulfilled"
            assert (await call(*reviews, reviewer_key))["items"] == []
            hold = rejected["rework_handoff"]
            assert (hold["rejected_candidates"], hold["failed_run_limit"]) == (attempt, 2)
            if case in {"fallback_budget", "passing_rework"} and attempt == 1:
                assert hold["state"] == "ready" and hold["owner_actor_id"] == worker.id
                assert rejected["rework_assignment"]["actor_id"] == worker.id
                detail = await call(*context, worker_key, task_id=task.id)
                finding = [row["payload"] for row in detail["timeline"] if row["title"] == "agent.verification_verdict"][-1]
                assert detail["start_ready"] and finding["evidence"] == findings
                first_digest, first_request, first_rejection = finding["reviewed_candidate_digest"], request, rejected
            else:
                assert rejected["rework_assignment"] is None
                assert (hold["state"], hold["owner_role"], hold["owner_actor_id"]) == ("held", "pm", pm.id)
                assert hold["reason_codes"] == [{"fallback_budget": "rework_retry_budget_exhausted",
                    "worker_mismatch": "rework_worker_mismatch", "missing_receipt": "rework_submission_owner_unavailable"}[case]]
                assert hold["worker_actor_id"] == (None if case == "missing_receipt" else worker.id)
                recovery, = (await call(*recover, pm_key))["items"]
                assert recovery["rework_handoff"] == hold and recovery["live_assignments"] == []
                page = await call("agent_get_pipeline_page", "/api/agent/pipeline/page?stage=recovery_required",
                                  pm_key, tool_args={"query": {"stage": "recovery_required"}})
                [item] = [item for item in page["items"] if item["id"] == task.id]
                assert page["stage"] == "recovery_required" and item["rework_handoff"] == hold
                assert item["assignee"]["id"] == task.assignee_id
                assert item["status"] == "active" and item["version"] == recovery["task"]["version"]
                assert recovery["recovery_codes"] == hold["reason_codes"]
                assert not recovery["claim_present"] and recovery["running_run_ids"] == []
                worker_queue = await call(*work, worker_key)
                assert worker_queue["state"] == "no_work" and worker_queue["queue_revision"] == begun["queue_revision"] + 1
                assert worker_queue["next"] is None and worker_queue["queue"] == []
                assert (await call(*work, alternate_key))["state"] == "no_work"
            async with db_session_factory() as audit:
                event = await audit.scalar(select(TaskEvent).where(TaskEvent.task_id == task.id,
                    TaskEvent.event_type == "agent.verification_verdict").order_by(TaskEvent.id.desc()).limit(1))
                recorded = json.loads(event.payload)
                if case == "missing_receipt":
                    assert recorded["reviewed_submission"] is None and recorded["reviewed_candidate_digest"] is None
                else:
                    assert recorded["reviewed_candidate_digest"] == recorded["reviewed_submission"]["candidate_digest"] == expected_digest
                    assert recorded["reviewed_submission"]["commit_url"] == commit and recorded["reviewed_submission"]["run_id"] == basis["run_id"]
                    assert recorded["reviewed_submission"]["criteria"] == [{"id": "behavior", "revision": 2}, {"id": "format", "revision": 1}]
        if case == "worker_mismatch":
            requeued = await call("agent_requeue_recovery", f"/api/agent/recovery/{task.id}/requeue", pm_key, task_id=task.id,
                payload={"actor_id": alternate.id, "expected_task_version": recovery["task"]["version"],
                         "expected_claim_generation": recovery["claim_generation"], "expected_live_assignment_ids": [],
                         "expected_running_run_ids": [], "reason": "PM approved a different worker"}, receipt="pm-reassignment")
            assert requeued["assignment"]["actor_id"] == alternate.id and requeued["assignment"]["assigned_by_actor_id"] == pm.id
            alternate_queue = await call(*work, alternate_key)
            assert alternate_queue["next"]["assignment"]["id"] == requeued["assignment"]["id"]
            assert not (await call(*recover, pm_key))["items"]
            page = await call("agent_get_pipeline_page", "/api/agent/pipeline/page?stage=recovery_required",
                              pm_key, tool_args={"query": {"stage": "recovery_required"}})
            assert task.id not in {item["id"] for item in page["items"]}
        if case == "fallback_budget":
            assert await call(*verdict, reviewer_key, payload=first_request, receipt="reject-compatibility-1") == first_rejection
            assert (await call(*work, worker_key))["state"] == "no_work"

    async with db_session_factory() as audit:
        history = (await audit.scalars(select(TaskReviewRecord).where(
            TaskReviewRecord.task_id == task.id).order_by(TaskReviewRecord.id))).all()
        assert len(history) == attempt
        if case == "passing_rework":
            assert [row.verdict for row in history] == ["reject", "accept"]
            assert json.loads(history[1].evidence) == {"criteria": current_findings}
            runs = (await audit.scalars(select(AgentRun).where(AgentRun.task_id == task.id).order_by(AgentRun.id))).all()
            assert [(run.id, run.actor_id, run.status) for run in runs] == [(rid, worker.id, "succeeded") for rid in run_ids]
            assert [row.artifact_revision for row in history] == [first_rejection["task"]["artifact_revision"],
                                                                  accepted["task"]["artifact_revision"]]
            event = await audit.scalar(select(TaskEvent.payload).where(
                TaskEvent.task_id == task.id, TaskEvent.event_type == "agent.verification_verdict",
                TaskEvent.idempotency_key == "accept-superseded"))
            proof = json.loads(event)["reviewed_submission"]
            assert proof["run_id"] == run_ids[-1] and proof["candidate_digest"] == expected_digest
            assert proof["criteria"] == [{"id": "behavior", "revision": 2}, {"id": "format", "revision": 1}]
        verdicts = (await audit.scalars(select(TaskEvent.id).where(
            TaskEvent.task_id == task.id, TaskEvent.event_type == "agent.verification_verdict"))).all()
        assert len(verdicts) == attempt
        assigned = (await audit.scalars(select(AgentTaskAssignment).where(
            AgentTaskAssignment.task_id == task.id, AgentTaskAssignment.actor_id == alternate.id))).all()
        assert [row.id for row in assigned] == ([requeued["assignment"]["id"]] if case == "worker_mismatch" else [])
