"""A release counts the current independent decisions on its linked work."""

import json
import secrets

import httpx
import pytest
from sqlalchemy import select

from app.main import app
from app.models.agent import AgentTaskAssignment, TaskEvent
from app.models.project import Project
from app.models.release import Release
from app.models.team_member import TeamMemberProfile
from app.services.agent_service import hash_api_key
from app.services.agent_routing_policy import ROUTING_DECISION_AUTHORITY
from app.services.identity_service import IdentityService
from app.services.task_context_revision_service import reserve_task_context_revision
from tests.test_github_reconciliation import github  # noqa: F401
from tests.test_review_provenance_transports import databases
from tests.test_scoped_review_evidence import through
from tests.test_team_pm_dispatch import db_session_factory  # noqa: F401


async def check_task_and_release(factory, monkeypatch, reader, task_id, release_id, *,
                                 status, accepted, counts, task_accepted=None):
    """Read the bounded task, release and matching task IDs through their public interfaces.

    ``accepted`` is the release's independent acceptance. ``task_accepted`` is the task's own
    recorded acceptance, which differs only for rows recorded before reviewed revisions existed.
    """
    from tests.test_delivery_prerequisite_tools import transport_api
    from tests.test_managed_authority import client

    implemented = status in {"resolved", "closed"}
    task_accepted = accepted if task_accepted is None else task_accepted
    unknown = status == "closed" and not task_accepted

    def check_detail(task):
        assert (task["status"], task["is_implemented"], task["is_accepted"], task["acceptance_unknown"]) == (
            status, implemented, task_accepted, unknown,
        )

    for transport in ("rest", "mcp"):
        async with transport_api(transport, factory, monkeypatch) as read:
            ok, detail = await read(reader, "agent_get_task_detail", "GET", f"/api/tasks/{task_id}/detail",
                                    arguments={"task_id": task_id})
            assert ok, detail
            check_detail(detail["task"])
            ok, release = await read(reader, "workspace_get_release", "GET", f"/api/releases/{release_id}",
                                     arguments={"release_id": release_id})
            assert ok, release
            assert tuple(release[k] for k in ("total_tasks", "implemented_tasks", "accepted_tasks",
                                              "acceptance_unknown_tasks")) == counts
    from app import mcp_server
    server = mcp_server.create_mcp_server()
    application = mcp_server.MCPAgentKeyMiddleware(server.streamable_http_app())
    async with server.session_manager.run(), httpx.AsyncClient(
        transport=httpx.ASGITransport(app=application), base_url="http://localhost:8001",
        headers={"X-Agent-API-Key": reader, "Accept": "application/json, text/event-stream"},
    ) as mcp:
        response = await mcp.post("/", json={"jsonrpc": "2.0", "id": 1, "method": "resources/read",
                                             "params": {"uri": f"workchord://tasks/{task_id}"}})
        assert response.is_success, response.text
        check_detail(json.loads(response.json()["result"]["contents"][0]["text"]))
    async with client() as browser:
        check_detail((await browser.get(f"/api/tasks/{task_id}")).json())
        for metric, included in (("closed", status == "closed"), ("accepted", accepted), ("implemented", implemented),
                                 ("acceptance_unknown", status == "closed" and not accepted)):
            matches = await browser.get("/api/tasks/metric-matches", params={"release_id": release_id, "metric": metric})
            assert matches.is_success, matches.text
            assert (task_id in {row["id"] for row in matches.json()["items"]}) == included


@databases
@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_merge_rule_implements_then_assigned_verdict_accepts(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, transport,
):
    from app.services.release_service import ReleaseService
    from tests.test_github_reconciliation import (
        FakeGitHub, SHA_A, _as, _deliver_webhook, _delivery, _delivery_payload, _merge_rule,
    )

    db = db_session
    project = Project(name="Linked delivery")
    db.add(project)
    await db.flush()
    task, link = await _delivery(db, task_factory, actor_factory, project)
    task.status = "active"
    release = Release(name="Linked release", project_id=project.id, tasks=[task])
    db.add(release)
    key = secrets.token_urlsafe()
    reviewer = await actor_factory(role="verifier", profile=await profile_factory(), api_key_hash=hash_api_key(key),
                                   scopes=json.dumps(["verification:read", "verification:write"]))
    await _merge_rule(db, project.id)
    now = "2026-07-01T12:00:00Z"
    payload = _delivery_payload("closed", FakeGitHub.payload(SHA_A, now, state="closed", merged_at=now))
    _as(db, project)
    observed = await _deliver_webhook(db, "linked-merge", payload)
    assert [r.outcome for r in observed.automation_results] == ["applied"]
    await db.refresh(task)
    assert (task.status, task.accepted_version) == ("resolved", None)
    counts = await ReleaseService(db).get_by_id(release.id)
    assert (counts.implemented_tasks, counts.accepted_tasks) == (1, 0)

    assignment = AgentTaskAssignment(task_id=task.id, actor_id=reviewer.id, purpose="verification",
                                     state="queued", task_version=task.version)
    db.add(assignment)
    await db.commit()
    version = task.version
    review = await through(transport, db_session_factory, monkeypatch, "agent_submit_review_verdict",
                           "/api/agent/me/reviews/verdict", key,
                           dict(assignment_id=assignment.id, expected_task_version=version,
                                verdict="pass", evidence={"pull_request": link.url, "reviewed_head": SHA_A}),
                           receipt="review-linked-merge")
    assert review["review_assignment"]["state"] == "fulfilled"
    assert review["task"]["is_accepted"]
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost") as browser:
        path = f"/api/tasks/{task.id}/reviews/current"
        before = await browser.get(path)
        assert before.status_code == 200
        record = before.json()["review"]
        assert record["kind"] == "review" and record["verdict"] == "accept"
        assert record["reviewed_task_version"] == version
        assert record["task_version"] == review["task"]["version"]
        replay = await _deliver_webhook(db, "linked-merge", payload)
        assert replay.ignored_reason == "duplicate_delivery"
        after = await browser.get(path)
        assert after.status_code == 200 and after.json() == before.json()
        history = await browser.get(f"/api/tasks/{task.id}/reviews")
        assert history.status_code == 200 and history.json() == [record]
    await db.refresh(task)
    assert task.accepted_version == task.version == review["task"]["version"]
    counts = await ReleaseService(db).get_by_id(release.id)
    assert (counts.implemented_tasks, counts.accepted_tasks, counts.acceptance_unknown_tasks) == (1, 1, 0)


@databases
@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_release_counts_independent_verdict(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, transport,
):
    db = db_session
    reviewer_key = secrets.token_urlsafe()
    reviewer = await actor_factory(role="verifier", profile=await profile_factory(),
                                   api_key_hash=hash_api_key(reviewer_key),
                                   scopes=json.dumps(["verification:read", "verification:write"]))
    other_key = secrets.token_urlsafe()
    await actor_factory(role="verifier", api_key_hash=hash_api_key(other_key), scopes=json.dumps(["admin"]))
    worker = await actor_factory()
    principal = (await IdentityService(db).actor_context(reviewer)).principal_id
    project = Project(name="Reviewed deliveries")
    coordinator = TeamMemberProfile(display_name="Release coordinator", profile_kind="human")
    db.add_all([project, coordinator])
    await db.flush()
    accepted, rejected, manual, self_review, shared_profile, previous_executor = [
        await task_factory(project_id=project.id, title=title, status="resolved")
        for title in ("Reviewed change", "Incorrect result", "Closed directly", "Reviewer contribution",
                      "Change made under reviewer's profile", "Change executed by the reviewer")
    ]
    self_review.executed_by_principal_id = principal
    release = Release(name="Candidate", project_id=project.id, tasks=[accepted, rejected, manual])
    db.add(release)
    assignments = [AgentTaskAssignment(task_id=task.id, actor_id=reviewer.id, purpose="verification",
                                       state="queued", task_version=task.version)
                   for task in (accepted, rejected, self_review, shared_profile, previous_executor)]
    db.add_all(assignments)
    db.add(AgentTaskAssignment(task_id=previous_executor.id, actor_id=reviewer.id, purpose="execution",
                               state="fulfilled", task_version=previous_executor.version))
    db.add(AgentTaskAssignment(task_id=shared_profile.id, actor_id=worker.id, purpose="execution",
                               state="fulfilled", task_version=shared_profile.version, routing_snapshot=json.dumps({
                                   "schema_version": "routing-decision-snapshot-v1",
                                   "authority": ROUTING_DECISION_AUTHORITY, "profile_id": reviewer.profile_id,
                               })))
    await db.commit()

    async def submit(task, assignment, decision, *, key=reviewer_key, version=None, error=None):
        payload = dict(assignment_id=assignment.id, expected_task_version=task.version if version is None else version, verdict=decision,
                       evidence={"inspection": "Compared the submitted result to the criterion"})
        if decision == "reject":
            payload.update(reason="Result differs from expected", rework_actor_id=worker.id)
        return await through(transport, db_session_factory, monkeypatch, "agent_submit_review_verdict",
                             "/api/agent/me/reviews/verdict", key, payload,
                             receipt=f"decision-{assignment.id}", error=error)

    # An admin-scoped agent cannot decide another reviewer's assignment; an owner override is a separate record.
    await submit(accepted, assignments[0], "pass", key=other_key, error="Review belongs to another actor")
    await submit(rejected, assignments[1], "reject", key=other_key, error="Review belongs to another actor")
    await submit(accepted, assignments[0], "pass", version=accepted.version + 1, error="task_version_conflict")
    for decision in ("pass", "reject"):
        await submit(self_review, assignments[2], decision, error="independent_review_required")
        await submit(shared_profile, assignments[3], decision, error="verification_profile_not_independent")
        await submit(previous_executor, assignments[4], decision, error="independent_review_required")
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost") as browser:
        profile = await browser.put("/api/auth/local-profile", json={"profile_id": coordinator.id})
        assert profile.is_success, profile.text
        # A plain close is refused; work closed that way before is closed without an acceptance record.
        refused = await browser.put(f"/api/tasks/{manual.id}/status",
                                    json={"status": "closed", "expected_version": manual.version})
        assert refused.status_code == 400 and "/review" in refused.json()["detail"], refused.text
        async with db_session_factory() as legacy:
            from app.authority import internal_authority
            from app.models.task import Task
            with internal_authority(legacy):
                (await legacy.get(Task, manual.id)).status = "closed"
                await legacy.commit()
        for task, assignment, decision in ((accepted, assignments[0], "pass"), (rejected, assignments[1], "reject")):
            receipt = await submit(task, assignment, decision)
            assert await submit(task, assignment, decision) == receipt
            assert receipt["review_assignment"]["state"] == "fulfilled"
            assert receipt["review_assignment"]["actor_id"] == reviewer.id
            assert receipt["review_assignment"]["id"] == assignment.id
            assert receipt["review_assignment"]["task_id"] == task.id
            assert receipt["task"]["is_accepted"] == (decision == "pass")
            if decision == "reject":
                assert receipt["rework_assignment"] is None
                assert receipt["rework_handoff"]["state"] == "held"
                assert "rework_submission_owner_unavailable" in receipt["rework_handoff"]["reason_codes"]
            current = (await browser.get(f"/api/tasks/{task.id}/reviews/current")).json()
            row = current["review"]
            assert current["task_version"] == row["task_version"] == receipt["task"]["version"]
            assert row["reviewed_task_version"] == task.version
            assert (row["brief_revision"], row["artifact_revision"]) == (task.brief_revision, task.artifact_revision)
            assert row["principal_id"] == principal and row["kind"] == "review"
            assert row["verdict"] == ("accept" if decision == "pass" else "reject")
            assert json.loads(row["evidence"]) == {"inspection": "Compared the submitted result to the criterion"}
            timeline = (await browser.get(f"/api/tasks/{task.id}/timeline")).json()
            event, = [item for item in timeline["items"] if item["title"] == "agent.verification_verdict"]
            evidence = event["payload"]
            assert event["actor_id"] == reviewer.id and evidence["assignment_id"] == assignment.id
            assert evidence["reviewed_task_version"] == task.version and evidence["verdict"] == decision
            assert (evidence["brief_revision"], evidence["artifact_revision"]) == (task.brief_revision, task.artifact_revision)

        for task in (manual, self_review, shared_profile, previous_executor):
            assert (await browser.get(f"/api/tasks/{task.id}/reviews/current")).json()["review"] is None
        manual_state = (await browser.get(f"/api/tasks/{manual.id}")).json()
        assert manual_state["status"] == "closed" and manual_state["acceptance_unknown"] and not manual_state["is_accepted"]
        counts = (await browser.get(f"/api/releases/{release.id}")).json()
        assert (counts["total_tasks"], counts["implemented_tasks"], counts["accepted_tasks"],
                counts["acceptance_unknown_tasks"]) == (3, 2, 1, 1)
        for metric, task in (("accepted", accepted), ("acceptance_unknown", manual)):
            matches = (await browser.get("/api/tasks/metric-matches",
                                         params={"release_id": release.id, "metric": metric})).json()
            assert [item["id"] for item in matches["items"]] == [task.id]

        assert (await browser.get(f"/api/tasks/{manual.id}/reviews")).json() == []
        for task, status, passed in ((accepted, "closed", True), (manual, "closed", False), (rejected, "active", False)):
            await check_task_and_release(db_session_factory, monkeypatch, other_key, task.id, release.id,
                                         status=status, accepted=passed, counts=(3, 2, 1, 1))

        for preserved in (True, False):
            async with db_session_factory() as edit:
                await reserve_task_context_revision(edit, accepted.id, context_kind="external_link",
                                                    action="observed" if preserved else "changed",
                                                    preserve_acceptance=preserved)
                await edit.commit()
            counts = (await browser.get(f"/api/releases/{release.id}")).json()
            current = (await browser.get(f"/api/tasks/{accepted.id}/reviews/current")).json()
            assert counts["accepted_tasks"] == int(preserved)
            assert (current["review"] is not None) == preserved


@databases
async def test_older_acceptance_needs_an_assigned_verdict_receipt(
    db_session, db_session_factory, task_factory, actor_factory, monkeypatch,
):
    from app.routers.task_domain import current_task_review, task_reviews
    from app.models.agent import AgentIdempotencyRecord
    from app.models.identity import Principal
    from app.models.task_brief import TaskReviewRecord
    from app.services.release_service import ReleaseService
    from app.utils.time import utc_now

    db = db_session
    from app import database
    monkeypatch.setattr(database, "async_session_maker", db_session_factory)
    reader = secrets.token_urlsafe()
    actor = await actor_factory(role="verifier", scopes=json.dumps(["tasks:read"]), api_key_hash=hash_api_key(reader))
    principal = Principal(kind="agent", display_name="Verifier", agent_actor_id=actor.id)
    project = Project(name="Existing work")
    db.add_all([project, principal])
    await db.flush()
    task = await task_factory(project_id=project.id, status="closed", version=2, accepted_version=2,
                              accepted_at=utc_now(), accepted_by_principal_id=principal.id)
    release = Release(name="Delivery", project_id=project.id, tasks=[task])
    assignment = AgentTaskAssignment(task_id=task.id, purpose="verification", actor_id=actor.id,
                                     state="fulfilled", task_version=task.version)
    review = TaskReviewRecord(task_id=task.id, original_task_id=task.id, task_version=task.version,
                              brief_revision=task.brief_revision, artifact_revision=task.artifact_revision,
                              principal_id=principal.id, verdict="accept", reason="Checked delivery", evidence="")
    db.add_all([release, assignment, review])
    await db.commit()
    assert (await ReleaseService(db).get_by_id(release.id)).accepted_tasks == 0
    assert (await current_task_review(task.id, db))["review"] is None
    assert await task_reviews(task.id, db, limit=10, after_id=0) == [review]
    db.add(AgentIdempotencyRecord(actor_id=actor.id, target_type="assignment", target_id=assignment.id,
                                  operation="verification.verdict", idempotency_key="held-verdict", request_hash="a" * 64))
    await db.commit()
    assert (await ReleaseService(db).get_by_id(release.id)).accepted_tasks == 0
    await check_task_and_release(db_session_factory, monkeypatch, reader, task.id, release.id,
                                 status="closed", accepted=False, counts=(1, 1, 0, 1), task_accepted=True)
    decision = {"assignment_id": assignment.id, "verdict": "pass", "task_version": task.version}
    for key, mismatch in (("changes-requested", {"verdict": "reject"}),
                          ("previous-version", {"task_version": task.version - 1}),
                          ("other-assignment", {"assignment_id": assignment.id + 1})):
        db.add_all([
            AgentIdempotencyRecord(actor_id=actor.id, target_type="assignment", target_id=assignment.id,
                                   operation="verification.verdict", idempotency_key=key, request_hash="a" * 64),
            TaskEvent(task_id=task.id, actor_type="agent", actor_id=actor.id,
                      event_type="agent.verification_verdict", idempotency_key=key,
                      payload=json.dumps({**decision, **mismatch})),
        ])
    await db.commit()
    assert (await ReleaseService(db).get_by_id(release.id)).accepted_tasks == 0
    db.add(TaskEvent(task_id=task.id, actor_type="agent", actor_id=actor.id,
                     event_type="agent.verification_verdict", idempotency_key="held-verdict",
                     payload=json.dumps(decision)))
    await db.commit()
    assert (await ReleaseService(db).get_by_id(release.id)).accepted_tasks == 1
    assert (await current_task_review(task.id, db))["review"] == review
    assert await task_reviews(task.id, db, limit=10, after_id=0) == [review]
    await check_task_and_release(db_session_factory, monkeypatch, reader, task.id, release.id,
                                 status="closed", accepted=True, counts=(1, 1, 1, 0))
    assert review.reviewed_task_version is None
    db.add(AgentTaskAssignment(task_id=task.id, purpose="execution", actor_id=actor.id,
                               state="fulfilled", task_version=task.version - 1))
    await db.commit()
    assert (await ReleaseService(db).get_by_id(release.id)).accepted_tasks == 0
    assert (await current_task_review(task.id, db))["review"] is None
    assert await task_reviews(task.id, db, limit=10, after_id=0) == [review]


@databases
async def test_pre_upgrade_acceptances_in_each_scope(
    db_session, db_session_factory, task_factory,
):
    """Rows written before the reviewed revision existed keep their meaning after an upgrade.

    Project, iteration and task acceptance keep the recorded acceptance. A release counts
    only an independent verdict: an older person's review command, recognised by its
    evidence, and never an older status close or self-review.
    """
    from app.routers.task_domain import current_task_review
    from app.models.identity import Principal
    from app.models.iteration import Iteration
    from app.services.work_metrics import aggregate_metrics, task_signals
    from app.models.task_brief import TaskReviewRecord
    from app.services.release_service import ReleaseService
    from app.utils.time import utc_now

    db = db_session
    executor = Principal(kind="human", display_name="Executor")
    reviewer = Principal(kind="human", display_name="Reviewer")
    project = Project(name="Existing human reviews")
    db.add_all([project, executor, reviewer])
    await db.flush()

    iteration = None

    async def accepted_task(evidence, *, executed_by=executor):
        nonlocal iteration
        task = await task_factory(iteration=iteration, project_id=project.id, status="closed", version=3, accepted_version=3,
                                  accepted_at=utc_now(), accepted_by_principal_id=reviewer.id,
                                  executed_by_principal_id=executed_by.id)
        review = TaskReviewRecord(task_id=task.id, original_task_id=task.id, task_version=task.version,
                                  brief_revision=task.brief_revision, artifact_revision=task.artifact_revision,
                                  principal_id=reviewer.id, verdict="accept", reason="Checked delivery",
                                  evidence=evidence)
        db.add(review)
        iteration = iteration or await db.get(Iteration, task.iteration_id)
        return task, review

    # The review command stored the reviewer's criterion evidence; a status close stored none.
    reviewed, review = await accepted_task('{"criteria": [{"criterion_id": "a", "met": true}]}')
    status_closed, _ = await accepted_task("")
    self_reviewed, _ = await accepted_task("Looked at my own change", executed_by=reviewer)
    release = Release(name="Upgraded delivery", project_id=project.id, tasks=[reviewed, status_closed, self_reviewed])
    db.add(release)
    await db.commit()

    assert all(row.reviewed_task_version is None for row in (await db.scalars(select(TaskReviewRecord))).all())
    assert (await ReleaseService(db).get_by_id(release.id)).accepted_tasks == 1
    assert (await current_task_review(reviewed.id, db))["review"] == review
    assert (await current_task_review(status_closed.id, db))["review"] is None
    assert (await current_task_review(self_reviewed.id, db))["review"] is None
    tasks = [reviewed, status_closed, self_reviewed]
    assert (await aggregate_metrics(db, project_id=project.id))["accepted_tasks"] == 3
    assert (await aggregate_metrics(db, iteration_id=iteration.id))["accepted_tasks"] == 3
    assert (await aggregate_metrics(db, project_id=project.id, task_ids=[task.id for task in tasks],
                                    release_scope=True))["accepted_tasks"] == 1
    for task in tasks:
        await db.refresh(task)
        assert task_signals(task)["is_accepted"] is True


@databases
@pytest.mark.usefixtures("deployed_agent_skill_release")
@pytest.mark.parametrize("transport", ["rest", "mcp"])
@pytest.mark.parametrize("initial_head", ["unobserved", "moves-on-first-refresh", "diverged"])
async def test_review_of_commit_in_submission_artifacts(
    db_session, db_session_factory, task_factory, team_member_factory, monkeypatch, github, transport, initial_head,
):
    from app.config import get_settings
    from app.models.agent import AgentIdempotencyRecord
    from app.models.iteration import Iteration
    from app.services.external_link_service import ExternalLinkService
    from app.services.github_reconciliation_service import GitHubReconciliationService
    from app.services.github_status_service import GitHubStatusService
    from app.services.review_provenance import digest
    from tests.test_agent_team_setup_qualification import provision_ready_topology, routing_base
    from tests.test_github_reconciliation import REPO, SHA_A, SHA_B
    from tests.test_managed_authority import client
    from tests.test_review_provenance_transports import fence
    from tests.test_team_pm_recovery import recovery_api

    monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "off")
    get_settings.cache_clear()
    db = db_session
    team = await provision_ready_topology(db)
    member, verifier, manager = team.manifest.workers[0], team.manifest.verifiers[0], team.manifest.controller
    worker, reviewer = (team.actors[row.actor_key] for row in (member, verifier))
    worker_key, reviewer_key, pm_key = (team.sink.keys[row.actor_key] for row in (member, verifier, manager))
    base = await routing_base(db, topology=team, actor_key=member.actor_key, team_member_factory=team_member_factory,
                              task_factory=task_factory, title="Inspect the submitted artifact")
    task = base.task
    project = Project(name="Artifact review", require_different_review_publisher=False)
    db.add(project)
    await db.flush()
    task.project_id = (await db.get(Iteration, task.iteration_id)).project_id = project.id
    task.effort_hours = 8
    release = Release(name="Export", project_id=project.id, tasks=[task])
    db.add(release)
    await db.commit()
    assert not task.brief
    pr, commit = f"{REPO}/pull/39", f"{REPO}/commit/{SHA_A}"
    link = await ExternalLinkService(db).create_task_github_link(task.id, pr)

    async def observe(head, minute):
        async with db_session_factory() as session:
            github.pull = github.payload(head, f"2026-07-01T10:{minute:02}:00Z")
            observed = await (await GitHubStatusService.from_runtime(session)).refresh_pull_request_status(link.id)
            assert observed.metadata_json["head_sha"] == head

    if initial_head == "diverged":
        await observe(SHA_B, 0)
    await db.refresh(task)
    async with recovery_api(transport, db_session_factory, monkeypatch) as call:
        dispatch = "agent_create_assignment", "/api/agent/assignments"
        verdict = "agent_submit_review_verdict", "/api/agent/me/reviews/verdict"
        await call(*dispatch, pm_key, payload={"task_id": task.id, "actor_id": worker.id,
                   "expected_task_version": task.version, "reviewer_profile_id": reviewer.profile_id}, receipt="dispatch-export")
        queue = await call("agent_get_my_work", "/api/agent/me/work", worker_key)
        begun = await call("agent_begin_my_work", "/api/agent/me/work/begin", worker_key,
                           payload={"assignment_id": queue["next"]["assignment"]["id"], "queue_revision": queue["queue_revision"],
                                    "model": f"runtime-{member.default_model_binding_key}"}, receipt="begin-export")
        submitted = await call("agent_submit_my_work", "/api/agent/me/work/submit", worker_key,
                               payload={**fence(begun), "summary": "Export ready", "evidence": {"inspection": "Verified output"},
                                        "pr_url": pr, "artifact_links": [commit]}, receipt="submit-export")
        assert submitted["run"]["commit_url"] is None and submitted["run"]["artifact_links"] == [commit]
        version = submitted["task"]["version"]
        assignment = await call(*dispatch, pm_key, payload={"task_id": task.id, "actor_id": reviewer.id,
                                "expected_task_version": version, "purpose": "verification"}, receipt="assign-export-review")
        assert assignment["review_selection"] is None
        async with db_session_factory() as audit:
            receipt_hash = await audit.scalar(select(AgentIdempotencyRecord.request_hash).where(
                AgentIdempotencyRecord.target_id == begun["assignment"]["id"], AgentIdempotencyRecord.operation == "work.submit"))
        identity = digest(dict(task_id=task.id, task_version=version, run_id=begun["run"]["id"],
                               brief_revision=task.brief_revision, artifact_revision=task.artifact_revision,
                               pr_url=pr, commit_url=commit, base_commit_url=None, submission_sha256=receipt_hash))
        request = dict(assignment_id=assignment["id"], expected_task_version=version, reviewed_candidate_digest=identity,
                       verdict="pass", evidence={"inspection": "Checked the submitted export"})
        path = f"/api/tasks/{task.id}/reviews"
        async with client() as browser:
            if initial_head == "diverged":
                await call(*verdict, reviewer_key, payload=request, receipt="review-export", error="verification_candidate_stale")
                assert (await browser.get(path)).json() == []
                await db.refresh(task)
                assert task.version == version and task.accepted_version is None
                await db.refresh(link)
                assert link.metadata_json["head_sha"] == SHA_B
                assert (await db.get(AgentTaskAssignment, assignment["id"])).state == "queued"
                await check_task_and_release(db_session_factory, monkeypatch, pm_key, task.id, release.id,
                                             status="resolved", accepted=False, counts=(1, 1, 0, 0))
                return

            if initial_head == "moves-on-first-refresh":
                request.pop("reviewed_candidate_digest")
            # The pass closes only after the merge of the submitted commit is verified.
            from tests.support.merge import record_verified_merge
            async with db_session_factory() as session:
                await record_verified_merge(session, task.id, head=SHA_A)
                await session.commit()
            result = await call(*verdict, reviewer_key, payload=request, receipt="review-export")
            assert await call(*verdict, reviewer_key, payload=request, receipt="review-export") == result
            assert result["review_assignment"]["state"] == "fulfilled"
            record = (await browser.get(path + "/current")).json()["review"]
            assert record["reviewed_task_version"] == version
            event = await db.scalar(select(TaskEvent).where(TaskEvent.task_id == task.id,
                                    TaskEvent.event_type == "agent.verification_verdict"))
            assert json.loads(event.payload)["reviewed_candidate_digest"] == identity
            first_matches = initial_head == "unobserved"
            heads = (None, SHA_A, SHA_B, SHA_A) if first_matches else (None, SHA_B, SHA_A)
            for index, head in enumerate(heads):
                if head:
                    await observe(head, index)
                await db.refresh(task)
                current = (await browser.get(path + "/current")).json()
                assert task.version == current["task_version"] == record["task_version"] + index
                preserved = index == 0 or first_matches and index == 1
                assert task.accepted_version == record["task_version"] + int(first_matches and index > 0)
                assert current["review"] == (record if preserved else None)
                assert (await browser.get(path)).json() == [record]
                view = await GitHubReconciliationService(db).view(task.id)
                assert view["accepted"] == preserved and view["pull_requests"][0]["submitted_sha"] == SHA_A
                await check_task_and_release(db_session_factory, monkeypatch, pm_key, task.id, release.id,
                                             status="closed", accepted=preserved, counts=(1, 1, int(preserved), int(not preserved)))
            preserved_events = (await db.scalars(select(TaskEvent).where(TaskEvent.task_id == task.id,
                               TaskEvent.event_type == "acceptance_preserved_after_observation"))).all()
            assert [json.loads(e.payload)["current_version"] for e in preserved_events] == (
                [record["task_version"] + 1] if first_matches else [])
