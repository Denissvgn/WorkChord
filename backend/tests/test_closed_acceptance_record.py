"""Closing records acceptance, and an acceptance given for closed work can still be recorded."""

import json

import pytest
from sqlalchemy import select, update

from app.models.agent import TaskEvent
from app.models.github import GitHubStatusAutomationRule
from app.models.identity import CommandAudit, ProjectMembership, WorkspaceAuthorityState, WorkspaceMembership
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.release import Release
from app.models.task import Task
from app.models.task_brief import TaskReviewRecord
from app.services.github_status_automation_service import RULE_CANNOT_CLOSE_MESSAGE, GitHubStatusAutomationService
from app.services.language_service import backend_error_message
from app.services.task_status_service import CLOSE_NEEDS_REVIEW_MESSAGE
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_managed_authority import client, managed_store  # noqa: F401


REASON = "Reviewed and merged before the close"
EVIDENCE = "Pull request reviewed by a second person; every criterion checked against the merged head"


def person(managed_store, index, **headers):
    _, _, tokens, _ = managed_store
    return client(tokens[index], **{"X-CSRF-Token": f"csrf-{index}", "Origin": "https://test", **headers})


async def closed_without_acceptance(managed_store, *, reviewer_role="reviewer"):
    """A task closed the old way (no acceptance) in a release, and the second person as the project's reviewer."""
    factory, scenario, _, principal_ids = managed_store
    project_id = scenario.projects[0]
    async with factory() as db:
        closed = Task(title="Closed without acceptance", status="closed", project_id=project_id,
                      iteration_id=scenario.iterations[0], effort_days=1, effort_hours=8)
        open_work = Task(title="Still in review", status="resolved", project_id=project_id,
                         iteration_id=scenario.iterations[0], effort_days=1, effort_hours=8)
        db.add_all([closed, open_work])
        if reviewer_role:
            db.add(ProjectMembership(principal_id=principal_ids[1], project_id=project_id, role=reviewer_role))
        await db.flush()
        release = Release(name="Shipped delivery", project_id=project_id, tasks=[closed])
        db.add(release)
        await db.commit()
        return closed.id, open_work.id, release.id


async def body_for(factory, task_id, **changes):
    async with factory() as db:
        task = await db.get(Task, task_id)
        return {"expected_version": task.version, "brief_revision": task.brief_revision,
                "artifact_revision": task.artifact_revision, "verdict": "accept",
                "reason": REASON, "evidence": EVIDENCE, **changes}


async def test_recording_acceptance_on_closed_work_counts_it_everywhere(managed_store):
    factory, scenario, _, principal_ids = managed_store
    task_id, _, release_id = await closed_without_acceptance(managed_store)
    body = await body_for(factory, task_id)
    async with person(managed_store, 1, **{"X-Correlation-ID": "record-closed-acceptance"}) as reviewer:
        before = (await reviewer.get(f"/api/tasks/{task_id}")).json()
        assert (before["is_accepted"], before["acceptance_unknown"]) == (False, True)
        counts = (await reviewer.get(f"/api/releases/{release_id}")).json()
        assert (counts["accepted_tasks"], counts["acceptance_unknown_tasks"]) == (0, 1)

        recorded = await reviewer.post(f"/api/tasks/{task_id}/acceptance", json=body)
        assert recorded.status_code == 200, recorded.text
        task = recorded.json()
        assert (task["status"], task["is_accepted"], task["acceptance_unknown"]) == ("closed", True, False)
        assert task["version"] == body["expected_version"] + 1

        counts = (await reviewer.get(f"/api/releases/{release_id}")).json()
        assert (counts["implemented_tasks"], counts["accepted_tasks"], counts["acceptance_unknown_tasks"]) == (1, 1, 0)
        matches = (await reviewer.get("/api/tasks/metric-matches", params={"release_id": release_id, "metric": "accepted"})).json()
        assert [item["id"] for item in matches["items"]] == [task_id]
        metrics = (await reviewer.get("/api/tasks/delivery-metrics", params={"project_id": scenario.projects[0]})).json()
        assert metrics["acceptance_events"] >= 1
        current = (await reviewer.get(f"/api/tasks/{task_id}/reviews/current")).json()["review"]
        assert (current["verdict"], current["kind"], current["principal_id"]) == ("accept", "review", principal_ids[1])
        assert (current["reason"], current["evidence"]) == (REASON, EVIDENCE)
        assert current["reviewed_task_version"] == body["expected_version"]

        again = await reviewer.post(f"/api/tasks/{task_id}/acceptance", json=await body_for(factory, task_id))
        assert again.status_code == 409, again.text
        assert again.json()["detail"]["code"] == "acceptance_already_recorded"

    async with factory() as db:
        stored = await db.get(Task, task_id)
        assert (stored.status, stored.accepted_by_principal_id, stored.accepted_version) == ("closed", principal_ids[1], stored.version)
        event = await db.scalar(select(TaskEvent).where(TaskEvent.task_id == task_id, TaskEvent.event_type == "closed_acceptance_recorded"))
        payload = json.loads(event.payload)
        assert (payload["principal_id"], payload["evidence"], payload["reason"], payload["kind"]) == (principal_ids[1], EVIDENCE, REASON, "review")
        audits = (await db.scalars(select(CommandAudit).where(CommandAudit.correlation_id == "record-closed-acceptance"))).all()
        assert any(row.action == "tasks:review" and row.details["entity_id"] == task_id for row in audits)
        assert all(row.principal_id == principal_ids[1] and row.reason == REASON for row in audits)
        assert len((await db.scalars(select(TaskReviewRecord).where(TaskReviewRecord.original_task_id == task_id))).all()) == 1


async def test_recording_acceptance_is_refused_without_evidence_open_work_or_authority(managed_store):
    factory, scenario, _, _ = managed_store
    task_id, open_id, _ = await closed_without_acceptance(managed_store)
    path = f"/api/tasks/{task_id}/acceptance"
    body = await body_for(factory, task_id)
    async with person(managed_store, 1) as reviewer:
        for payload in ({**body, "evidence": "  "}, {key: value for key, value in body.items() if key != "evidence"},
                        {**body, "reason": ""}, {**body, "verdict": "reject"}):
            refused = await reviewer.post(path, json=payload)
            assert refused.status_code == 422, refused.text
        stale = await reviewer.post(path, json={**body, "artifact_revision": body["artifact_revision"] + 1})
        assert stale.status_code == 422, stale.text
        not_closed = await reviewer.post(f"/api/tasks/{open_id}/acceptance", json=await body_for(factory, open_id))
        assert not_closed.status_code == 422, not_closed.text
        assert "/review" in not_closed.text
    # The first person edits this project but may not review it.
    async with person(managed_store, 0) as editor:
        refused = await editor.post(path, json=body)
        assert refused.status_code == 403, refused.text
    async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as operator_key:
        refused = await operator_key.post(path, json=body)
        assert refused.status_code == 403, refused.text
        assert refused.json()["detail"]["code"] == "accountable_review_required"
    async with factory() as db:
        task = await db.get(Task, task_id)
        assert (task.version, task.accepted_at, task.status) == (body["expected_version"], None, "closed")
        assert (await db.get(Task, open_id)).status == "resolved"
        assert await db.scalar(select(TaskReviewRecord.id).where(TaskReviewRecord.original_task_id.in_([task_id, open_id]))) is None
        assert await db.scalar(select(TaskEvent.id).where(TaskEvent.event_type == "closed_acceptance_recorded")) is None


async def test_reviewer_who_did_the_work_cannot_record_its_acceptance(managed_store):
    factory, _, _, principal_ids = managed_store
    task_id, _, _ = await closed_without_acceptance(managed_store)
    async with factory() as db:
        await db.execute(update(Task).where(Task.id == task_id).values(executed_by_principal_id=principal_ids[1]))
        await db.commit()
    async with person(managed_store, 1) as reviewer:
        refused = await reviewer.post(f"/api/tasks/{task_id}/acceptance", json=await body_for(factory, task_id))
        assert refused.status_code == 403, refused.text
        assert refused.json()["detail"]["code"] == "independent_review_required"


async def test_under_the_publisher_policy_only_an_owner_records_it_as_an_override(managed_store):
    factory, scenario, _, principal_ids = managed_store
    task_id, _, release_id = await closed_without_acceptance(managed_store)
    async with factory() as db:
        await db.execute(update(Project).where(Project.id == scenario.projects[0]).values(require_different_review_publisher=True))
        db.add(WorkspaceMembership(principal_id=principal_ids[0], role="owner"))
        await db.commit()
    async with person(managed_store, 1) as reviewer:
        refused = await reviewer.post(f"/api/tasks/{task_id}/acceptance", json=await body_for(factory, task_id))
        assert refused.status_code == 403, refused.text
        assert refused.json()["detail"]["code"] == "owner_acceptance_required"
    async with person(managed_store, 0) as owner:
        recorded = await owner.post(f"/api/tasks/{task_id}/acceptance", json=await body_for(factory, task_id))
        assert recorded.status_code == 200, recorded.text
        assert recorded.json()["is_accepted"] is True
        current = (await owner.get(f"/api/tasks/{task_id}/reviews/current")).json()["review"]
        assert (current["kind"], current["principal_id"]) == ("owner_override", principal_ids[0])
        # An owner override is the task's acceptance, never an independent release verdict.
        counts = (await owner.get(f"/api/releases/{release_id}")).json()
        assert (counts["accepted_tasks"], counts["acceptance_unknown_tasks"]) == (0, 1)


async def test_status_route_refuses_a_plain_close_and_closes_as_a_review_with_evidence(managed_store):
    factory, _, _, principal_ids = managed_store
    _, open_id, _ = await closed_without_acceptance(managed_store)
    async with person(managed_store, 1) as reviewer:
        version = (await body_for(factory, open_id))["expected_version"]
        plain = await reviewer.put(f"/api/tasks/{open_id}/status", json={"status": "closed", "expected_version": version})
        assert plain.status_code == 400, plain.text
        assert plain.json()["detail"] == CLOSE_NEEDS_REVIEW_MESSAGE and "/review" in plain.json()["detail"]

        body = await body_for(factory, open_id)
        partial = await reviewer.put(f"/api/tasks/{open_id}/status", json={"status": "closed", "expected_version": version,
                                                                            "evidence": EVIDENCE, "reason": REASON})
        assert partial.status_code == 422, partial.text
        async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as operator_key:
            not_closing = await operator_key.put(f"/api/tasks/{open_id}/status", json={"status": "active", "expected_version": version,
                "brief_revision": body["brief_revision"], "artifact_revision": body["artifact_revision"], "evidence": EVIDENCE, "reason": REASON})
            assert not_closing.status_code == 422, not_closing.text

        closed = await reviewer.put(f"/api/tasks/{open_id}/status", json={"status": "closed", "expected_version": version,
            "brief_revision": body["brief_revision"], "artifact_revision": body["artifact_revision"], "evidence": EVIDENCE, "reason": REASON})
        assert closed.status_code == 200, closed.text
        task = closed.json()["task"]
        assert (task["status"], task["is_accepted"], task["acceptance_unknown"]) == ("closed", True, False)
        current = (await reviewer.get(f"/api/tasks/{open_id}/reviews/current")).json()["review"]
        assert (current["verdict"], current["kind"], current["principal_id"], current["evidence"]) == ("accept", "review", principal_ids[1], EVIDENCE)


def test_the_refusal_names_the_review_route_in_russian():
    translated = backend_error_message(CLOSE_NEEDS_REVIEW_MESSAGE, "ru")
    assert translated != CLOSE_NEEDS_REVIEW_MESSAGE and "POST /api/tasks/{task_id}/review" in translated


async def test_an_operator_key_records_it_with_an_accountable_override(managed_store):
    factory, _, _, _ = managed_store
    task_id, _, release_id = await closed_without_acceptance(managed_store)
    async with factory() as db:
        operator_id = (await db.get(WorkspaceAuthorityState, 1)).operator_principal_id
    headers = {"X-Admin-API-Key": "managed-operator-fixture", "X-Review-Override": "true",
               "X-Command-Reason": "Owner asked to record the given acceptance", "X-Correlation-ID": "operator-closed-acceptance"}
    async with client(**headers) as operator_key:
        recorded = await operator_key.post(f"/api/tasks/{task_id}/acceptance", json=await body_for(factory, task_id))
        assert recorded.status_code == 200, recorded.text
        assert (recorded.json()["is_accepted"], recorded.json()["acceptance_unknown"]) == (True, False)
        current = (await operator_key.get(f"/api/tasks/{task_id}/reviews/current")).json()["review"]
        assert (current["kind"], current["principal_id"], current["evidence"]) == ("owner_override", operator_id, EVIDENCE)
        # An operator key is not an independent reviewer, so the release still waits for one.
        counts = (await operator_key.get(f"/api/releases/{release_id}")).json()
        assert (counts["accepted_tasks"], counts["acceptance_unknown_tasks"]) == (0, 1)
    async with factory() as db:
        audits = (await db.scalars(select(CommandAudit).where(CommandAudit.correlation_id == "operator-closed-acceptance"))).all()
        assert audits and all(row.principal_id == operator_id and row.details["review_override"] for row in audits)


@pytest.mark.parametrize("path", ["batch-update", "bulk-operations"])
async def test_batch_and_bulk_status_changes_refuse_a_plain_close(managed_store, path):
    factory, scenario, _, _ = managed_store
    _, open_id, _ = await closed_without_acceptance(managed_store)
    async with factory() as db:
        version = (await db.get(Task, open_id)).version
        revision = (await db.get(Iteration, scenario.iterations[0])).revision
    async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as operator_key:
        if path == "batch-update":
            refused = await operator_key.post(f"/api/iterations/{scenario.iterations[0]}/tasks/batch-update", json={
                "expected_revision": revision,
                "tasks": [{"task_id": open_id, "expected_version": version, "update": {"status": "closed"}}]})
        else:
            refused = await operator_key.post("/api/tasks/bulk-operations", json={
                "task_ids": [open_id], "action": "change_status", "payload": {"status": "closed"},
                "dry_run": False, "expected_versions": {str(open_id): version}})
        assert refused.status_code == 400, refused.text
        assert "/review" in refused.text
    async with factory() as db:
        task = await db.get(Task, open_id)
        assert (task.status, task.accepted_at) == ("resolved", None)


async def test_a_stored_rule_targeting_closed_loads_and_reports_why_it_cannot_apply(managed_store):
    factory, _, _, _ = managed_store
    _, open_id, _ = await closed_without_acceptance(managed_store)
    async with factory() as db:
        rule = GitHubStatusAutomationRule(name="Close on PR close", enabled=True, github_event_type="github_pr_closed",
                                          from_status="resolved", target_status="closed", sort_order=1)
        db.add(rule)
        await db.commit()
    rules_path = "/api/" + "github/status-automation-rules"
    async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as operator_key:
        listed = (await operator_key.get(rules_path)).json()
        assert next(item for item in listed if item["id"] == rule.id)["target_status"] == "closed"
        created = await operator_key.post(rules_path, json={
            "name": "Another closing rule", "github_event_type": "github_pr_closed", "target_status": "closed"})
        assert created.status_code == 400 and "target_status" in created.text, created.text
        changed = await operator_key.put(f"{rules_path}/{rule.id}", json={"target_status": "closed"})
        assert changed.status_code == 400 and "target_status" in changed.text, changed.text
        # The stored rule can still be edited in other ways, such as being switched off and on.
        for enabled in (False, True):
            toggled = await operator_key.put(f"{rules_path}/{rule.id}", json={"enabled": enabled})
            assert toggled.status_code == 200 and toggled.json()["target_status"] == "closed", toggled.text
    async with factory() as db:
        results = await GitHubStatusAutomationService(db).apply_rules(
            task_id=open_id, github_event_type="github_pr_closed", delivery_id="closing-rule", context={})
        result, = [item for item in results if item.rule_id == rule.id]
        assert (result.outcome, result.error) == ("failed", RULE_CANNOT_CLOSE_MESSAGE)
    async with factory() as db:
        assert (await db.get(Task, open_id)).status == "resolved"
        failure = await db.scalar(select(TaskEvent).where(TaskEvent.task_id == open_id,
                                                          TaskEvent.event_type == "github_status_automation_failed"))
        assert failure is not None and "A GitHub rule cannot close work" in failure.payload
    assert backend_error_message(RULE_CANNOT_CLOSE_MESSAGE, "ru") != RULE_CANNOT_CLOSE_MESSAGE
