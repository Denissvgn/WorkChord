"""Task reads show only verified, current review and delivery evidence of submitted work."""

from datetime import date, timedelta
import json
import secrets

import httpx
import pytest
from sqlalchemy import event, select

from app.authority import Authority
from app.main import app
from app.models.agent import AgentActor, AgentRun, AgentTaskAssignment, TaskEvent
from app.models.external_link import ExternalLink
from app.models.identity import Principal, ProjectMembership, WorkspaceMembership
from app.models.release import Release, ReleaseDeployment
from app.models.task import Task
from app.models.task_brief import TaskProgressRecord
from app.services.agent_service import hash_api_key
from app.services.delivery_evidence import annotate, delivery_evidence
from app.schemas.external_link import ExternalLinkUpdate
from app.services.external_link_service import ExternalLinkService
from app.services.github_reconciliation_service import GitHubReconciliationService
from app.services.github_status_service import GitHubStatusService
from app.services.task_service import TaskService
from app.utils.github_links import pull_request_key
from app.utils.time import utc_now
from tests.test_delivery_merge_gate import agent_api
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_github_reconciliation import (  # noqa: F401
    MERGE, PR_URL, REPO, SHA_A, SHA_B, FakeGitHub, _deliver_webhook, _delivery, _delivery_payload, _events,
    _merge_rule, _project, github,
)
from tests.test_managed_authority import client as session_client, managed_store  # noqa: F401
from tests.test_observer_sessions import pair_managed
from tests.test_review_provenance_transports import databases
from tests.test_start_on_accepted_prerequisite import approve
from tests.test_schedule_follows_actual_dates import _begin_next, _client, _seed
from tests.test_team_pm_dispatch import db_session_factory  # noqa: F401

NOW = "2026-07-01T12:00:00Z"
PM_KEY = "delivery-evidence-pm-key"


def pull(head, *, updated="2026-07-01T10:00:00Z", base="main", merged=False, draft=False, closed=False):
    payload = FakeGitHub.payload(head, updated, state="closed" if merged or closed else "open",
                                 merged_at=updated if merged else None, draft=draft)
    payload["base"] = {"ref": base}
    return payload


async def webhook(factory, delivery_id, payload, action="synchronize"):
    async with factory() as db:
        await _deliver_webhook(db, delivery_id, _delivery_payload("closed" if payload["state"] == "closed" else action,
                                                                  payload))


async def refresh(db, link_id):
    service = await GitHubStatusService.from_runtime(db)
    await service.refresh_pull_request_status(link_id)


async def command(client, key, method, path, body, receipt):
    response = await client.request(method, path, json=body, headers={
        "X-Agent-API-Key": key, "Idempotency-Key": receipt, "X-Agent-Rationale": "Delivery review",
        "X-Correlation-ID": receipt})
    assert response.status_code in {200, 201}, response.text
    return response.json()


def flatten(rows):
    for row in rows:
        yield row
        yield from flatten(row.get("children") or [])


async def shown(client, headers, iteration_id, task_id):
    """The evidence of one task; the detail, the single read and the list must agree."""
    detail = await client.get(f"/api/tasks/{task_id}/detail", headers=headers)
    single = await client.get(f"/api/tasks/{task_id}", headers=headers)
    listed = await client.get(f"/api/iterations/{iteration_id}/tasks", headers=headers)
    assert detail.status_code == single.status_code == listed.status_code == 200, (detail.text, single.text, listed.text)
    row = next(item for item in flatten(listed.json()) if item["id"] == task_id)
    found = single.json().get("delivery_evidence")
    assert detail.json()["task"].get("delivery_evidence") == found == row.get("delivery_evidence")
    return found


def submission_body(receipt, sha):
    return {"assignment_id": receipt["assignment"]["id"], "run_id": receipt["run"]["id"],
            "claim_id": receipt["claim_id"], "claim_generation": receipt["claim_generation"],
            "expected_task_version": receipt["task"]["version"], "summary": "Implemented result",
            "evidence": {"inspection": "Worker observation"}, "commit_url": f"{REPO}/commit/{sha}", "pr_url": PR_URL,
            "criterion_progress": [{"criterion_id": "result", "criterion_revision": 1, "state": "completed",
                                    "evidence": "Artifact inspected"}]}


async def team(factory, scenario, plan=("work",)):
    """Tasks queued for the worker, a verifier, a dispatching PM, and a linked pull request on the first."""
    ids = await _seed(factory, scenario, {
        key: (date(2026, 1, 21), date(2026, 1, 22), (), index + 1, True) for index, key in enumerate(plan)})
    async with factory() as db:
        verifier = await db.get(AgentActor, scenario.actors[1])
        verifier.scopes = json.dumps(["verification:read", "verification:write", "tasks:read"])
        db.add(AgentActor(name="delivery-pm", display_name="Delivery PM", role="pm", api_key_hash=hash_api_key(PM_KEY),
                          scopes=json.dumps(["admin", "assignments:write", "assignments:read", "tasks:read"])))
        await _merge_rule(db, scenario.projects[0])
        link = await ExternalLinkService(db).create_task_github_link(ids[plan[0]], PR_URL, commit=False)
        await db.commit()
        for task_id in ids.values():  # Linking moved the task on; issue the queued work for it as it is now.
            queued = await db.scalar(select(AgentTaskAssignment).where(AgentTaskAssignment.task_id == task_id))
            queued.task_version = (await db.get(Task, task_id, populate_existing=True)).version
        await db.commit()
        link_id = link.id
    return ids, link_id


async def test_the_evidence_follows_review_checks_merge_and_deployment(delivery_store, github):
    factory, scenario, _ = delivery_store
    ids, link_id = await team(factory, scenario)
    task_id, iteration_id = ids["work"], scenario.iterations[0]
    worker_key, reviewer_key = scenario.actor_keys
    reader = {"X-Agent-API-Key": PM_KEY}

    async with _client() as http:
        async def read():
            return await shown(http, reader, iteration_id, task_id)

        async def version():
            async with factory() as db:
                return (await db.get(Task, task_id)).version

        async def assign(receipt):
            return await command(http, PM_KEY, "POST", "/api/agent/assignments",
                                 {"task_id": task_id, "actor_id": scenario.actors[1], "purpose": "verification",
                                  "expected_task_version": await version()}, receipt)

        async def cancel(assignment, receipt):
            async with factory() as db:
                queue_revision = (await db.get(AgentActor, scenario.actors[1])).queue_revision
            await command(http, PM_KEY, "PATCH", f"/api/agent/assignments/{assignment['id']}",
                          {"state": "cancelled", "expected_queue_revision": queue_revision}, receipt)

        async def verdict(assignment, sha, value, receipt, **extra):
            return await command(http, reviewer_key, "POST", "/api/agent/me/reviews/verdict", {
                "assignment_id": assignment["id"], "expected_task_version": await version(), "verdict": value,
                "evidence": {"pull_request": PR_URL, "reviewed_head": sha}, **extra}, receipt)

        first = await _begin_next(http, scenario, "begin-first")
        assert await read() is None  # Active work has delivered nothing yet.
        await command(http, worker_key, "POST", "/api/agent/me/work/submit", submission_body(first, SHA_A), "submit-first")

        # Submitted without any verification assignment.
        found = await read()
        assert (found["review"]["state"], found["next_owner"]) == ("unassigned", "pm")
        assert found["review"] == {"state": "unassigned"}
        assert (found["submission"]["commit_sha"], found["submission"]["pull_request"]) == (SHA_A, PR_URL)
        assert (found["submission"]["actor_id"], found["submission"]["run_id"]) == (scenario.actors[0], first["run"]["id"])
        assert found["submission"]["assignment_id"] == first["assignment"]["id"]
        assert [found[key]["state"] for key in ("checks", "merge", "deployment")] == ["unknown"] * 3

        # Advice about the work is not a formal review, whatever it says.
        async with factory() as db:
            db.add(TaskEvent(task_id=task_id, actor_type="agent", actor_id=scenario.actors[1],
                             event_type="agent.advisory_review",
                             payload=json.dumps({"verdict": "pass", "reviewed_head": SHA_A})))
            await db.commit()
        assert (await read())["review"]["state"] == "unassigned"

        assignment = await assign("assign-first")
        found = await read()
        assert (found["review"]["state"], found["next_owner"]) == ("assigned", "reviewer")
        assert (found["review"]["assignment_id"], found["review"]["actor_id"], found["review"]["reviewer_name"]) == (
            assignment["id"], scenario.actors[1], "Verifier")

        await cancel(assignment, "cancel-first")
        found = await read()
        assert (found["review"], found["next_owner"]) == ({"state": "unassigned"}, "pm")

        # A provider observation moves the task on, so the assignment issued before it is superseded.
        assignment = await assign("assign-second")
        await webhook(factory, "opened", pull(SHA_A), "opened")
        found = await read()
        assert (found["review"]["state"], found["next_owner"]) == ("stale", "pm")
        assert (found["merge"]["state"], found["merge"]["head_sha"]) == ("open", SHA_A)
        await cancel(assignment, "cancel-stale")
        assignment = await assign("assign-third")
        assert (await read())["review"]["state"] == "assigned"

        # Rework takes the evidence away until the next submission.
        await verdict(assignment, SHA_A, "reject", "reject", reason="The header row is missing",
                      rework_actor_id=scenario.actors[0])
        assert await read() is None

        # Work a person marks implemented again keeps no old submission and no old review.
        async with factory() as db:
            current = await db.get(Task, task_id)
            await TaskService(db).change_status(task_id, "resolved", expected_version=current.version)
        found = await read()
        assert found["submission"] is None
        # The rework queued for the worker is not a review.
        assert (found["review"]["state"], found["merge"]["state"]) == ("unassigned", "unknown")
        async with factory() as db:
            current = await db.get(Task, task_id)
            await TaskService(db).change_status(task_id, "active", expected_version=current.version)
        async with factory() as db:
            rework = await db.scalar(select(AgentTaskAssignment).where(
                AgentTaskAssignment.task_id == task_id, AgentTaskAssignment.purpose == "execution",
                AgentTaskAssignment.state == "queued"))
            rework_id = rework.id
        async with factory() as db:  # The PM dispatches the rework for the task as it is now.
            queue_revision = (await db.get(AgentActor, scenario.actors[0])).queue_revision
        await command(http, PM_KEY, "PATCH", f"/api/agent/assignments/{rework_id}",
                      {"state": "cancelled", "expected_queue_revision": queue_revision}, "cancel-rework")
        await command(http, PM_KEY, "POST", "/api/agent/assignments",
                      {"task_id": task_id, "actor_id": scenario.actors[0], "purpose": "execution",
                       "queue_class": "rework", "expected_task_version": await version()}, "dispatch-rework")

        second = await _begin_next(http, scenario, "begin-second")
        assert await read() is None
        await command(http, worker_key, "POST", "/api/agent/me/work/submit", submission_body(second, SHA_B), "submit-second")

        # The pull request still shows the old head, so nothing is known about the new commit.
        found = await read()
        assert (found["submission"]["commit_sha"], found["submission"]["run_id"]) == (SHA_B, second["run"]["id"])
        assert (found["merge"]["state"], found["merge"]["head_sha"], found["checks"]["state"]) == (
            "head_changed", SHA_A, "unknown")
        assert (found["review"]["state"], found["next_owner"]) == ("unassigned", "pm")

        await webhook(factory, "new-head", pull(SHA_B, updated="2026-07-01T11:00:00Z"))
        assignment = await assign("assign-new-head")
        github.pull = pull(SHA_B, updated="2026-07-01T11:00:00Z")
        async with factory() as db:
            await refresh(db, link_id)
        found = await read()
        assert (found["checks"]["state"], found["checks"]["total"], found["merge"]["state"]) == ("success", 1, "open")
        assert found["checks"]["observed_at"] and found["merge"]["observed_at"]
        await cancel(assignment, "cancel-before-checks")
        assignment = await assign("assign-checked")

        # Review and CI overlap: passed checks while the review is still open.
        found = await read()
        assert (found["review"]["state"], found["checks"]["state"], found["merge"]["state"]) == (
            "assigned", "success", "open")

        # An independent pass before the merge approves the work and merges nothing.
        approved = await verdict(assignment, SHA_B, "pass", "pass")
        found = await read()
        assert (found["review"]["state"], found["review"]["approval_id"]) == ("approved", approved["merge_approval"]["id"])
        assert (found["review"]["approver_kind"], found["review"]["reviewer_name"]) == ("agent", "Verifier")
        assert (found["merge"]["state"], found["deployment"]["state"], found["next_owner"]) == ("open", "unknown", "pm")
        assert found["submission"]["run_id"] == second["run"]["id"]

        # The merge closes nothing and deploys nothing.
        merged_at = "2026-07-01T12:00:00Z"
        await webhook(factory, "merged", pull(SHA_B, updated=merged_at, merged=True))
        found = await read()
        assert (found["merge"]["state"], found["merge"]["merge_commit_sha"], found["merge"]["target_branch"]) == (
            "merged", MERGE, "main")
        assert found["merge"]["merged_at"].startswith("2026-07-01T12:00:00")
        assert (found["review"]["state"], found["deployment"]["state"], found["next_owner"]) == (
            "approved", "unknown", "reviewer")
        # A webhook reports the merge; nobody has read what ran on the merge commit.
        assert found["post_merge_checks"] == {"state": "not_read"}

        await command(http, reviewer_key, "POST", "/api/agent/me/reviews/merge-close",
                      {"assignment_id": assignment["id"], "approval_id": approved["merge_approval"]["id"]}, "close")
        found = await read()
        assert (found["review"], found["next_owner"]) == ({"state": "accepted"}, "none")
        assert (found["merge"]["state"], found["deployment"]["state"]) == ("merged", "unknown")

        # A blocked deployment is no deployment; it is shown as a failed one and leaves the closure in place.
        async with factory() as db:
            release = Release(name="Delivery release", project_id=scenario.projects[0],
                              tasks=[await db.get(Task, task_id)])
            db.add(release)
            await db.flush()
            db.add(deployment(release, MERGE, "blocked"))
            await db.commit()
            release_id = release.id
        found = await read()
        environment = found["deployment"]["environments"][0]
        assert found["deployment"]["state"] == "unknown" and "acceptance_decision" not in found["deployment"]
        assert (environment["status"], environment["acceptance_decision"], environment["release_id"],
                environment["source_revision"]) == ("failed", "blocked", release_id, MERGE)
        assert (found["review"]["state"], found["next_owner"]) == ("accepted", "none")
        assert found["last_activity_at"] == environment["deployed_at"]
        assert (await http.get(f"/api/tasks/{task_id}", headers=reader)).json()["status"] == "closed"


def deployment(release, revision, decision="accepted", *, environment="production", at=None, key=None):
    return ReleaseDeployment(
        release_id=release.id, project_id=release.project_id, deployment_key=key or secrets.token_hex(16),
        environment=environment, source_revision=revision, deployed_at=at or utc_now(), acceptance_decision=decision,
        receipt_digest=None if decision == "not_run" else "0" * 64, recorded_via="person")


async def submitted(db, task_factory, actor_factory, **delivery):
    """Implemented work with a submitted run and a linked pull request under a main-branch merge rule."""
    project = await _project(db)
    await _merge_rule(db, project.id)
    task, link = await _delivery(db, task_factory, actor_factory, project, **delivery)
    task.status = "resolved"
    await db.commit()
    return project, task, link


async def evidence_of(db, task):
    await db.refresh(task)
    return (await delivery_evidence(db, [task]))[task.id]


async def observe_by_webhook(db, delivery_id, payload):
    await _deliver_webhook(db, delivery_id, _delivery_payload("closed" if payload["state"] == "closed" else "opened",
                                                              payload))
    await db.commit()


@pytest.mark.parametrize(("payload", "merge", "owner"), [
    (pull(SHA_A), "open", "pm"),
    (pull(SHA_A, draft=True), "draft", "worker"),
    (pull(SHA_A, closed=True), "closed_unmerged", "pm"),
    (pull(SHA_B), "head_changed", "pm"),
    (pull(SHA_B, merged=True), "head_changed", "pm"),
    (pull(SHA_A, merged=True, base="release"), "wrong_target", "pm"),
    (pull(SHA_A, merged=True), "merged", "pm"),
], ids=["open", "draft", "closed-unmerged", "other-head", "merged-other-head", "other-target", "merged"])
async def test_the_merge_state_is_bound_to_the_submitted_commit_and_the_target(
    db_session, task_factory, actor_factory, payload, merge, owner,
):
    _, task, _ = await submitted(db_session, task_factory, actor_factory)
    await observe_by_webhook(db_session, "observed", payload)
    found = await evidence_of(db_session, task)
    assert (found.merge.state, found.next_owner) == (merge, owner)
    # What GitHub reported about a merge stays, also when the merged head is not the submitted commit.
    assert (found.merge.merge_commit_sha is not None) == payload["merged"]
    assert found.merge.observed_at is not None
    assert (found.checks.state, found.deployment.state, found.review.state) == ("unknown", "unknown", "unassigned")


async def test_checks_count_only_for_the_submitted_head_and_a_readable_answer(db_session, task_factory, actor_factory, github):
    _, task, link = await submitted(db_session, task_factory, actor_factory)
    github.pull = pull(SHA_A)
    github.runs = [{"status": "completed", "conclusion": "failure"}]
    await refresh(db_session, link.id)
    found = await evidence_of(db_session, task)
    assert (found.checks.state, found.checks.total, found.next_owner) == ("failure", 1, "worker")

    github.pull = pull(SHA_B, updated="2026-07-01T11:00:00Z")
    github.runs = [{"status": "completed", "conclusion": "success"}]
    await refresh(db_session, link.id)
    found = await evidence_of(db_session, task)
    assert (found.checks.state, found.merge.state) == ("unknown", "head_changed")

    github.pull = pull(SHA_A, updated="2026-07-01T12:00:00Z")
    await refresh(db_session, link.id)
    assert (await evidence_of(db_session, task)).checks.state == "success"
    # A failed latest read leaves the stored facts unconfirmed.
    github.failing = {39}
    await refresh(db_session, link.id)
    found = await evidence_of(db_session, task)
    assert (found.checks.state, found.merge.state) == ("unknown", "unknown")


async def test_link_metadata_github_never_reported_proves_nothing(db_session, task_factory, actor_factory, github):
    project = await _project(db_session)
    task, _ = await _delivery(db_session, task_factory, actor_factory, project, number=41)  # submits pull request 39
    task.status = "resolved"
    claimed = {"head_sha": SHA_A, "base_ref": "main", "checks_state": "success", "checks_sha": SHA_A, "checks_total": 3,
               "observed_at": NOW, "observation_source": "refresh"}
    link = ExternalLink(entity_type="task", entity_id=task.id, provider="github", url=PR_URL, status="open",
                        metadata_json=claimed)
    db_session.add(link)
    await db_session.commit()
    found = await evidence_of(db_session, task)
    assert (found.checks.state, found.merge.state, found.merge.head_sha) == ("unknown", "unknown", None)

    # A webhook reports the head but reads no checks, so the claimed checks still do not count.
    await observe_by_webhook(db_session, "opened", pull(SHA_A))
    found = await evidence_of(db_session, task)
    assert (found.merge.state, found.checks.state) == ("open", "unknown")
    await refresh(db_session, link.id)
    assert (await evidence_of(db_session, task)).checks.state == "success"


CLAIMED = {"checks_state": "success", "checks_total": 15, "checks_sha": SHA_A}


def typed(task_id, number=39, *, status="open", **metadata):
    """A link as its creator can write it: state, head and checks that GitHub never reported."""
    return ExternalLink(entity_type="task", entity_id=task_id, provider="github", url=f"{REPO}/pull/{number}",
                        status=status, metadata_json={"head_sha": SHA_A, "base_ref": "main", "observed_at": NOW,
                                                      "observation_source": "refresh", **metadata})


async def claimed_delivery(db, task_factory, actor_factory, github, *, others=(40,), status="open", **metadata):
    """Submitted work whose link for the submitted pull request 39 carries typed claims."""
    project = await _project(db)
    task, own = await _delivery(db, task_factory, actor_factory, project, number=41)  # submits pull request 39
    task.status = "resolved"
    claimed = typed(task.id, status=status, **{**CLAIMED, **metadata})
    links = [claimed, *(typed(task.id, number, head_sha=SHA_B) for number in others)]
    db.add_all(links)
    await db.commit()
    github.pulls = {number: FakeGitHub.payload(SHA_B, "2026-07-01T10:00:00Z", number=number)
                    for number in (41, *others)}
    return task, claimed


async def catch_up(db, task):
    await db.refresh(task)
    await GitHubReconciliationService(db).catch_up(task.id)
    await db.commit()


@pytest.mark.parametrize("answer", ["failed", "stale"])
async def test_a_link_that_a_catch_up_did_not_apply_vouches_for_nothing(
    db_session, task_factory, actor_factory, github, answer,
):
    claims = {"github_updated_at": "2099-01-01T00:00:00Z"} if answer == "stale" else {}
    task, _ = await claimed_delivery(db_session, task_factory, actor_factory, github, status="draft", **claims)
    if answer == "failed":
        github.failing = {39}
    await catch_up(db_session, task)  # The other links were read and applied.
    found = await evidence_of(db_session, task)
    assert (found.checks.state, found.checks.total, found.checks.observed_at) == ("unknown", None, None)
    assert (found.merge.state, found.merge.head_sha, found.next_owner) == ("unknown", None, "pm")

    # A webhook reports the pull request again, and clears the failed read, but reads no checks.
    await observe_by_webhook(db_session, "again", pull(SHA_A, updated="2099-01-02T00:00:00Z"))
    found = await evidence_of(db_session, task)
    assert (found.merge.state, found.merge.head_sha) == ("open", SHA_A)
    assert (found.checks.state, found.checks.total, found.checks.observed_at) == ("unknown", None, None)
    if answer == "failed":  # GitHub was never asked for the check runs of the claimed commit.
        assert not any(path.endswith(f"/{SHA_A}/check-runs") for path in github.requests)


@pytest.mark.parametrize("answer", ["failed", "stale", "no-check-runs"])
async def test_one_refresh_that_read_no_checks_leaves_typed_checks_unknown(
    db_session, task_factory, actor_factory, github, answer,
):
    claims = {"github_updated_at": "2099-01-01T00:00:00Z"} if answer == "stale" else {}
    task, link = await claimed_delivery(db_session, task_factory, actor_factory, github, others=(), **claims)
    link_id = link.id
    github.failing = {39} if answer == "failed" else set()
    github.failing_checks = answer == "no-check-runs"
    await refresh(db_session, link_id)
    assert (await evidence_of(db_session, task)).checks.state == "unknown"
    await observe_by_webhook(db_session, "again", pull(SHA_A, updated="2099-01-02T00:00:00Z"))
    found = await evidence_of(db_session, task)
    assert (found.merge.state, found.checks.state, found.checks.total) == ("open", "unknown", None)


async def test_checks_are_dated_by_the_read_that_stored_them(
    db_session, task_factory, actor_factory, github, monkeypatch,
):
    _, task, link = await submitted(db_session, task_factory, actor_factory)
    link_id, clock = link.id, []
    monkeypatch.setattr(GitHubStatusService, "_now_iso", lambda self: clock[-1])

    async def read_on(day, **answer):
        clock.append(f"2026-07-0{day}T10:00:00Z")
        github.failing = answer.get("failing", set())
        github.failing_checks = answer.get("failing_checks", False)
        github.pull = answer.get("payload", pull(SHA_A))
        await refresh(db_session, link_id)

    async def shows():
        found = await evidence_of(db_session, task)
        return found.checks.state, found.checks.observed_at and found.checks.observed_at.day

    await read_on(1)
    assert await shows() == ("success", 1)
    await read_on(2, failing={39})
    assert await shows() == ("unknown", None)
    await observe_by_webhook(db_session, "same-head", pull(SHA_A))
    assert await shows() == ("success", 1)  # Not the day GitHub failed.
    await read_on(3, payload=pull(SHA_A, updated="2026-07-01T09:00:00Z"))  # Older than what is stored.
    assert await shows() == ("success", 1)
    await read_on(4)
    assert await shows() == ("success", 4)
    await read_on(5, failing_checks=True)
    assert await shows() == ("unknown", None)
    await observe_by_webhook(db_session, "after-unread-checks", pull(SHA_A))
    assert await shows() == ("unknown", None)
    await read_on(6)
    assert await shows() == ("success", 6)


async def test_a_refresh_records_only_the_links_it_applied(db_session, task_factory, actor_factory, github):
    task, claimed = await claimed_delivery(db_session, task_factory, actor_factory, github, others=(40, 42, 43))
    ids = {pull_request_key(link.url).rsplit("#", 1)[1]: link.id
           for link in await db_session.scalars(select(ExternalLink).where(ExternalLink.entity_id == task.id))}
    github.failing = {40}
    github.pulls[42] = FakeGitHub.payload(SHA_B, "2026-07-01T10:00:00Z", number=42)
    stale = await db_session.get(ExternalLink, ids["42"])
    stale.metadata_json = {**stale.metadata_json, "github_updated_at": "2099-01-01T00:00:00Z"}
    await db_session.commit()
    task_id = task.id
    service = await GitHubStatusService.from_runtime(db_session)
    fetched = [await service.fetch_pull_request(ids[number]) for number in ("39", "40", "42", "43")]
    # Link 43 names another pull request by the time its answer is recorded.
    await ExternalLinkService(db_session).update(ids["43"], ExternalLinkUpdate(url=f"{REPO}/pull/44"))
    await service.record_fetched_pull_requests(task_id, fetched)
    events = await _events(db_session, task_id, "task_context_changed")
    details = json.loads(events[-1].payload)["details"]
    assert details["external_link_ids"] == [ids["39"], ids["40"], ids["42"]]
    assert [(entry["external_link_id"], entry["checks_sha"]) for entry in details["applied"]] == [(ids["39"], SHA_A)]
    await db_session.refresh(task)
    assert (await evidence_of(db_session, task)).checks.state == "success"

    # An applied pull request answer whose check runs could not be read names no commit as read.
    github.failing_checks = True
    await refresh(db_session, ids["39"])
    events = await _events(db_session, task_id, "task_context_changed")
    applied = json.loads(events[-1].payload)["details"]["applied"]
    assert [(entry["external_link_id"], entry["checks_sha"]) for entry in applied] == [(ids["39"], None)]


@pytest.mark.parametrize("recorded", [
    ("github_status_refresh", {"external_link_ids": "all", "outcome": "refreshed"}),
    ("github_status_refresh", {"external_link_id": "own", "outcome": "refreshed"}),
    ("github_webhook_update", {"external_link_id": "own", "delivery_id": "old", "webhook_action": "opened"}),
], ids=["catch-up", "refresh", "webhook"])
async def test_an_event_that_does_not_say_what_it_applied_proves_nothing(
    db_session, task_factory, actor_factory, github, recorded,
):
    """Events recorded by an earlier release list links without saying which answers were stored."""
    action, details = recorded
    task, claimed = await claimed_delivery(db_session, task_factory, actor_factory, github, others=())
    claimed_id = claimed.id
    values = {"all": [claimed_id], "own": claimed_id}
    details = {key: values.get(value, value) if isinstance(value, str) else value for key, value in details.items()}
    db_session.add(TaskEvent(task_id=task.id, actor_type="system", event_type="task_context_changed",
                             payload=json.dumps({"context_kind": "external_link", "action": action,
                                                 "details": details, "version": task.version})))
    await db_session.commit()
    found = await evidence_of(db_session, task)
    assert (found.merge.state, found.merge.head_sha, found.checks.state) == ("unknown", None, "unknown")

    await refresh(db_session, claimed_id)
    found = await evidence_of(db_session, task)
    assert (found.merge.state, found.checks.state, found.checks.total) == ("open", "success", 1)


async def test_typed_values_of_any_shape_read_as_unknown(db_session, task_factory, actor_factory, github):
    task, claimed = await claimed_delivery(db_session, task_factory, actor_factory, github, others=(),
                                           head_sha={"claimed": 1}, base_ref=7, checks_total="many",
                                           checks_state=["success"])
    found = await evidence_of(db_session, task)
    assert (found.merge.state, found.checks.state) == ("unknown", "unknown")
    # A webhook replaces the pull request facts; the typed check values remain and still prove nothing.
    await observe_by_webhook(db_session, "opened", pull(SHA_A))
    found = await evidence_of(db_session, task)
    assert (found.merge.state, found.checks.state) == ("open", "unknown")


async def test_a_new_link_that_takes_a_deleted_links_id_inherits_no_proof(
    db_session, task_factory, actor_factory, github,
):
    _, task, link = await submitted(db_session, task_factory, actor_factory)
    task_id, link_id = task.id, link.id
    await refresh(db_session, link_id)
    assert (await evidence_of(db_session, task)).checks.state == "success"
    await ExternalLinkService(db_session).delete_link(link_id)
    claimed = typed(task_id, **CLAIMED)
    db_session.add(claimed)
    await db_session.commit()
    assert claimed.id == link_id  # SQLite gives the highest deleted id to the next row.
    found = await evidence_of(db_session, task)
    assert (found.merge.state, found.merge.head_sha, found.checks.state, found.checks.total) == (
        "unknown", None, "unknown", None)


async def test_a_deployment_counts_only_for_the_delivered_commit_in_the_release_environment(
    db_session, task_factory, actor_factory,
):
    project, task, _ = await submitted(db_session, task_factory, actor_factory)
    release = Release(name="Delivery release", project_id=project.id, environment="production", tasks=[task])
    other = Release(name="Unrelated release", project_id=project.id)
    elsewhere = await _project(db_session)
    foreign = Release(name="Another project's release", project_id=elsewhere.id, tasks=[task])
    db_session.add_all([release, other, foreign])
    await db_session.flush()
    later = utc_now() + timedelta(hours=1)
    db_session.add_all([
        deployment(release, SHA_B, at=later),                              # another revision
        deployment(release, SHA_A, environment="staging", at=later),       # not the release's environment
        deployment(other, SHA_A, at=later),                                # the release does not hold the task
        deployment(foreign, SHA_A, at=later),                              # another project's release
    ])
    await db_session.commit()
    assert (await evidence_of(db_session, task)).deployment.state == "unknown"
    # Without an observed merge the merge commit is not the delivery either.
    db_session.add(deployment(release, MERGE, at=later))
    await db_session.commit()
    assert (await evidence_of(db_session, task)).deployment.state == "unknown"

    # Nor is the branch's head, for work that a pull request delivers.
    db_session.add(deployment(release, SHA_A, "not_run"))
    await db_session.commit()
    found = await evidence_of(db_session, task)
    assert (found.deployment.state, found.deployment.environments, found.merge.state) == ("unknown", [], "unknown")
    await observe_by_webhook(db_session, "merged", pull(SHA_A, merged=True))
    found = await evidence_of(db_session, task)
    assert (found.deployment.source_revision, found.deployment.acceptance_decision) == (MERGE, "accepted")


async def test_one_tasks_deployed_commit_does_not_deploy_another(db_session, task_factory, actor_factory):
    project, task, _ = await submitted(db_session, task_factory, actor_factory)
    second, _ = await _delivery(db_session, task_factory, actor_factory, project, submitted=SHA_B, number=40,
                                pr_url=f"{REPO}/pull/40")
    second.status = "resolved"
    await db_session.refresh(task)
    release = Release(name="Delivery release", project_id=project.id, tasks=[task, second])
    db_session.add(release)
    await db_session.flush()
    db_session.add(deployment(release, MERGE))
    await db_session.commit()
    merged = FakeGitHub.payload(SHA_B, "2026-07-01T10:00:00Z", number=40, state="closed", merged_at="2026-07-01T10:00:00Z")
    merged["base"] = {"ref": "main"}
    await observe_by_webhook(db_session, "second-merged", merged)
    for row in (task, second):
        await db_session.refresh(row)
    found = await delivery_evidence(db_session, [task, second])
    assert (found[task.id].deployment.state, found[second.id].deployment.state) == ("unknown", "deployed")


async def test_closed_work_without_recorded_acceptance_stays_unknown(db_session, task_factory, actor_factory):
    _, task, _ = await submitted(db_session, task_factory, actor_factory)
    await observe_by_webhook(db_session, "merged", pull(SHA_A, merged=True))
    await db_session.refresh(task)
    task.status = "closed"
    await db_session.commit()
    found = await evidence_of(db_session, task)
    assert (found.review.state, found.merge.state, found.next_owner) == ("unknown", "merged", "none")


async def test_a_canceled_or_superseded_approval_no_longer_counts(db_session, task_factory, actor_factory):
    _, task, _ = await submitted(db_session, task_factory, actor_factory)
    reviewer = await actor_factory(role="verifier", display_name="Independent reviewer",
                                   scopes=json.dumps(["verification:read", "verification:write"]))
    approval = await approve(db_session, task, reviewer.id, number=39)
    found = await evidence_of(db_session, task)
    assert (found.review.state, found.review.approval_id, found.review.reviewer_name) == (
        "approved", approval.id, "Independent reviewer")

    assignment = await db_session.get(AgentTaskAssignment, approval.assignment_id)
    assignment.state = "cancelled"
    await db_session.commit()
    found = await evidence_of(db_session, task)
    assert (found.review.state, found.review.approval_id, found.review.reviewer_name) == ("unassigned", None, None)

    # The approval covers the submitted commit only; a later submission is unreviewed.
    assignment.state = "queued"
    db_session.add(AgentRun(task_id=task.id, actor_id=reviewer.id, status="succeeded",
                            commit_url=f"{REPO}/commit/{SHA_B}", pr_url=PR_URL))
    await db_session.commit()
    found = await evidence_of(db_session, task)
    assert (found.review.state, found.review.approval_id, found.submission.commit_sha) == ("assigned", None, SHA_B)


async def test_a_persons_approval_names_no_agent_and_waits_for_the_pm(db_session, task_factory, actor_factory):
    _, task, _ = await submitted(db_session, task_factory, actor_factory)
    reviewer = await actor_factory(role="verifier", scopes=json.dumps(["verification:read", "verification:write"]))
    approval = await approve(db_session, task, reviewer.id, number=39)
    person = Principal(kind="human", display_name="Product owner")
    db_session.add(person)
    await db_session.flush()
    approval.approver_kind, approval.actor_id, approval.assignment_id = "person", None, None
    approval.principal_id = person.id
    await db_session.commit()
    found = await evidence_of(db_session, task)
    assert (found.review.state, found.review.approver_kind, found.review.reviewer_name, found.next_owner) == (
        "approved", "person", None, "pm")
    assert "Product owner" not in found.model_dump_json()


async def test_later_evidence_and_withdrawn_or_parent_work_carry_no_submission(db_session, task_factory, actor_factory):
    project, task, _ = await submitted(db_session, task_factory, actor_factory)
    run = await db_session.scalar(select(AgentRun).where(AgentRun.task_id == task.id))
    await db_session.refresh(task)

    def record(revision, candidate):
        return TaskProgressRecord(task_id=task.id, original_task_id=task.id, task_version=task.version,
                                  brief_revision=task.brief_revision, artifact_revision=revision,
                                  payload={"candidate": candidate})

    task.artifact_revision = 1
    db_session.add(record(1, {"run_id": run.id}))
    await db_session.commit()
    assert (await evidence_of(db_session, task)).submission.run_id == run.id
    # A person records newer evidence; the run no longer delivers what would be reviewed.
    task.artifact_revision = 2
    db_session.add(record(2, None))
    await db_session.commit()
    found = await evidence_of(db_session, task)
    assert (found.artifact_revision, found.submission, found.merge.state) == (2, None, "unknown")

    async def filled():
        response = TaskService(db_session).task_to_response(await TaskService(db_session).get_by_id(task.id))
        await annotate(db_session, [response])
        return response.delivery_evidence

    assert await filled() is not None
    task.canceled_at = utc_now()
    await db_session.commit()
    assert await filled() is None
    task.canceled_at, task.is_summary = None, True
    await db_session.commit()
    assert await filled() is None


async def test_one_tasks_review_and_pull_request_never_attach_to_another(db_session, task_factory, actor_factory):
    project, task, link = await submitted(db_session, task_factory, actor_factory)
    reviewer = await actor_factory(role="verifier", display_name="Independent reviewer",
                                   scopes=json.dumps(["verification:read", "verification:write"]))
    # The second task links the same pull request and submitted the same commit.
    twin, _ = await _delivery(db_session, task_factory, actor_factory, project)
    # The third names the reviewed pull request only as a typed external key on a link to another one.
    other, mislabelled = await _delivery(db_session, task_factory, actor_factory, project, number=40)
    mislabelled.external_key = "example/project#39"
    for row in (twin, other):
        row.status = "resolved"
    await db_session.refresh(task)
    db_session.add(AgentTaskAssignment(task_id=task.id, actor_id=reviewer.id, purpose="verification", state="queued",
                                       task_version=task.version))
    await db_session.commit()
    await observe_by_webhook(db_session, "merged", pull(SHA_A, merged=True))
    for row in (task, twin, other):
        await db_session.refresh(row)
    found = await delivery_evidence(db_session, [task, twin, other])
    assert found[task.id].review.reviewer_name == "Independent reviewer"
    assert found[twin.id].review.model_dump(exclude={"state"}, exclude_none=True) == {}
    assert found[twin.id].review.state == "unassigned"
    assert found[twin.id].submission.run_id != found[task.id].submission.run_id
    assert found[other.id].merge.state == "unknown" and found[other.id].review.state == "unassigned"


async def test_an_actor_that_may_no_longer_verify_makes_the_review_stale(db_session, task_factory, actor_factory):
    _, task, _ = await submitted(db_session, task_factory, actor_factory)
    reviewer = await actor_factory(role="verifier", scopes=json.dumps(["verification:read", "verification:write"]))
    await db_session.refresh(task)
    db_session.add(AgentTaskAssignment(task_id=task.id, actor_id=reviewer.id, purpose="verification", state="accepted",
                                       task_version=task.version))
    await db_session.commit()
    assert (await evidence_of(db_session, task)).review.state == "assigned"
    reviewer.enabled = False
    await db_session.commit()
    found = await evidence_of(db_session, task)
    assert (found.review.state, found.next_owner) == ("stale", "pm")


@pytest.mark.parametrize("transport", ["rest", "mcp"])
@pytest.mark.parametrize("harness", [None, "codex"])
async def test_equivalent_submissions_from_either_adapter_read_alike(delivery_store, monkeypatch, transport, harness):
    factory, scenario, _ = delivery_store
    ids, _ = await team(factory, scenario)
    async with _client() as http:
        receipt = await _begin_next(http, scenario, "begin")
    if harness:
        async with factory() as db:
            run = await db.get(AgentRun, receipt["run"]["id"])
            run.harness_kind, run.harness_session_id = harness, "session-1"
            await db.commit()
    async with agent_api(transport, factory, monkeypatch) as call:
        ok, sent = await call(scenario.actor_keys[0], "agent_submit_my_work", "POST", "/api/agent/me/work/submit",
                              body=submission_body(receipt, SHA_A), receipt="submit")
        assert ok, sent
        ok, read = await call(PM_KEY, "agent_get_task_detail", "GET", f"/api/tasks/{ids['work']}/detail",
                              arguments={"task_id": ids["work"]})
        assert ok, read
    async with _client() as http:
        found = await shown(http, {"X-Agent-API-Key": PM_KEY}, scenario.iterations[0], ids["work"])
    assert read["task"]["delivery_evidence"] == found  # The adapter's own detail read says the same.
    submission = found.pop("submission")
    assert submission.pop("submitted_at") == found.pop("last_activity_at")
    assert submission == {"actor_id": scenario.actors[0], "assignment_id": receipt["assignment"]["id"],
                          "run_id": receipt["run"]["id"], "commit_sha": SHA_A, "pull_request": PR_URL}
    assert found == {
        "artifact_revision": 1, "review": {"state": "unassigned"}, "checks": {"state": "unknown"},
        "merge": {"state": "unknown"}, "deployment": {"state": "unknown"}, "next_owner": "pm",
    }


async def test_only_readers_of_the_project_see_the_evidence(managed_store):
    factory, scenario, tokens, principal_ids = managed_store
    task_id, iteration_id = scenario.tasks["resolved"], scenario.iterations[0]
    async with factory() as db:
        task = await db.get(Task, task_id)
        db.add(AgentRun(task_id=task_id, actor_id=scenario.actors[0], status="succeeded", ended_at=utc_now(),
                        commit_url=f"{REPO}/commit/{SHA_A}", pr_url=PR_URL))
        verifier = await db.get(AgentActor, scenario.actors[1])
        verifier.scopes = json.dumps(["verification:read", "verification:write"])
        db.add(AgentTaskAssignment(task_id=task_id, actor_id=scenario.actors[1], purpose="verification",
                                   state="queued", task_version=task.version))
        owner = Principal(kind="human", display_name="Owner")
        outsider = await db.scalar(select(ProjectMembership).where(ProjectMembership.principal_id == principal_ids[1]))
        assert outsider.project_id == scenario.projects[1]
        db.add(owner)
        db.add(ExternalLink(entity_type="task", entity_id=task_id, provider="github", url=PR_URL))
        release = Release(name="Delivery release", project_id=scenario.projects[0], tasks=[task])
        db.add(release)
        await db.flush()
        db.add(deployment(release, MERGE))
        await db.commit()
    await webhook(factory, "merged", pull(SHA_A, merged=True))

    async def seen(connection, headers=None):
        found = await shown(connection, headers or {}, iteration_id, task_id)
        # Every reader of the project reads the same facts, those from events and releases included.
        assert found["review"]["reviewer_name"] == "Verifier" and found["submission"]["pull_request"] == PR_URL
        assert (found["merge"]["state"], found["deployment"]["state"]) == ("merged", "deployed")

    async def refused(connection, headers=None):
        for path in (f"/api/tasks/{task_id}", f"/api/tasks/{task_id}/detail", f"/api/iterations/{iteration_id}/tasks"):
            response = await connection.get(path, headers=headers or {})
            assert response.status_code in {401, 403, 404}, response.text
            assert "Verifier" not in response.text and PR_URL not in response.text

    async with session_client(tokens[0]) as member:
        await seen(member)
    async with session_client(tokens[1]) as other_project:
        await refused(other_project)
    async with session_client() as anonymous:
        await refused(anonymous)
    async with session_client() as operator:
        await seen(operator, {"X-Admin-API-Key": "managed-operator-fixture"})
    grant = await pair_managed(tokens[0], "csrf-0")
    async with session_client() as observer:
        await seen(observer, {"Authorization": "Bearer " + grant["access_token"]})
    async with session_client() as agent:
        await seen(agent, {"X-Agent-API-Key": scenario.actor_keys[0]})
        # The other agent has no membership in this project.
        await refused(agent, {"X-Agent-API-Key": scenario.actor_keys[1]})
    async with factory() as db:
        db.add(WorkspaceMembership(principal_id=principal_ids[1], role="owner"))
        await db.commit()
    async with session_client(tokens[1]) as workspace_owner:
        await seen(workspace_owner)


async def test_an_agent_without_task_read_access_gets_no_evidence_from_a_write_response(
    db_session, task_factory, actor_factory,
):
    project, task, _ = await submitted(db_session, task_factory, actor_factory)
    await db_session.refresh(task)

    async def filled(**authority):
        db_session.info["authority"] = Authority(None, "agent", projects={project.id: "executor"}, **authority)
        try:
            service = TaskService(db_session)
            response = service.task_to_response(await service.get_by_id(task.id))
            await annotate(db_session, [response])
            return response.delivery_evidence
        finally:
            db_session.info.pop("authority")

    assert await filled(scopes=frozenset({"work:execute"})) is None
    assert await filled(scopes=frozenset({"tasks:read"})) is not None


@databases
async def test_list_reads_use_a_constant_number_of_queries(
    db_session, db_session_factory, task_factory, actor_factory, monkeypatch,
):
    from app import database

    db = db_session
    project = await _project(db)
    await _merge_rule(db, project.id)
    reviewer = await actor_factory(role="verifier", scopes=json.dumps(["verification:read", "verification:write"]))
    project_id, reviewer_id = project.id, reviewer.id
    iteration_id, tasks = None, []

    async def add(count):
        nonlocal iteration_id
        for _ in range(count):
            await db.refresh(project)
            await db.refresh(reviewer)
            task, link = await _delivery(db, task_factory, actor_factory, project,
                                         pr_url=f"{REPO}/pull/{1000 + len(tasks)}", number=1000 + len(tasks))
            iteration_id = iteration_id or task.iteration_id
            task.iteration_id, task.status = iteration_id, "resolved"
            await db.commit()
            await db.refresh(task)
            link.status, link.metadata_json = "open", {**link.metadata_json, "head_sha": SHA_A, "base_ref": "main"}
            await db.refresh(task)
            release = Release(name=f"Release {len(tasks)}", project_id=project_id, tasks=[task])
            assignment = AgentTaskAssignment(task_id=task.id, actor_id=reviewer_id, purpose="verification",
                                             state="queued", task_version=task.version)
            db.add_all([release, assignment])
            await db.flush()
            db.add(deployment(release, MERGE))
            await db.commit()
            number = 1000 + len(tasks)
            await approve(db, task, reviewer_id, number=number)  # Waiting for the delivery merge.
            merged = FakeGitHub.payload(SHA_A, "2026-07-01T10:00:00Z", number=number, state="closed",
                                        merged_at="2026-07-01T10:00:00Z")
            merged["base"] = {"ref": "main"}
            await observe_by_webhook(db, f"merged-{number}", merged)
            # What a catch-up stored about the merge commit, so that the statement which reads it has work.
            db.add(TaskEvent(task_id=task.id, actor_type="github", event_type="delivery.stages_recorded", payload=json.dumps({
                "origin": "github", "post_merge": [{"pull_request": f"example/project#{number}", "merge_commit": MERGE,
                                                     "state": "success", "counts": {"success": 1}, "read_at": NOW}]})))
            await db.commit()
            tasks.append(task)

    monkeypatch.setattr(database, "async_session_maker", db_session_factory)
    engine = db_session_factory.kw["bind"].sync_engine
    statements = []

    def record(connection, cursor, statement, *args):
        statements.append(statement)

    async def measure():
        for task in tasks:
            await db.refresh(task)
        statements.clear()
        event.listen(engine, "before_cursor_execute", record)
        try:
            found = await delivery_evidence(db, tasks)
            projection = len(statements)
            await db.rollback()
            statements.clear()
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost") as browser:
                response = await browser.get(f"/api/iterations/{iteration_id}/tasks")
        finally:
            event.remove(engine, "before_cursor_execute", record)
        assert response.status_code == 200, response.text
        rows = [row for row in flatten(response.json()) if row.get("delivery_evidence")]
        assert len(rows) == len(found) == len(tasks)
        assert {row["delivery_evidence"]["deployment"]["state"] for row in rows} == {"deployed"}
        assert {row["delivery_evidence"]["review"]["state"] for row in rows} == {"approved"}
        assert all(row["accepted_awaiting_merge"] for row in rows)
        return projection, len(statements)

    await add(2)
    small = await measure()
    await add(10)
    large = await measure()
    print(f"queries (projection, list request) for 2 and 12 tasks: {small} {large}")
    assert small == large
