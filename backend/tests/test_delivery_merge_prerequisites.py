"""A delivery prerequisite can require accepted code merged on a named branch; the hold names who acts next."""

import json

import httpx
import pytest
from sqlalchemy import select
from sqlalchemy.orm.attributes import set_committed_value

from app.authority import Authority, AuthorityError
from app.commands import command_transaction
from app.models.agent import AgentActor, AgentRun, AgentTaskAssignment, TaskEvent
from app.models.external_link import ExternalLink
from app.models.identity import Principal
from app.models.release import Release
from app.models.task import Task
from app.models.task_brief import TaskProgressRecord, TaskReviewRecord
from app.schemas.external_link import ExternalLinkUpdate
from app.schemas.request_source import RequestSourceCreate, RequestSourceLinkCreateRequest
from app.schemas.task_brief import BriefWrite, TaskBrief
from app.services.delivery_dependency_service import DeliveryDependencyService
from app.services.external_link_service import ExternalLinkService, ExternalLinkValidationError
from app.services.github_reconciliation_service import GitHubReconciliationService
from app.services.github_status_service import GitHubStatusService
from app.services.release_service import ReleaseService
from app.services.request_source_service import RequestSourceService
from app.services.task_brief_service import TaskBriefService
from app.services.task_context_revision_service import reserve_task_context_revision
from app.services.task_review_projection import current_verdict
from app.services.task_service import TaskService
from app.utils.github_links import parse_github_url
from app.utils.time import utc_now
from tests.test_delivery_dependencies import pair
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_github_reconciliation import _deliver_webhook, github  # noqa: F401

REPO = "https://github.com/example/project"
MERGE = "c" * 40


async def observe(db, task, number, *, status, base="main", merge=True):
    link = await ExternalLinkService(db).create_task_github_link(task.id, f"{REPO}/pull/{number}", commit=False)
    link.status = status
    link.metadata_json = {**link.metadata_json, "base_ref": base, "merge_commit_sha": MERGE if merge else None,
                          "observed_at": "2026-11-24T10:00:00Z"}
    await db.commit()
    return link


async def accept(db, task):
    reviewer = Principal(kind="human", display_name="Independent reviewer")
    db.add(reviewer)
    await db.flush()
    from tests.test_acceptance_attribution import historical_acceptance
    await historical_acceptance(db, task, reviewer.id)


async def hold(db, task_id):
    (item,) = await DeliveryDependencyService(db).projection(task_id)
    return item


async def test_implemented_prerequisite_with_open_pull_request_holds_with_reviewer(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first, second = await pair(db, scenario)
        first.status = "resolved"
        await db.commit()
        await observe(db, first, 41, status="open", merge=False)
        await DeliveryDependencyService(db).add(second.id, "task", first.id, second.version, "refs/heads/main")
        item = await hold(db, second.id)
        assert item["target_branch"] == "main" and not item["ready"]
        assert item["reason"] == "prerequisite_acceptance_required"
        assert item["merge"]["state"] == "open_pull_request"
        assert item["hold"]["case"] == "open_pull_request" and item["hold"]["next_owner"] == "reviewer"
        assert "main" in item["hold"]["next_action"]
        assert [h["id"] for h in await DeliveryDependencyService(db).holds(second.id)] == [item["id"]]


async def test_accepted_prerequisite_absent_from_target_holds_with_pm(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first, second = await pair(db, scenario)
        link = await observe(db, first, 42, status=None, merge=False)
        await accept(db, first)
        service = DeliveryDependencyService(db)
        await service.add(second.id, "task", first.id, second.version, "main")
        item = await hold(db, second.id)
        assert item["reason"] == "prerequisite_merge_not_observed" and item["merge"]["state"] == "not_observed"
        assert item["hold"]["next_owner"] == "pm" and "catch-up" in item["hold"]["next_action"]
        link.status = "open"
        await db.commit()
        item = await hold(db, second.id)
        assert item["hold"]["case"] == "open_pull_request" and item["hold"]["next_owner"] == "pm"
        link.status = "merged"
        link.metadata_json = {**link.metadata_json, "base_ref": "release", "merge_commit_sha": MERGE}
        await db.commit()
        item = await hold(db, second.id)
        assert item["merge"]["state"] == "merged_on_other_branch" and not item["ready"]


async def test_verified_merge_on_target_releases_the_hold_and_ordinary_edges_are_unchanged(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first, second = await pair(db, scenario)
        await observe(db, first, 43, status="merged", base="main")
        await accept(db, first)
        service = DeliveryDependencyService(db)
        await service.add(second.id, "task", first.id, second.version, "main")
        item = await hold(db, second.id)
        assert item["ready"] and item["hold"] is None and item["merge"]["verified"]
        assert await service.holds(second.id) == []
        # Retargeting an existing edge to another branch holds again; no target keeps the plain Accepted gate.
        await db.refresh(second)
        await service.add(second.id, "task", first.id, second.version, "release")
        assert not (await hold(db, second.id))["ready"]
        await db.refresh(second)
        await service.add(second.id, "task", first.id, second.version, None)
        item = await hold(db, second.id)
        assert item["ready"] and item["target_branch"] is None and item["merge"] is None


async def test_merge_without_acceptance_never_releases_and_branch_is_validated(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first, second = await pair(db, scenario)
        await observe(db, first, 44, status="merged", base="main")
        service = DeliveryDependencyService(db)
        with pytest.raises(ValueError, match="branch"):
            await service.add(second.id, "task", first.id, second.version, "bad branch")
        with pytest.raises(ValueError, match="only to a task"):
            await service.add(second.id, "milestone", 1, second.version, "main")
        await service.add(second.id, "task", first.id, second.version, "main")
        item = await hold(db, second.id)
        assert not item["ready"] and item["reason"] == "prerequisite_acceptance_required"
        assert item["hold"]["next_owner"] == "worker" and item["merge"]["verified"]
        assert not await service.ready(second.id)


async def test_pipeline_shows_the_hold_on_the_waiting_task(delivery_store):
    from app.services.agent_service import AgentService

    factory, scenario, _ = delivery_store
    async with factory() as db:
        first, second = await pair(db, scenario)
        await accept(db, first)
        await DeliveryDependencyService(db).add(second.id, "task", first.id, second.version, "main")
        pipeline = await AgentService(db).get_pipeline()
        shown = [task for tasks in pipeline.values() for task in tasks if task.id == second.id]
        assert len(shown) == 1
        (entry,) = shown[0].delivery_holds
        assert entry["hold"]["next_owner"] == "pm" and entry["reason"] == "prerequisite_merge_not_observed"
        assert not [task for task in pipeline["start_ready"] if task.id == second.id]


async def test_merged_pull_request_without_a_recorded_base_branch_asks_for_catch_up(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first, second = await pair(db, scenario)
        link = await observe(db, first, 43, status="merged", base=None)
        await accept(db, first)
        await DeliveryDependencyService(db).add(second.id, "task", first.id, second.version, "main")
        item = await hold(db, second.id)
        assert item["merge"]["state"] == "merge_branch_unknown" and not item["ready"]
        assert item["hold"]["case"] == "merge_branch_unknown" and item["hold"]["next_owner"] == "pm"
        assert "catch-up" in item["hold"]["next_action"] and "other than" not in item["hold"]["next_action"]
        link.metadata_json = {**link.metadata_json, "base_ref": "main"}
        await db.commit()
        assert (await hold(db, second.id))["ready"]


async def test_merged_without_a_merge_commit_on_the_target_is_not_confirmed(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first, second = await pair(db, scenario)
        await observe(db, first, 45, status="merged", merge=False)
        await accept(db, first)
        await DeliveryDependencyService(db).add(second.id, "task", first.id, second.version, "main")
        item = await hold(db, second.id)
        assert item["merge"]["state"] == "merge_branch_unknown" and not item["ready"]
        assert item["hold"]["next_owner"] == "pm" and "catch-up" in item["hold"]["next_action"]
        assert "other than" not in item["hold"]["next_action"]


async def test_canceled_prerequisite_is_replaced_by_the_pm(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first, second = await pair(db, scenario)
        await observe(db, first, 46, status="merged")
        await accept(db, first)
        first.canceled_at = utc_now()
        await db.commit()
        await DeliveryDependencyService(db).add(second.id, "task", first.id, second.version, "main")
        item = await hold(db, second.id)
        assert item["hold"]["next_owner"] == "pm" and "replacement" in item["hold"]["next_action"]


async def test_closed_prerequisite_with_stale_acceptance_is_reopened_by_the_pm(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first, second = await pair(db, scenario)
        await observe(db, first, 44, status="merged")
        await accept(db, first)
        first.version += 1
        await db.commit()
        await DeliveryDependencyService(db).add(second.id, "task", first.id, second.version, "main")
        item = await hold(db, second.id)
        assert item["reason"] == "prerequisite_acceptance_required" and item["hold"]["case"] == "not_accepted"
        assert item["hold"]["next_owner"] == "pm" and "Reopen" in item["hold"]["next_action"]
        await follow_reopen(db, first.id, item["hold"])


@pytest.mark.parametrize("branch", [None, "main"])
async def test_the_reopen_step_for_stale_acceptance_names_the_task_command(delivery_store, branch):
    """PUT /tasks/{id}/status cannot leave closed; the hold names the reopen command, which works as given."""
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first, second = await pair(db, scenario)
        await accept(db, first)
        first.version += 1
        await db.commit()
        await DeliveryDependencyService(db).add(second.id, "task", first.id, second.version, branch)
        item = await hold(db, second.id)
        assert not item["ready"] and item["reason"] == "prerequisite_acceptance_required"
        step = item["hold"]
        assert step["case"] == "not_accepted" and step["next_owner"] == "pm"
        assert f"POST /api/tasks/{first.id}/commands" in step["next_action"] and "'reopen'" in step["next_action"]
        assert step["command"]["rest"] == f"POST /api/tasks/{first.id}/commands"
        assert step["command"]["mcp"] == "agent_apply_task_command"
        assert step["command"]["mcp_arguments"] == {"task_id": first.id, "payload": step["command"]["payload"]}
        await follow_reopen(db, first.id, step)


async def follow_reopen(db, task_id, step):
    from app.schemas.task_domain import TaskActionRequest
    from app.services.task_domain_service import TaskDomainService
    payload = step["command"]["payload"]
    assert payload["action"] == "reopen" and payload["expected_version"] == (await db.get(Task, task_id)).version
    reopened = await TaskDomainService(db).command(task_id, TaskActionRequest.model_validate(payload))
    await db.commit()
    assert reopened.status == "active" and reopened.accepted_version is None


async def unlinked_accepted_submission(db, scenario, pr_url, linked=()):
    """A closed task accepted on a submitted commit whose pull request was never linked."""
    first, second = await pair(db, scenario)
    for url in linked:
        await ExternalLinkService(db).create_task_github_link(first.id, url, commit=False)
    actor = AgentActor(name=f"worker-{first.id}", display_name="Worker", api_key_hash=f"hash-{first.id}")
    db.add(actor)
    await db.flush()
    db.add(AgentRun(task_id=first.id, actor_id=actor.id, status="succeeded",
                    commit_url=f"{REPO}/commit/{SUBMITTED}", pr_url=pr_url))
    await db.commit()
    await accept(db, first)
    await DeliveryDependencyService(db).add(second.id, "task", first.id, second.version, "main")
    return first.id, second.id


@pytest.mark.parametrize("submitted_pr", [True, False], ids=["names_pull_request", "commit_only"])
@pytest.mark.parametrize("edit_only", [False, True], ids=["local", "edit_only_agent"])
async def test_linking_the_accepted_pull_request_after_closure_keeps_acceptance(
        delivery_store, github, submitted_pr, edit_only):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first_id, second_id = await unlinked_accepted_submission(db, scenario, f"{REPO}/pull/39" if submitted_pr else None)
        first = await db.get(Task, first_id)
        accepted_version, project_id = first.version, first.project_id
    async with factory() as db:
        if edit_only:
            edit_only_agent(db, project_id)
        await ExternalLinkService(db).create_task_github_link(first_id, f"{REPO}/pull/39")
    async with factory() as db:
        first = await db.get(Task, first_id)
        assert first.version == accepted_version + 1 and first.accepted_version == first.version
        (event,) = await preserved_events(db, first_id)
        payload = json.loads(event.payload)
        assert (payload["previous_version"], payload["current_version"], payload["action"]) == (
            accepted_version, first.version, "create")
        assert "linked" in payload["reason"]
        item = await hold(db, second_id)
        # The link alone is no merge evidence: the dependent waits for catch-up, not for acceptance.
        assert item["reason"] == "prerequisite_merge_not_observed" and item["hold"]["next_owner"] == "pm"
        await record_merge(db, "catch_up", github, first_id, SUBMITTED)
    async with factory() as db:
        first = await db.get(Task, first_id)
        assert first.accepted_version == first.version and len(await preserved_events(db, first_id)) == 2
        item = await hold(db, second_id)
        assert item["ready"] and item["hold"] is None and item["merge"]["state"] == "merged_on_target"
        assert (await GitHubReconciliationService(db).view(first_id))["accepted"]


async def test_a_linked_pull_request_with_other_code_makes_acceptance_stale_when_observed(delivery_store, github):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first_id, second_id = await unlinked_accepted_submission(db, scenario, None)
        await ExternalLinkService(db).create_task_github_link(first_id, f"{REPO}/pull/39")
        await record_merge(db, "catch_up", github, first_id, PUSHED_AFTER_ACCEPTANCE)
    async with factory() as db:
        first = await db.get(Task, first_id)
        assert first.accepted_version == first.version - 1 and len(await preserved_events(db, first_id)) == 1
        item = await hold(db, second_id)
        assert not item["ready"] and item["hold"]["case"] == "not_accepted" and item["hold"]["command"]


@pytest.mark.parametrize("case", ["no_submission", "commit_only_with_another_link", "other_pull_request",
                                  "commit_only_other_repository"])
async def test_linking_a_pull_request_the_accepted_evidence_does_not_name_makes_acceptance_stale(delivery_store, case):
    factory, scenario, _ = delivery_store
    linked_url = ("https://github.com/example/elsewhere/pull/39" if case == "commit_only_other_repository"
                  else f"{REPO}/pull/39")
    async with factory() as db:
        if case == "no_submission":
            first, second = await pair(db, scenario)
            await accept(db, first)
            await DeliveryDependencyService(db).add(second.id, "task", first.id, second.version, "main")
            first_id, second_id = first.id, second.id
        else:
            first_id, second_id = await unlinked_accepted_submission(
                db, scenario, f"{REPO}/pull/38" if case == "other_pull_request" else None,
                linked=[f"{REPO}/pull/38"] if case == "commit_only_with_another_link" else ())
        await ExternalLinkService(db).create_task_github_link(first_id, linked_url)
    async with factory() as db:
        first = await db.get(Task, first_id)
        assert first.accepted_version != first.version and await preserved_events(db, first_id) == []
        assert (await hold(db, second_id))["hold"]["case"] == "not_accepted"
        if case == "commit_only_other_repository":
            # A commit-only submission pairs with the only link solely in its own repository.
            (pull,) = (await GitHubReconciliationService(db).view(first_id))["pull_requests"]
            assert pull["submitted_sha"] is None and pull["submissions"] == []


async def test_a_commit_only_submission_pairs_with_the_only_pull_request_of_its_repository(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first_id, _ = await unlinked_accepted_submission(db, scenario, None)
        await ExternalLinkService(db).create_task_github_link(first_id, f"{REPO}/pull/39")
        (pull,) = (await GitHubReconciliationService(db).view(first_id))["pull_requests"]
        assert pull["submitted_sha"] == SUBMITTED


@pytest.mark.parametrize("status", ["resolved", "canceled"])
async def test_a_resolved_or_canceled_prerequisite_hold_names_its_owner_without_a_reopen_command(delivery_store, status):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first, second = await pair(db, scenario)
        if status == "resolved":
            first.status = "resolved"
        else:
            await accept(db, first)
            first.canceled_at = utc_now()
        await db.commit()
        await DeliveryDependencyService(db).add(second.id, "task", first.id, second.version, "main")
        step = (await hold(db, second.id))["hold"]
        assert "command" not in step
        if status == "resolved":
            assert step["next_owner"] == "reviewer" and "Review and accept" in step["next_action"]
        else:
            assert step["next_owner"] == "pm" and "replacement" in step["next_action"]


SUBMITTED = "a" * 40
PUSHED_AFTER_ACCEPTANCE = "b" * 40


async def accepted_with_pull_request(db, scenario):
    """An accepted, closed prerequisite whose run submitted a commit for its one pull request."""
    first, second = await pair(db, scenario)
    await ExternalLinkService(db).create_task_github_link(first.id, f"{REPO}/pull/39", commit=False)
    actor = AgentActor(name=f"worker-{first.id}", display_name="Worker", api_key_hash=f"hash-{first.id}")
    db.add(actor)
    await db.flush()
    db.add(AgentRun(task_id=first.id, actor_id=actor.id, status="succeeded",
                    commit_url=f"{REPO}/commit/{SUBMITTED}", pr_url=f"{REPO}/pull/39"))
    await db.commit()
    await accept(db, first)
    await DeliveryDependencyService(db).add(second.id, "task", first.id, second.version, "main")
    return first.id, second.id


async def record_merge(db, observer, github, task_id, head):
    github.pull = github.payload(head, "2026-11-24T12:00:00Z", state="closed", merged_at="2026-11-24T12:00:00Z")
    if observer == "catch_up":
        await GitHubReconciliationService(db).catch_up(task_id)
        return
    response = await _deliver_webhook(db, "merge-1", {
        "action": "closed", "pull_request": github.pull, "repository": {"full_name": "example/project"},
        "sender": {"login": "octo"}})
    assert response.matched and response.ignored_reason is None


async def preserved_events(db, task_id):
    return (await db.scalars(select(TaskEvent).where(
        TaskEvent.task_id == task_id, TaskEvent.event_type == "acceptance_preserved_after_observation"))).all()


async def test_url_only_second_pull_request_makes_an_unscoped_submission_ambiguous(delivery_store, github):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        task, _ = await pair(db, scenario)
        await observe(db, task, 39, status="open", merge=False)
        legacy = await observe(db, task, 40, status="open", merge=False)
        legacy.external_key, legacy.metadata_json = None, {}
        db.add(AgentRun(task_id=task.id, actor_id=scenario.actors[0], status="succeeded",
                        commit_url=f"{REPO}/commit/{SUBMITTED}"))
        await db.commit()
        await accept(db, task)
        task_id, accepted = task.id, task.accepted_version
        await record_merge(db, "webhook", github, task_id, SUBMITTED)
    async with factory() as db:
        task = await db.get(Task, task_id)
        assert task.version > accepted and task.accepted_version == accepted
        assert await preserved_events(db, task_id) == []
        pulls = (await GitHubReconciliationService(db).view(task_id))["pull_requests"]
        assert [(pull["state"], pull["submitted_sha"]) for pull in pulls] == [("merged", None), ("open", None)]


@pytest.mark.parametrize("observer", ["catch_up", "webhook"])
async def test_an_observed_merge_keeps_acceptance_and_releases_the_dependent(delivery_store, github, observer):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first_id, second_id = await accepted_with_pull_request(db, scenario)
        accepted_version = (await db.get(Task, first_id)).version
        await record_merge(db, observer, github, first_id, SUBMITTED)
    async with factory() as db:
        first = await db.get(Task, first_id)
        assert first.version > accepted_version and first.accepted_version == first.version
        (event,) = await preserved_events(db, first_id)
        payload = json.loads(event.payload)
        assert (payload["previous_version"], payload["current_version"]) == (accepted_version, first.version)
        assert payload["action"] == ("github_status_refresh" if observer == "catch_up" else "github_webhook_update")
        item = await hold(db, second_id)
        assert item["merge"]["state"] == "merged_on_target" and item["merge"]["verified"]
        assert item["ready"] and item["hold"] is None
        assert (await GitHubReconciliationService(db).view(first_id))["accepted"]


@pytest.mark.parametrize("observer", ["catch_up", "webhook"])
async def test_a_head_pushed_after_acceptance_makes_acceptance_stale(delivery_store, github, observer):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first_id, second_id = await accepted_with_pull_request(db, scenario)
        await record_merge(db, observer, github, first_id, PUSHED_AFTER_ACCEPTANCE)
    async with factory() as db:
        first = await db.get(Task, first_id)
        assert first.accepted_version != first.version and await preserved_events(db, first_id) == []
        item = await hold(db, second_id)
        assert item["merge"]["verified"] and not item["ready"] and item["hold"]["case"] == "not_accepted"
        pull = (await GitHubReconciliationService(db).view(first_id))["pull_requests"][0]
        assert "head_differs_from_submission" in pull["differences"]


@pytest.mark.parametrize(("observer", "assigned"), [("catch_up", True), ("webhook", True), ("refresh", True), ("refresh", False)])
@pytest.mark.parametrize("observed", [SUBMITTED, PUSHED_AFTER_ACCEPTANCE, None])
async def test_first_observation_of_the_reviewed_candidate(delivery_store, github, observer, assigned, observed):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        task, _ = await pair(db, scenario)
        link = await ExternalLinkService(db).create_task_github_link(task.id, f"{REPO}/pull/39")
        assert link.metadata_json.get("head_sha") is None
        actor_id = scenario.actors[0]
        reviewer = Principal(kind="agent" if assigned else "human", display_name="Reviewer",
                             agent_actor_id=actor_id if assigned else None)
        db.add(reviewer)
        await db.flush()
        reviewed_version = task.version
        task.version += 1
        task.status, task.accepted_at = "closed", utc_now()
        task.accepted_version, task.accepted_by_principal_id = task.version, reviewer.id
        candidate = {"task_id": task.id, "task_version": reviewed_version, "brief_revision": task.brief_revision,
                     "artifact_revision": task.artifact_revision, "pr_url": link.url, "commit_url": f"{REPO}/commit/{SUBMITTED}"}
        if assigned:
            db.add(AgentTaskAssignment(task_id=task.id, purpose="verification", actor_id=actor_id, state="fulfilled",
                                       task_version=task.version, review_selection={"candidate": candidate}))
        else:
            task.artifact_revision = 1
            task.progress = {"artifacts": [candidate["commit_url"], link.url], "artifact_revision": 1,
                             "brief_revision": task.brief_revision}
            db.add(TaskProgressRecord(task_id=task.id, original_task_id=task.id, task_version=reviewed_version,
                brief_revision=task.brief_revision, artifact_revision=task.artifact_revision, payload=task.progress))
        review = TaskReviewRecord(task_id=task.id, original_task_id=task.id, principal_id=reviewer.id,
            task_version=task.version, reviewed_task_version=reviewed_version, brief_revision=task.brief_revision,
            artifact_revision=task.artifact_revision, verdict="accept", reason="Inspected the submitted commit", evidence="")
        release = Release(name="Manual delivery", project_id=task.project_id, tasks=[task])
        db.add_all([review, release])
        await db.commit()
        task_id, version, artifact_revision = task.id, task.version, task.artifact_revision
        review_id = review.id
        assert (await ReleaseService(db).get_by_id(release.id)).accepted_tasks == 1
        release_id = release.id
        if observer == "refresh":
            github.pull = github.payload(observed, "2026-11-24T12:00:00Z")
            status = await GitHubStatusService.from_runtime(db)
            await status.refresh_pull_request_status(link.id)
        else:
            await record_merge(db, observer, github, task_id, observed)
    async with factory() as db:
        updated = await db.get(Task, task_id)
        assert (updated.version, updated.artifact_revision) == (version + 1, artifact_revision)
        counts = await ReleaseService(db).get_by_id(release_id)
        assert (counts.accepted_tasks, counts.acceptance_unknown_tasks) == ((1, 0) if observed == SUBMITTED else (0, 1))
        verdict = await current_verdict(db, task_id, updated.version)
        assert (verdict.id if verdict else None) == (review_id if observed == SUBMITTED else None)
        history = await db.get(TaskReviewRecord, review_id)
        assert (history.reviewed_task_version, history.task_version) == (reviewed_version, version)
        assert bool(await preserved_events(db, task_id)) == (observed == SUBMITTED)


async def test_first_observation_without_a_reviewed_commit_does_not_keep_acceptance(delivery_store, github):
    """With no submitted commit and no recorded head, nothing shows the observed code was reviewed."""
    factory, scenario, _ = delivery_store
    async with factory() as db:
        task, _ = await pair(db, scenario)
        link = await ExternalLinkService(db).create_task_github_link(task.id, f"{REPO}/pull/39")
        assert link.metadata_json.get("head_sha") is None
        reviewer = Principal(kind="human", display_name="Reviewer")
        db.add(reviewer)
        await db.flush()
        reviewed_version = task.version
        task.version += 1
        task.status, task.accepted_at = "closed", utc_now()
        task.accepted_version, task.accepted_by_principal_id = task.version, reviewer.id
        db.add(TaskReviewRecord(task_id=task.id, original_task_id=task.id, principal_id=reviewer.id,
            task_version=task.version, reviewed_task_version=reviewed_version, brief_revision=task.brief_revision,
            artifact_revision=task.artifact_revision, verdict="accept", reason="Inspected the result", evidence=""))
        await db.commit()
        task_id, version = task.id, task.version
        github.pull = github.payload(SUBMITTED, "2026-11-24T12:00:00Z")
        await (await GitHubStatusService.from_runtime(db)).refresh_pull_request_status(link.id)
    async with factory() as db:
        updated = await db.get(Task, task_id)
        assert updated.version == version + 1 and updated.accepted_version == version
        assert await preserved_events(db, task_id) == []
        assert not (await GitHubReconciliationService(db).view(task_id))["accepted"]


@pytest.mark.parametrize("matches", [True, False], ids=["submitted", "cached"])
@pytest.mark.parametrize("legacy_link,mixed_progress", [(False, False), (True, False), (False, True), (True, True)])
async def test_assigned_review_checks_secondary_merge_against_its_submission(
    delivery_store, github, matches, legacy_link, mixed_progress,
):
    factory, scenario, _ = delivery_store
    secondary_head = "d" * 40
    merged_head = secondary_head if matches else PUSHED_AFTER_ACCEPTANCE
    async with factory() as db:
        task, dependent = await pair(db, scenario)
        primary = await observe(db, task, 39, status="open", merge=False)
        secondary = await observe(db, task, 40, status="open", merge=False)
        if legacy_link:
            secondary.external_key = None
        secondary.metadata_json = {**secondary.metadata_json, "head_sha": PUSHED_AFTER_ACCEPTANCE}
        worker_id, reviewer_id = scenario.actors
        db.add(AgentRun(task_id=task.id, actor_id=worker_id, status="succeeded",
                        commit_url=f"{REPO}/commit/{secondary_head}", pr_url=secondary.url))
        reviewer = Principal(kind="agent", display_name="Verifier", agent_actor_id=reviewer_id)
        db.add(reviewer)
        await db.flush()
        reviewed_version = task.version
        task.artifact_revision = 1
        candidate = {"task_id": task.id, "task_version": reviewed_version, "brief_revision": task.brief_revision,
                     "artifact_revision": task.artifact_revision, "pr_url": primary.url,
                     "commit_url": f"{REPO}/commit/{SUBMITTED}"}
        task.version += 1
        task.status, task.accepted_at = "closed", utc_now()
        task.accepted_version, task.accepted_by_principal_id = task.version, reviewer.id
        artifacts = [primary.url, candidate["commit_url"]]
        if mixed_progress:
            artifacts.extend([secondary.url, f"{REPO}/commit/{secondary_head}"])
        db.add_all([
            TaskProgressRecord(task_id=task.id, original_task_id=task.id, task_version=reviewed_version,
                               brief_revision=task.brief_revision, artifact_revision=task.artifact_revision,
                               payload={"artifacts": artifacts}),
            AgentTaskAssignment(task_id=task.id, actor_id=reviewer_id, purpose="verification", state="fulfilled",
                                task_version=task.version, review_selection={"candidate": candidate}),
            TaskReviewRecord(task_id=task.id, original_task_id=task.id, principal_id=reviewer.id, verdict="accept",
                             reason="Reviewed primary pull request", evidence="", reviewed_task_version=reviewed_version,
                             task_version=task.version, brief_revision=task.brief_revision,
                             artifact_revision=task.artifact_revision),
        ])
        await db.commit()
        await DeliveryDependencyService(db).add(dependent.id, "task", task.id, dependent.version, "main")
        accepted_version, dependent_id = task.accepted_version, dependent.id
        merged_at = "2026-11-24T12:00:00Z"
        github.pulls = {39: github.payload(SUBMITTED, merged_at),
                        40: github.payload(merged_head, merged_at, number=40, state="closed", merged_at=merged_at)}
        view = await GitHubReconciliationService(db).catch_up(task.id)
        reviewed, merged = view["pull_requests"]
        assert (reviewed["state"], reviewed["observed_head_sha"]) == ("open", SUBMITTED)
        assert merged["state"] == "merged"
        assert (merged["submitted_sha"], merged["observed_head_sha"]) == (secondary_head, merged_head)
        item = await hold(db, dependent_id)
        assert item["merge"]["verified"] and item["merge"]["state"] == "merged_on_target"
        assert view["accepted"] == matches and item["ready"] == matches
        if matches:
            assert item["hold"] is None
        else:
            assert item["hold"]["case"] == "not_accepted"
        await db.refresh(task)
        assert task.version == accepted_version + 1
        assert task.accepted_version == (task.version if matches else accepted_version)
        assert len(await preserved_events(db, task.id)) == int(matches)


@pytest.mark.parametrize("change", ["github_link", "request_source"])
async def test_other_context_changes_still_make_acceptance_stale(delivery_store, change):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first_id, second_id = await accepted_with_pull_request(db, scenario)
        if change == "github_link":
            await ExternalLinkService(db).create_task_github_link(first_id, f"{REPO}/pull/40", commit=False)
        else:
            await RequestSourceService(db).create_link(RequestSourceLinkCreateRequest(
                target_type="task", target_id=first_id,
                request_source=RequestSourceCreate(title="Customer request", source_type="customer")), commit=False)
        await db.commit()
    async with factory() as db:
        first = await db.get(Task, first_id)
        assert first.accepted_version != first.version and await preserved_events(db, first_id) == []
        assert (await hold(db, second_id))["hold"]["case"] == "not_accepted"


async def test_a_brief_change_still_makes_acceptance_stale(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first_id, second_id = await accepted_with_pull_request(db, scenario)
        first = await db.get(Task, first_id)
        await TaskBriefService(db).write(first_id, BriefWrite(expected_version=first.version,
                                                               brief=TaskBrief(goal="A different goal")))
    async with factory() as db:
        first = await db.get(Task, first_id)
        assert first.accepted_version != first.version and await preserved_events(db, first_id) == []
        assert not (await hold(db, second_id))["ready"]


@pytest.mark.parametrize("observer", ["catch_up", "webhook"])
async def test_an_observation_without_a_head_makes_acceptance_stale(delivery_store, github, observer):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first_id, second_id = await accepted_with_pull_request(db, scenario)
        await record_merge(db, observer, github, first_id, None)
    async with factory() as db:
        first = await db.get(Task, first_id)
        assert first.accepted_version != first.version and await preserved_events(db, first_id) == []
        assert (await hold(db, second_id))["hold"]["case"] == "not_accepted"


async def test_a_recorded_provider_error_keeps_acceptance(delivery_store, github, monkeypatch):
    async def unavailable(self, owner, repo, number):
        raise httpx.ConnectError("GitHub unavailable")

    monkeypatch.setattr(GitHubStatusService, "_fetch_pull_request", unavailable)
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first_id, _ = await accepted_with_pull_request(db, scenario)
        accepted_version = (await db.get(Task, first_id)).version
        view = await GitHubReconciliationService(db).catch_up(first_id)
        assert view["pull_requests"][0]["observation_error"] == "GitHub request failed"
    async with factory() as db:
        first = await db.get(Task, first_id)
        assert first.version > accepted_version and first.accepted_version == first.version
        (event,) = await preserved_events(db, first_id)
        assert json.loads(event.payload)["details"]["outcome"] == "provider_error"


def before_task_lock(monkeypatch, waiting_session, other_write):
    """Commit a second session after target discovery and before the waiting command locks."""
    lock = TaskService._lock_task_scope
    pending = True

    async def interleave(service, task_id, **kwargs):
        nonlocal pending
        if service.db is waiting_session and pending:
            pending = False
            await other_write()
        return await lock(service, task_id, **kwargs)

    monkeypatch.setattr(TaskService, "_lock_task_scope", interleave)


@pytest.mark.parametrize("observer", ["webhook", "stale_webhook", "refresh", "failed_refresh", "catch_up"])
async def test_provider_observation_rechecks_retargeted_link(delivery_store, github, monkeypatch, observer):
    factory, scenario, _ = delivery_store
    async with factory() as setup:
        task_id, _ = await accepted_with_pull_request(setup, scenario)
        link_id = await setup.scalar(select(ExternalLink.id).where(ExternalLink.entity_id == task_id,
                                    ExternalLink.entity_type == "task", ExternalLink.url == f"{REPO}/pull/39"))
        if observer == "stale_webhook":
            link = await setup.get(ExternalLink, link_id)
            link.metadata_json = {**link.metadata_json, "github_updated_at": "2026-07-02T10:00:00Z"}
            await setup.commit()
    replacement = parse_github_url(f"{REPO}/pull/40")
    async with factory() as db, factory() as editor:
        async def retarget():
            await ExternalLinkService(editor).update(link_id, ExternalLinkUpdate(url=replacement.url,
                external_key=replacement.external_key, title=replacement.title, metadata_json=replacement.metadata_json))

        version = await db.scalar(select(Task.version).where(Task.id == task_id))
        if observer in {"webhook", "stale_webhook"}:
            # Link edits and webhook discovery share the planning lock. Let the edit win.
            await retarget()
            response = await _deliver_webhook(db, "original-pr", {
                "action": "synchronize", "pull_request": github.pull, "repository": {"full_name": "example/project"}})
            assert not response.matched and response.ignored_reason == "no_matching_external_link"
        else:
            before_task_lock(monkeypatch, db, retarget)
            if observer == "failed_refresh":
                github.failing.add(39)
            if observer == "catch_up":
                view = await GitHubReconciliationService(db).catch_up(task_id)
                pull, = view["pull_requests"]
                assert pull["url"] == replacement.url and pull["state"] == "unobserved"
            else:
                with pytest.raises(ExternalLinkValidationError, match="changed during refresh"):
                    service = await GitHubStatusService.from_runtime(db)
                    await service.refresh_pull_request_status(link_id)
    async with factory() as db:
        link = await db.get(ExternalLink, link_id)
        assert (link.url, link.title, link.status) == (replacement.url, replacement.title, None)
        assert link.metadata_json == replacement.metadata_json
        task = await db.get(Task, task_id)
        assert task.version == version + 1 and task.accepted_version == version
        assert await preserved_events(db, task_id) == []
        assert await db.scalar(select(TaskEvent.id).where(TaskEvent.idempotency_key == "original-pr")) is None


@pytest.mark.parametrize("head", [SUBMITTED, PUSHED_AFTER_ACCEPTANCE])
async def test_failed_refresh_preserves_overlapping_webhook_metadata(delivery_store, github, monkeypatch, head):
    factory, scenario, _ = delivery_store
    async with factory() as setup:
        task_id, _ = await accepted_with_pull_request(setup, scenario)
        link_id = await setup.scalar(select(ExternalLink.id).where(ExternalLink.entity_id == task_id,
                                    ExternalLink.entity_type == "task", ExternalLink.url == f"{REPO}/pull/39"))
        version = (await setup.get(Task, task_id)).version
    async with factory() as db, factory() as webhook:
        observed = {}

        async def deliver():
            await record_merge(webhook, "webhook", github, task_id, head)
            observed.update((await webhook.get(ExternalLink, link_id)).metadata_json)

        github.failing.add(39)
        before_task_lock(monkeypatch, db, deliver)
        service = await GitHubStatusService.from_runtime(db)
        await service.refresh_pull_request_status(link_id)
    async with factory() as db:
        link = await db.get(ExternalLink, link_id)
        assert observed["head_sha"] == head and observed["observation_source"] == "webhook"
        metadata = dict(link.metadata_json)
        assert metadata.pop("status_refreshed_at")
        assert metadata.pop("status_refresh_error") == "GitHub returned 500"
        assert metadata.pop("status_refresh_error_code") == "server_error"
        assert metadata == observed and link.status == "merged"
        task = await db.get(Task, task_id)
        assert task.version == version + 2
        assert task.accepted_version == (task.version if head == SUBMITTED else version)
        receipts = await preserved_events(db, task_id)
        assert len(receipts) == (2 if head == SUBMITTED else 0)


def edit_only_agent(db, project_id):
    """A PM agent that may edit planning but holds no work:execute scope."""
    db.info["authority"] = Authority(None, "agent", projects={project_id: "manager"}, actor_role="pm",
                                     source="mcp", scopes=frozenset({"planning:read", "planning:write"}))


async def preserve(db, task_id):
    return await reserve_task_context_revision(db, task_id, context_kind="external_link",
                                               action="github_status_refresh", preserve_acceptance=True)


async def test_an_edit_only_agent_carries_acceptance_only_through_a_preserving_observation(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first_id, _ = await accepted_with_pull_request(db, scenario)
        project_id = (await db.get(Task, first_id)).project_id
    async with factory() as db:
        edit_only_agent(db, project_id)
        async with command_transaction(db):
            version = await preserve(db, first_id)
    async with factory() as db:
        first = await db.get(Task, first_id)
        assert first.version == version and first.accepted_version == version
        assert len(await preserved_events(db, first_id)) == 1


async def test_an_edit_only_agent_cannot_refresh_a_stale_acceptance_by_hand(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first_id, _ = await accepted_with_pull_request(db, scenario)
        first = await db.get(Task, first_id)
        first.version += 1
        await db.commit()
        project_id = first.project_id
    async with factory() as db:
        edit_only_agent(db, project_id)
        first = await db.get(Task, first_id)
        first.accepted_version = first.version
        with pytest.raises(AuthorityError):
            await db.flush()
        await db.rollback()


@pytest.mark.parametrize("offset", [5, None, -2], ids=["ahead", "cleared", "behind"])
async def test_a_preserving_observation_grants_no_other_acceptance_value(delivery_store, offset):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first_id, _ = await accepted_with_pull_request(db, scenario)
        project_id = (await db.get(Task, first_id)).project_id
    async with factory() as db:
        edit_only_agent(db, project_id)
        with pytest.raises(AuthorityError):
            async with command_transaction(db):
                version = await preserve(db, first_id)
                first = await db.get(Task, first_id)
                first.accepted_version = None if offset is None else version + offset
                await db.flush()
    async with factory() as db:
        first = await db.get(Task, first_id)
        assert first.accepted_version == first.version and await preserved_events(db, first_id) == []


async def test_a_preserving_observation_authorizes_one_flush(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first_id, _ = await accepted_with_pull_request(db, scenario)
        first = await db.get(Task, first_id)
        project_id, previous = first.project_id, first.accepted_version
    async with factory() as db:
        edit_only_agent(db, project_id)
        with pytest.raises(AuthorityError):
            async with command_transaction(db):
                version = await preserve(db, first_id)
                await db.flush()
                first = await db.get(Task, first_id)
                assert first.accepted_version == version
                # Replay the same move: the grant was consumed by the first flush.
                set_committed_value(first, "accepted_version", previous)
                first.accepted_version = version
                await db.flush()


async def test_undoing_a_preserved_acceptance_leaves_it_stale(delivery_store):
    """version - 1 is the acceptance before the reservation: no grant is used and acceptance is stale."""
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first_id, _ = await accepted_with_pull_request(db, scenario)
        project_id = (await db.get(Task, first_id)).project_id
    async with factory() as db:
        edit_only_agent(db, project_id)
        async with command_transaction(db):
            version = await preserve(db, first_id)
            first = await db.get(Task, first_id)
            first.accepted_version = version - 1
            assert ("observation_acceptance_preservations" in db.info
                    and db.info["observation_acceptance_preservations"] == {(first_id, version): version - 1})
    async with factory() as db:
        first = await db.get(Task, first_id)
        assert first.version == version and first.accepted_version == version - 1


async def test_a_preserving_observation_grants_nothing_from_another_previous_acceptance(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        first_id, _ = await accepted_with_pull_request(db, scenario)
        first = await db.get(Task, first_id)
        project_id, previous = first.project_id, first.accepted_version
    async with factory() as db:
        edit_only_agent(db, project_id)
        with pytest.raises(AuthorityError):
            async with command_transaction(db):
                version = await preserve(db, first_id)
                first = await db.get(Task, first_id)
                # The row carries an acceptance other than the one current before the reservation.
                set_committed_value(first, "accepted_version", previous - 1)
                first.accepted_version = version
                await db.flush()
