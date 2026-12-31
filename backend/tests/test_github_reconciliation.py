"""A task's submitted commit is reconciled with its linked pull request as GitHub shows it now."""

import hashlib
import hmac
import json
from types import SimpleNamespace

import httpx
import pytest
from fastapi import HTTPException
from sqlalchemy import select
from starlette.requests import Request

from app.authority import Authority, AuthorityError
from app.config import get_settings
from app.models.agent import AgentRun, AgentTaskAssignment, TaskEvent
from app.models.external_link import ExternalLink
from app.models.task import Task
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.release import Release
from app.models.task_replacement import TaskReplacement
from app.query_limits import MAX_BOUNDED_LIST_ITEMS
from app.routers.github import receive_github_webhook
from app.schemas.external_link import ExternalLinkUpdate, TaskExternalLinkCreate
from app.services.external_link_service import ExternalLinkService
from app.services.github_reconciliation_service import GitHubReconciliationService, MAX_CATCH_UP_LINKS
from app.services.github_status_automation_service import GitHubStatusAutomationService
from app.services.github_status_service import GitHubStatusService
from app.services.github_webhook_service import GitHubWebhookService
from app.services.task_service import TaskService
from app.schemas.github import GitHubStatusAutomationRuleCreate
from app.utils.github_links import pull_request_key
from app.utils.time import utc_now
from tests.test_delivery_scenarios import delivery_store  # noqa: F401

REPO = "https://github.com/example/project"
SHA_A = "a" * 40
SHA_B = "b" * 40
MERGE = "c" * 40
PR_URL = f"{REPO}/pull/39"


class FakeGitHub:
    """A mutable pull request behind a mock transport; records every request."""

    def __init__(self):
        self.pull = self.payload(SHA_A, "2026-07-01T10:00:00Z")
        self.runs = [{"status": "completed", "conclusion": "success"}]
        self.requests = []
        # Pull request number -> payload; a number not listed here gets ``pull``.
        self.pulls = {}
        # Pull request numbers GitHub answers with a server error.
        self.failing = set()
        # Whether reading the check runs of a commit answers a server error.
        self.failing_checks = False

    @staticmethod
    def payload(head, updated, *, number=39, state="open", merged_at=None, draft=False):
        merged = merged_at is not None
        return {
            "number": number, "title": "Add export", "state": state, "draft": draft, "merged": merged,
            "merged_at": merged_at, "closed_at": merged_at, "updated_at": updated,
            "merge_commit_sha": MERGE, "head": {"sha": head, "ref": "feature"}, "base": {"ref": "main"},
        }

    def transport(self):
        def respond(request):
            self.requests.append(request.url.path)
            if request.url.path.endswith("/check-runs"):
                if self.failing_checks:
                    return httpx.Response(500, json={})
                return httpx.Response(200, json={"total_count": len(self.runs), "check_runs": self.runs})
            number = request.url.path.rsplit("/", 1)[-1]
            if number.isdigit() and int(number) in self.failing:
                return httpx.Response(500, json={})
            return httpx.Response(200, json=self.pulls.get(int(number), self.pull) if number.isdigit() else self.pull)

        return httpx.MockTransport(respond)


@pytest.fixture
def github(monkeypatch):
    fake = FakeGitHub()

    async def from_runtime(cls, session, transport=None):
        return GitHubStatusService(session, transport=fake.transport())

    monkeypatch.setattr(GitHubStatusService, "from_runtime", classmethod(from_runtime))
    yield fake
    get_settings.cache_clear()


async def _project(db):
    project = Project(name="Kernel")
    db.add(project)
    await db.flush()
    return project


async def _delivery(db, task_factory, actor_factory, project, *, submitted=SHA_A, pr_url=PR_URL, number=39):
    """A task whose run submitted a commit for a pull request linked to it."""
    task = await task_factory(project_id=project.id)
    (await db.get(Iteration, task.iteration_id)).project_id = project.id
    link = await ExternalLinkService(db).create_task_github_link(task.id, f"{REPO}/pull/{number}", commit=False)
    actor = await actor_factory()
    db.add(AgentRun(task_id=task.id, actor_id=actor.id, status="succeeded",
                    commit_url=f"{REPO}/commit/{submitted}", pr_url=pr_url))
    await db.commit()  # a refresh releases its read transaction, as a request does
    return task, link


def _as(db, project, role="manager"):
    db.info["authority"] = Authority(None, "human", projects={project.id: role})


async def _events(db, task_id, event_type):
    return (await db.scalars(select(TaskEvent).where(TaskEvent.task_id == task_id,
                                                     TaskEvent.event_type == event_type))).all()


async def _merge_rule(db, project_id, *, enabled=True):
    return await GitHubStatusAutomationService(db).create_rule(GitHubStatusAutomationRuleCreate(
        name="Implement on merge", github_event_type="github_pr_merged", enabled=enabled,
        from_status="active", target_status="resolved", target_branch="main", project_id=project_id,
    ))


@pytest.mark.parametrize(("case", "expected"), [
    ("matching_merge", "resolved"),
    ("legacy_link", "resolved"),
    ("unmerged_close", "active"),
    ("other_branch", "active"),
    ("missing_merge_commit", "active"),
    ("other_repository", "active"),
    ("other_project", "active"),
    ("disabled_rule", "active"),
    ("live_execution", "active"),
    ("planned", "planned"),
    ("blocked", "active"),
    ("deferred", "active"),
    ("summary", "active"),
    ("child_work", "active"),
    ("execution_claim", "active"),
    ("canceled", "active"),
])
async def test_webhook_resolves_only_a_matching_project_merge(db_session, task_factory, actor_factory, case, expected):
    project = await _project(db_session)
    rule_project = await _project(db_session) if case == "other_project" else project
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    task.status = "active"
    if case == "legacy_link":
        link.metadata_json, link.external_key = {}, None
        db_session.add(ExternalLink(entity_type="task", entity_id=task.id, provider="github",
                                    url=f"{REPO}/pull/39/commits/{SHA_A}"))
    if case == "live_execution":
        actor = await actor_factory()
        db_session.add(AgentRun(task_id=task.id, actor_id=actor.id, status="running"))
    if case == "planned":
        task.status = "planned"
    if case == "blocked":
        task.blocked_reason = "Waiting for a project decision"
    if case == "deferred":
        task.is_deferred = True
    if case == "summary":
        task.is_summary = True
    if case == "child_work":
        iteration = await db_session.get(Iteration, task.iteration_id)
        await task_factory(iteration=iteration, project_id=project.id, parent_id=task.id)
    if case == "execution_claim":
        task.claim_id = "current-execution"
    if case == "canceled":
        task.canceled_at = utc_now()
    await _merge_rule(db_session, rule_project.id, enabled=case != "disabled_rule")
    now = "2026-07-01T12:00:00Z"
    pull = FakeGitHub.payload(SHA_A, now, state="closed", merged_at=None if case == "unmerged_close" else now)
    if case == "other_branch":
        pull["base"]["ref"] = "release"
    if case == "missing_merge_commit":
        pull["merge_commit_sha"] = None
    payload = _delivery_payload("closed", pull)
    if case == "other_repository":
        payload["repository"]["full_name"] = "example/unrelated"
    _as(db_session, project)
    receipt = await _deliver_webhook(db_session, "merge-delivery", payload)
    assert receipt.matched == (case != "other_repository")
    if case in {"matching_merge", "legacy_link"}:
        assert [result.outcome for result in receipt.automation_results] == ["applied"]
        assert link.github_merge_observation["merge_commit_sha"] == MERGE
    if case not in {"unmerged_close", "missing_merge_commit", "other_repository"}:
        assert link.github_merge_observation["merge_commit_sha"] == MERGE
    await db_session.refresh(task)
    assert (task.status, task.accepted_at, task.accepted_version) == (expected, None, None)
    assert len(await _events(db_session, task.id, "status_changed")) == int(expected == "resolved")


@pytest.mark.parametrize(("url", "historical", "metadata", "external_key"), [
    pytest.param(f"{REPO}/pull/40", False, {}, None, id="canonical-generic"),
    pytest.param("https://github.com:443/example/project/pull/40", False, {}, None, id="explicit-port"),
    pytest.param(f"{REPO}/pull/40/", False, {}, None, id="trailing-slash"),
    pytest.param("http://WWW.GitHub.com:80/Example/Project/pull/0040/files?view=1#diff", False,
                 {"github_type": "issue", "number": 39}, "example/project#39", id="http-www-files"),
    pytest.param("https://github.com/example//project/pull/40", False, {}, None, id="empty-path-segment"),
    pytest.param(f"{REPO}/pull/40/checks", False, {"github_type": "commit"}, None, id="checks-tab"),
    pytest.param(f"{REPO}/pull/40/commits/", False, {}, None, id="commits-tab"),
    pytest.param(f"{REPO}/pull/040;view", False, {}, None, id="path-parameter"),
    pytest.param("  HTTPS://GitHub.com/Example/Project/pull/40  ", True, {}, None, id="historical-whitespace"),
    pytest.param("github.com/Example/Project/pull/40", True, {}, None, id="historical-schemeless"),
])
async def test_current_pull_url_representations(db_session, task_factory, actor_factory, github,
                                                url, historical, metadata, external_key):
    project = await _project(db_session)
    task, first = await _delivery(db_session, task_factory, actor_factory, project)
    recipient, canonical = await _delivery(db_session, task_factory, actor_factory, project, number=40)
    task.status = recipient.status = "active"
    await _merge_rule(db_session, project.id)
    links = ExternalLinkService(db_session)
    extra = await links.create_task_link(recipient.id, TaskExternalLinkCreate(
        provider="github", url=f"{REPO}/pull/0040/checks",
    ))
    if historical:
        alternate = ExternalLink(entity_type="task", entity_id=task.id, provider="github", url=url, status="open",
                                 metadata_json=metadata, external_key=external_key)
        db_session.add(alternate)
        await db_session.commit()
    else:
        alternate = await links.create_task_link(task.id, TaskExternalLinkCreate(
            provider="github", url=url, status="open", metadata_json=metadata, external_key=external_key,
        ))
    assert pull_request_key(alternate.url) == "example/project#40"
    task_id, recipient_id = task.id, recipient.id
    first_id, alternate_id, canonical_id, extra_id = first.id, alternate.id, canonical.id, extra.id
    _as(db_session, project)

    now = "2026-07-01T12:00:00Z"
    first_merge = github.payload(SHA_A, now, state="closed", merged_at=now)
    receipt = await _deliver_webhook(db_session, "first-merge", _delivery_payload("closed", first_merge))
    assert [result.outcome for result in receipt.automation_results] == ["skipped"]
    service = GitHubReconciliationService(db_session)
    assert [(pull["link_id"], pull["state"]) for pull in (await service.view(task_id))["pull_requests"]] == [
        (first_id, "merged"), (alternate_id, "open"),
    ]
    assert task.status == "active" and await _events(db_session, task_id, "status_changed") == []

    later = "2026-07-01T13:00:00Z"
    github.pulls[39] = first_merge
    github.pulls[40] = github.payload(SHA_B, later, number=40)
    view = await service.catch_up(task_id)
    assert view["task_status"] == "active"
    assert view["pull_requests"][1]["observation_source"] == "refresh"
    assert [path.casefold() for path in github.requests if "/pulls/" in path] == [
        "/repos/example/project/pulls/39", "/repos/example/project/pulls/40",
    ]

    second_merge = github.payload(SHA_B, later, number=40, state="closed", merged_at=later)
    receipt = await _deliver_webhook(db_session, "second-merge", _delivery_payload("closed", second_merge))
    assert receipt.matched and receipt.external_link_id is None
    assert [result.outcome for result in receipt.automation_results] == ["applied", "applied"]
    repeat = await _deliver_webhook(db_session, "second-merge", _delivery_payload("closed", second_merge))
    assert repeat.ignored_reason == "duplicate_delivery" and repeat.automation_results == []
    for link_id in (alternate_id, canonical_id, extra_id):
        stored = await db_session.get(ExternalLink, link_id, populate_existing=True)
        assert stored.github_merge_observation == {
            "external_key": "example/project#40", "base_ref": "main", "merge_commit_sha": MERGE,
        }
    for task_id, closures in ((task_id, 2), (recipient_id, 2)):
        stored = await db_session.get(Task, task_id, populate_existing=True)
        assert (stored.status, stored.accepted_at, stored.accepted_version) == ("resolved", None, None)
        assert len(await _events(db_session, task_id, "github_pr_merged")) == closures
        assert len(await _events(db_session, task_id, "status_changed")) == 1


async def test_non_pull_links_cannot_receive_or_block_a_merge(db_session, task_factory, actor_factory):
    project = await _project(db_session)
    task, current = await _delivery(db_session, task_factory, actor_factory, project)
    task.status = "active"
    release = Release(name="Export", project_id=project.id)
    db_session.add(release)
    await db_session.flush()
    non_pulls = [
        ExternalLink(entity_type="task", entity_id=task.id, provider="github", url=url,
                     external_key="example/project#40", metadata_json={"github_type": "pull_request"})
        for url in (f"{REPO}/issues/40", f"{REPO}/tree/feature", f"{REPO}/releases/tag/v1",
                    f"{REPO}/commit/{SHA_A}", f"{REPO}/pull/40/commits/{SHA_A}", None,
                    "https://example.com/example/project/pull/40")
    ]
    non_pulls.extend(ExternalLink(entity_type=entity_type, entity_id=entity_id, provider=provider,
                                  url=f"{REPO}/pull/40")
                     for entity_type, entity_id, provider in (("project", project.id, "github"),
                                                              ("release", release.id, "github"),
                                                              ("task", task.id, "custom")))
    db_session.add_all(non_pulls)
    await _merge_rule(db_session, project.id)
    _as(db_session, project)
    now = "2026-07-01T12:00:00Z"
    other = FakeGitHub.payload(SHA_B, now, number=40, state="closed", merged_at=now)
    ignored = await _deliver_webhook(db_session, "no-pull-match", _delivery_payload("closed", other))
    assert not ignored.matched and ignored.ignored_reason == "no_matching_external_link"
    first = FakeGitHub.payload(SHA_A, now, state="closed", merged_at=now)
    receipt = await _deliver_webhook(db_session, "real-pull-match", _delivery_payload("closed", first))
    assert [result.outcome for result in receipt.automation_results] == ["applied"]
    assert all(link.status is None and link.github_merge_observation is None for link in non_pulls)
    view = await GitHubReconciliationService(db_session).view(task.id)
    assert [pull["link_id"] for pull in view["pull_requests"]] == [current.id]


@pytest.mark.parametrize("base_repo", ["example/project", "example/other"], ids=["fork-head", "wrong-base"])
async def test_pull_delivery_identity_uses_the_base_repository(db_session, task_factory, actor_factory, base_repo):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    task.status = "active"
    await _merge_rule(db_session, project.id)
    _as(db_session, project)
    now = "2026-07-01T12:00:00Z"
    pull = FakeGitHub.payload(SHA_A, now, state="closed", merged_at=now)
    pull["head"]["repo"] = {"full_name": "contributor/fork"}
    pull["base"]["repo"] = {"full_name": base_repo}
    pull["html_url"] = "https://GitHub.com:443/Example//Project/pull/0039"
    if base_repo == "example/project":
        receipt = await _deliver_webhook(db_session, "fork-merge", _delivery_payload("closed", pull))
        assert [result.outcome for result in receipt.automation_results] == ["applied"]
        assert link.github_merge_observation["external_key"] == "example/project#39"
    else:
        task_id, link_id = task.id, link.id
        with pytest.raises(HTTPException) as error:
            await _deliver_webhook(db_session, "wrong-base", _delivery_payload("closed", pull))
        assert error.value.status_code == 400
        assert (await db_session.get(ExternalLink, link_id)).github_merge_observation is None
        assert (await db_session.get(Task, task_id)).status == "active"
        assert await _events(db_session, task_id, "status_changed") == []


@pytest.mark.parametrize(("state", "base", "missing_sha", "expected"), [
    pytest.param("open", "main", False, "active", id="open-with-provisional-sha"),
    pytest.param("draft", "main", False, "active", id="draft"),
    pytest.param("closed", "main", False, "active", id="closed-unmerged"),
    pytest.param("merged", "Main", False, "active", id="wrong-case"),
    pytest.param("merged", "release", False, "active", id="mixed-branches"),
    pytest.param("merged", None, False, "active", id="missing-base"),
    pytest.param("merged", "main", True, "active", id="missing-sha"),
    pytest.param("merged", "main", False, "resolved", id="same-target"),
])
async def test_merge_rule_requires_current_evidence_for_each_pull(db_session, task_factory, actor_factory, github,
                                                          state, base, missing_sha, expected):
    project = await _project(db_session)
    task, _ = await _delivery(db_session, task_factory, actor_factory, project)
    sibling = await ExternalLinkService(db_session).create_task_link(task.id, TaskExternalLinkCreate(
        provider="github", url="https://github.com:443/example//project/pull/40/checks",
    ))
    task.status = "active"
    await _merge_rule(db_session, project.id)
    task_id, sibling_id = task.id, sibling.id
    _as(db_session, project)
    now = "2026-07-01T12:00:00Z"
    later = "2026-07-01T13:00:00Z"
    earlier = github.payload(SHA_B, now, number=40, state="closed", merged_at=now)
    # A partial later merge observation must supersede any old qualifying proof.
    if base is None or missing_sha:
        receipt = await _deliver_webhook(db_session, "sibling-earlier", _delivery_payload("closed", earlier))
        assert [result.outcome for result in receipt.automation_results] == ["skipped"]
        assert sibling.github_merge_observation["base_ref"] == "main"
    github.pulls[39] = github.payload(SHA_A, later)
    github.pulls[40] = github.payload(SHA_B, later, number=40, draft=state == "draft",
                                     state="closed" if state in {"closed", "merged"} else "open",
                                     merged_at=later if state == "merged" else None)
    github.pulls[40]["base"]["ref"] = base
    if missing_sha:
        github.pulls[40]["merge_commit_sha"] = None
    view = await GitHubReconciliationService(db_session).catch_up(task_id)
    assert view["task_status"] == "active"
    sibling_view = view["pull_requests"][1]
    assert sibling_view["state"] == ("closed_unmerged" if state == "closed" else state)
    assert (sibling_view["target_branch"], sibling_view["merge_commit_sha"]) == (
        base, MERGE if state == "merged" and not missing_sha else None,
    )
    sibling = await db_session.get(ExternalLink, sibling_id, populate_existing=True)
    assert sibling.github_merge_observation == (
        {"external_key": "example/project#40", "base_ref": base, "merge_commit_sha": MERGE}
        if state == "merged" and base and not missing_sha else None
    )

    first = github.payload(SHA_A, later, state="closed", merged_at=later)
    receipt = await _deliver_webhook(db_session, "first-merge", _delivery_payload("closed", first))
    assert [result.outcome for result in receipt.automation_results] == [
        "applied" if expected == "resolved" else "skipped"
    ]
    task = await db_session.get(Task, task_id, populate_existing=True)
    assert (task.status, task.accepted_at, task.accepted_version) == (expected, None, None)
    assert len(await _events(db_session, task_id, "status_changed")) == int(expected == "resolved")


async def test_conflicting_merge_commits_for_one_pull_hold_until_catch_up(db_session, task_factory, actor_factory, github):
    project = await _project(db_session)
    task, _ = await _delivery(db_session, task_factory, actor_factory, project)
    links = ExternalLinkService(db_session)
    sibling = await links.create_task_github_link(task.id, f"{REPO}/pull/40")
    task.status = "active"
    await _merge_rule(db_session, project.id)
    _as(db_session, project)
    now = "2026-07-01T12:00:00Z"
    later = "2026-07-01T13:00:00Z"
    confirmed = github.payload(SHA_B, later, number=40, state="closed", merged_at=later)
    await _deliver_webhook(db_session, "current-sibling", _delivery_payload("closed", confirmed))

    duplicate = await links.create_task_link(task.id, TaskExternalLinkCreate(
        provider="github", url="https://github.com/example//project/pull/0040/files",
    ))
    older = github.payload(SHA_B, now, number=40, state="closed", merged_at=now)
    older["merge_commit_sha"] = "d" * 40
    await _deliver_webhook(db_session, "older-sibling", _delivery_payload("closed", older))
    assert sibling.github_merge_observation["merge_commit_sha"] == MERGE
    assert duplicate.github_merge_observation["merge_commit_sha"] == older["merge_commit_sha"]

    first = github.payload(SHA_A, later, state="closed", merged_at=later)
    receipt = await _deliver_webhook(db_session, "first-merge", _delivery_payload("closed", first))
    assert [result.outcome for result in receipt.automation_results] == ["skipped"]
    task_id = task.id
    assert task.status == "active" and await _events(db_session, task_id, "status_changed") == []

    github.pulls = {39: first, 40: confirmed}
    view = await GitHubReconciliationService(db_session).catch_up(task_id)
    assert (view["task_status"], view["accepted"]) == ("resolved", False)
    assert [pull["merge_commit_sha"] for pull in view["pull_requests"]] == [MERGE] * 3
    assert len(await _events(db_session, task_id, "status_changed")) == 1


@pytest.mark.parametrize("change", ["equivalent", "retarget", "provider", "delete", "provider-before-fetch"])
async def test_catch_up_records_only_the_current_pull_binding(db_session, task_factory, actor_factory, github, monkeypatch,
                                                        change):
    project = await _project(db_session)
    task, first = await _delivery(db_session, task_factory, actor_factory, project)
    task.status, task.source, task.source_url = "active", "github", PR_URL
    links = ExternalLinkService(db_session)
    sibling = await links.create_task_github_link(task.id, f"{REPO}/pull/41")
    await _merge_rule(db_session, project.id)
    task_id, first_id, sibling_id = task.id, first.id, sibling.id
    assert links.legacy_task_link_response(task).id is None
    _as(db_session, project)
    now = "2026-07-01T12:00:00Z"
    github.pulls[39] = github.payload(SHA_A, now, state="closed", merged_at=now)
    github.pulls[41] = github.payload(SHA_B, now, number=41, state="closed", merged_at=now)
    receipt = await _deliver_webhook(db_session, "first-before-edit", _delivery_payload("closed", github.pulls[39]))
    assert [result.outcome for result in receipt.automation_results] == ["skipped"]
    assert first.github_merge_observation["external_key"] == "example/project#39"

    fetch = GitHubStatusService.fetch_pull_request

    async def fetch_then_edit(service, link_id):
        if link_id == first_id and change == "provider-before-fetch":
            await links.update(link_id, ExternalLinkUpdate(provider="custom"))
            return await fetch(service, link_id)
        fetched = await fetch(service, link_id)
        if link_id == first_id:
            if change == "delete":
                await links.delete_link(link_id)
            else:
                await links.update(link_id, {
                    "equivalent": ExternalLinkUpdate(url="https://GitHub.com:443/Example/Project/pull/039"),
                    "retarget": ExternalLinkUpdate(url=f"{REPO}/pull/40"),
                    "provider": ExternalLinkUpdate(provider="custom"),
                }[change])
        return fetched

    monkeypatch.setattr(GitHubStatusService, "fetch_pull_request", fetch_then_edit)
    view = await GitHubReconciliationService(db_session).catch_up(task_id)
    assert view["pull_requests"][-1]["link_id"] == sibling_id
    assert view["pull_requests"][-1]["merge_commit_sha"] == MERGE
    task = await db_session.get(Task, task_id, populate_existing=True)
    first = await db_session.get(ExternalLink, first_id, populate_existing=True)
    if change == "equivalent":
        assert first.github_merge_observation["external_key"] == "example/project#39"
        assert view["pull_requests"][0]["observation_source"] == "refresh"
        assert task.status == "resolved"
        assert len(await _events(db_session, task_id, "status_changed")) == 1
    else:
        assert first is None or first.github_merge_observation is None
        assert [pull["link_id"] for pull in view["pull_requests"]] == (
            [first_id, sibling_id] if change == "retarget" else [sibling_id]
        )
        replay = await _deliver_webhook(db_session, "prior-binding", _delivery_payload("closed", github.pulls[39]))
        assert not replay.matched
        assert task.status == ("active" if change == "retarget" else "resolved")
        assert len(await _events(db_session, task_id, "status_changed")) == int(change != "retarget")


async def test_catch_up_batch_cannot_resolve_past_an_unobserved_pull(db_session, task_factory, github):
    project = await _project(db_session)
    task = await task_factory(project_id=project.id, status="active")
    (await db_session.get(Iteration, task.iteration_id)).project_id = project.id
    await _merge_rule(db_session, project.id)
    task_id = task.id
    db_session.add_all([
        ExternalLink(entity_type="task", entity_id=task_id, provider="github",
                     url=f"https://github.com:443/example/project/pull/{number}")
        for number in range(1, MAX_CATCH_UP_LINKS + 2)
    ])
    await db_session.commit()
    _as(db_session, project)
    now = "2026-07-01T12:00:00Z"
    for number in range(1, MAX_CATCH_UP_LINKS + 2):
        github.pulls[number] = github.payload(SHA_A, now, number=number, state="closed", merged_at=now)
    view = await GitHubReconciliationService(db_session).catch_up(task_id)
    assert view["task_status"] == "active"
    assert [pull["state"] for pull in view["pull_requests"]] == ["merged"] * MAX_CATCH_UP_LINKS + ["unobserved"]
    assert len([path for path in github.requests if "/pulls/" in path]) == MAX_CATCH_UP_LINKS
    assert await _events(db_session, task_id, "status_changed") == []
    last = github.pulls[MAX_CATCH_UP_LINKS + 1]
    receipt = await _deliver_webhook(db_session, "last-merge", _delivery_payload("closed", last))
    assert [result.outcome for result in receipt.automation_results] == ["applied"]
    assert len(await _events(db_session, task_id, "status_changed")) == 1


@pytest.mark.parametrize("above_limit", [False, True], ids=["full-set", "overflow"])
async def test_merge_evaluation_counts_only_prs_toward_the_limit(db_session, task_factory, above_limit):
    project = await _project(db_session)
    task = await task_factory(project_id=project.id, status="active")
    (await db_session.get(Iteration, task.iteration_id)).project_id = project.id
    await _merge_rule(db_session, project.id)
    task_id = task.id
    db_session.add_all([
        ExternalLink(entity_type="task", entity_id=task_id, provider="github", url=f"{REPO}/issues/{number}",
                     metadata_json={"github_type": "pull_request"})
        for number in range(1, MAX_BOUNDED_LIST_ITEMS + 1)
    ])
    db_session.add_all([
        ExternalLink(entity_type="task", entity_id=task_id, provider="github", status="merged",
                     url=f"https://github.com:443/example/project/pull/{number}",
                     github_merge_observation={"external_key": f"example/project#{number}", "base_ref": "main",
                                               "merge_commit_sha": MERGE})
        for number in range(1, MAX_BOUNDED_LIST_ITEMS + int(above_limit) + 1)
    ])
    await db_session.commit()
    _as(db_session, project)
    now = "2026-07-01T12:00:00Z"
    pull = FakeGitHub.payload(SHA_A, now, state="closed", merged_at=now)
    receipt = await _deliver_webhook(db_session, "bounded-merge", _delivery_payload("closed", pull))
    assert receipt.matched
    assert [result.outcome for result in receipt.automation_results] == ([] if above_limit else ["applied"])
    task = await db_session.get(Task, task_id, populate_existing=True)
    assert task.status == ("active" if above_limit else "resolved")
    assert len(await _events(db_session, task_id, "status_changed")) == int(not above_limit)


async def test_final_pull_merge_from_catch_up_resolves_once(db_session, task_factory, actor_factory, github):
    project = await _project(db_session)
    task, _ = await _delivery(db_session, task_factory, actor_factory, project)
    second = await ExternalLinkService(db_session).create_task_github_link(task.id, f"{REPO}/pull/40")
    task.status = "active"
    await _merge_rule(db_session, project.id)
    _as(db_session, project)
    now = "2026-07-01T12:00:00Z"
    first = github.payload(SHA_A, now, state="closed", merged_at=now)
    github.pulls[39] = first
    github.pulls[40] = github.payload(SHA_B, now, number=40)
    task_id, second_id = task.id, second.id
    service = GitHubReconciliationService(db_session)
    await service.catch_up(task_id)
    receipt = await _deliver_webhook(db_session, "first-merge", _delivery_payload("closed", first))
    assert [result.outcome for result in receipt.automation_results] == ["skipped"]
    assert await _events(db_session, task_id, "status_changed") == []

    # The provider must confirm the requested PR, even when another PR merged.
    github.pulls[40] = first
    view = await service.catch_up(task_id)
    assert view["pull_requests"][1]["state"] == "open"
    assert "observation_failed" in view["pull_requests"][1]["differences"]
    assert await _events(db_session, task_id, "status_changed") == []

    # Display metadata can be edited. Rule eligibility requires provider evidence.
    second = await db_session.get(ExternalLink, second_id)
    second.status = "merged"
    second.metadata_json = {**second.metadata_json, "base_ref": "main", "merge_commit_sha": MERGE}
    await db_session.commit()
    await _deliver_webhook(db_session, "first-merge-replay", _delivery_payload("closed", first))
    assert await _events(db_session, task_id, "status_changed") == []

    later = "2026-07-01T13:00:00Z"
    github.pulls[40] = github.payload(SHA_B, later, number=40, state="closed", merged_at=later)
    view = await service.catch_up(task_id)
    assert {pull["state"] for pull in view["pull_requests"]} == {"merged"}
    assert all(pull["target_branch"] == "main" and not pull["review"]["accepted"] for pull in view["pull_requests"])
    for delivery, pull in (("first-merge", first), ("second-merge", github.pulls[40])):
        await _deliver_webhook(db_session, delivery, _delivery_payload("closed", pull))
    task = await db_session.get(Task, task_id, populate_existing=True)
    events = await _events(db_session, task_id, "status_changed")
    assert (task.status, task.accepted_at, task.accepted_version, len(events)) == ("resolved", None, None, 1)
    await TaskService(db_session).change_status(task_id, "active", reason="Rework requested")
    await service.catch_up(task_id)
    task = await db_session.get(Task, task_id, populate_existing=True)
    assert task.status == "active"
    assert len(await _events(db_session, task_id, "status_changed")) == 2


async def test_a_never_observed_link_shows_its_submission_and_asks_for_catch_up(db_session, task_factory, actor_factory):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    _as(db_session, project)
    view = await GitHubReconciliationService(db_session).view(task.id)
    pull = view["pull_requests"][0]
    assert (pull["state"], pull["submitted_sha"], pull["observed_head_sha"]) == ("unobserved", SHA_A, None)
    assert pull["differences"] == ["never_observed"]
    assert (pull["next_owner"], pull["observed_at"]) == ("pm", None)


async def test_catch_up_shows_an_advanced_head_with_checks_on_that_head(db_session, task_factory, actor_factory, github):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    github.pull = github.payload(SHA_B, "2026-07-01T11:00:00Z")
    _as(db_session, project)
    view = await GitHubReconciliationService(db_session).catch_up(task.id)
    pull = view["pull_requests"][0]
    assert (pull["state"], pull["submitted_sha"], pull["observed_head_sha"]) == ("open", SHA_A, SHA_B)
    assert pull["target_branch"] == "main"
    assert pull["checks"] == {"state": "success", "total": 1, "sha": SHA_B, "error": None}
    assert "head_differs_from_submission" in pull["differences"]
    assert (pull["next_owner"], pull["observation_source"]) == ("pm", "refresh")
    assert pull["observed_at"] is not None
    assert pull["merged"] is False and view["accepted"] is False


async def test_failing_and_pending_checks_name_the_worker_or_reviewer(db_session, task_factory, actor_factory, github):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    _as(db_session, project)
    github.runs = [{"status": "completed", "conclusion": "failure"}, {"status": "in_progress", "conclusion": None}]
    pull = (await GitHubReconciliationService(db_session).catch_up(task.id))["pull_requests"][0]
    # A check that failed is not hidden by one that still runs.
    assert (pull["checks"]["state"], pull["next_owner"], pull["next_action_code"]) == ("failure", "worker", "checks_failing")
    github.runs = [{"status": "completed", "conclusion": "success"}, {"status": "in_progress", "conclusion": None}]
    pull = (await GitHubReconciliationService(db_session).catch_up(task.id))["pull_requests"][0]
    assert (pull["checks"]["state"], pull["next_owner"]) == ("pending", "pm")
    github.runs = [{"status": "completed", "conclusion": "timed_out"}]
    pull = (await GitHubReconciliationService(db_session).catch_up(task.id))["pull_requests"][0]
    assert (pull["checks"]["state"], pull["next_owner"]) == ("failure", "worker")


async def test_an_external_merge_is_recorded_once_and_never_accepts_the_task(db_session, task_factory, actor_factory, github):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    github.pull = github.payload(SHA_A, "2026-07-01T12:00:00Z", state="closed", merged_at="2026-07-01T12:00:00Z")
    _as(db_session, project)
    service = GitHubReconciliationService(db_session)
    for _ in range(2):
        view = await service.catch_up(task.id)
    pull = view["pull_requests"][0]
    assert (pull["state"], pull["merge_commit_sha"], pull["merged"]) == ("merged", MERGE, True)
    assert pull["differences"] == ["merged_without_acceptance"]
    assert (pull["next_owner"], view["accepted"], pull["review"]) == ("reviewer", False, {"accepted": False, "state": "not_requested"})
    merged = await _events(db_session, task.id, "github_pr_merged")
    assert len(merged) == 1
    await db_session.refresh(task)
    assert task.accepted_at is None and task.status == "planned"


async def test_an_unmerged_closure_is_a_pm_decision(db_session, task_factory, actor_factory, github):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    github.pull = github.payload(SHA_A, "2026-07-01T12:00:00Z", state="closed")
    github.pull["closed_at"] = "2026-07-01T12:00:00Z"
    _as(db_session, project)
    pull = (await GitHubReconciliationService(db_session).catch_up(task.id))["pull_requests"][0]
    assert (pull["state"], pull["merged"], pull["merge_commit_sha"]) == ("closed_unmerged", False, None)
    assert (pull["closed_at"], pull["next_owner"]) == ("2026-07-01T12:00:00Z", "pm")
    assert pull["differences"] == ["closed_without_merge"]
    assert len(await _events(db_session, task.id, "github_pr_closed")) == 1


async def _deliver_webhook(db, delivery_id, payload):
    secret = "fixture-webhook-key"
    settings = get_settings().model_copy(update={"github_webhook_secret": secret})
    service = GitHubWebhookService(db, settings_override=settings)
    body = json.dumps(payload).encode()
    signature = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()

    async def receive():
        return {"type": "http.request", "body": body}

    # Webhook requests have their own session authority, even in tests that
    # reuse a session for a PM's setup, catch-up or readback.
    previous = db.info.pop("authority", None)
    try:
        return await receive_github_webhook(Request({"type": "http"}, receive), service,
                                            "pull_request", delivery_id, signature)
    finally:
        db.info.pop("authority", None)
        if previous is not None:
            db.info["authority"] = previous


def _delivery_payload(action, pull):
    return {"action": action, "pull_request": pull, "repository": {"full_name": "example/project"},
            "sender": {"login": "octo"}}


async def test_duplicate_and_out_of_order_deliveries_leave_the_newest_state(db_session, task_factory, actor_factory, github):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    _as(db_session, project)
    newer = github.payload(SHA_B, "2026-07-01T11:00:00Z")
    older = github.payload(SHA_A, "2026-07-01T10:30:00Z")
    first = await _deliver_webhook(db_session, "d-2", _delivery_payload("synchronize", newer))
    assert first.matched and first.ignored_reason is None
    late = await _deliver_webhook(db_session, "d-1", _delivery_payload("synchronize", older))
    assert late.ignored_reason == "stale_delivery" and late.automation_results == []
    repeat = await _deliver_webhook(db_session, "d-2", _delivery_payload("synchronize", newer))
    assert repeat.matched
    await db_session.refresh(link)
    assert link.metadata_json["head_sha"] == SHA_B and link.metadata_json["observation_source"] == "webhook"
    assert len(await _events(db_session, task.id, "github_pr_synchronize")) == 2  # d-2 once, d-1 once

    merged = github.payload(SHA_B, "2026-07-01T12:00:00Z", state="closed", merged_at="2026-07-01T12:00:00Z")
    await _deliver_webhook(db_session, "d-3", _delivery_payload("closed", merged))
    reopened_late = await _deliver_webhook(db_session, "d-4", _delivery_payload("synchronize", github.payload(SHA_B, "2026-07-01T11:30:00Z")))
    assert reopened_late.ignored_reason == "stale_delivery"
    await db_session.refresh(link)
    assert (link.status, link.metadata_json["merge_commit_sha"]) == ("merged", MERGE)


async def test_catch_up_recovers_a_merge_whose_event_was_missed_and_keeps_older_review_on_its_commit(
    db_session, task_factory, actor_factory, github
):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    reviewer = await actor_factory(role="verifier")
    db_session.add(AgentTaskAssignment(
        task_id=task.id, actor_id=reviewer.id, purpose="verification", state="fulfilled", task_version=task.version,
        routing_snapshot="{}", review_selection={"candidate": {"commit_url": f"{REPO}/commit/{SHA_A}"}}))
    actor = await actor_factory()
    db_session.add(AgentRun(task_id=task.id, actor_id=actor.id, status="succeeded",
                            commit_url=f"{REPO}/commit/{SHA_B}", pr_url=PR_URL))
    await db_session.flush()
    _as(db_session, project)
    await _deliver_webhook(db_session, "d-1", _delivery_payload("opened", github.payload(SHA_A, "2026-07-01T10:00:00Z")))
    # The synchronize and merge deliveries never arrive.
    github.pull = github.payload(SHA_B, "2026-07-01T12:00:00Z", state="closed", merged_at="2026-07-01T12:00:00Z")
    view = await GitHubReconciliationService(db_session).catch_up(task.id)
    pull = view["pull_requests"][0]
    assert (pull["state"], pull["submitted_sha"], pull["observed_head_sha"]) == ("merged", SHA_B, SHA_B)
    assert "head_differs_from_submission" not in pull["differences"]
    by_sha = {row["commit_sha"]: row["reviews"] for row in pull["submissions"]}
    assert [r["state"] for r in by_sha[SHA_A]] == ["fulfilled"] and by_sha[SHA_B] == []
    assert len(await _events(db_session, task.id, "github_pr_merged")) == 1


@pytest.mark.parametrize("merged", [True, False], ids=["merge", "unmerged-closure"])
async def test_a_closure_seen_by_catch_up_and_then_delivered_stays_one_entry(
    db_session, task_factory, actor_factory, github, merged
):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    _as(db_session, project)
    closed = github.payload(SHA_A, "2026-07-01T12:00:00Z", state="closed",
                            merged_at="2026-07-01T12:00:00Z" if merged else None)
    closed["closed_at"] = "2026-07-01T12:00:00Z"
    github.pull = closed
    await GitHubReconciliationService(db_session).catch_up(task.id)
    response = await _deliver_webhook(db_session, "d-close", _delivery_payload("closed", closed))
    assert response.matched
    event_type = "github_pr_merged" if merged else "github_pr_closed"
    assert len(await _events(db_session, task.id, event_type)) == 1
    if not merged:
        # Closing again after a reopen is a different closure and is recorded.
        reclosed = {**closed, "closed_at": "2026-07-02T12:00:00Z", "updated_at": "2026-07-02T12:00:00Z"}
        await _deliver_webhook(db_session, "d-reclose", _delivery_payload("closed", reclosed))
        assert len(await _events(db_session, task.id, event_type)) == 2


async def test_catch_up_never_reads_a_link_outside_the_callers_teams(db_session, task_factory, actor_factory, github):
    mine, theirs = await _project(db_session), await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, theirs)
    own_task, own_link = await _delivery(db_session, task_factory, actor_factory, mine, number=40,
                                         pr_url=f"{REPO}/pull/40")
    _as(db_session, mine)
    service = GitHubReconciliationService(db_session)
    with pytest.raises(LookupError):
        await service.catch_up(task.id)
    with pytest.raises(LookupError):
        await service.view(task.id)
    assert github.requests == []
    await service.catch_up(own_task.id)
    assert github.requests and all("/pulls/40" in path or "/commits/" in path for path in github.requests)
    await db_session.refresh(link)
    assert link.status is None


async def test_a_viewer_reads_the_reconciliation_but_cannot_trigger_catch_up(db_session, task_factory, actor_factory, github):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    _as(db_session, project, "viewer")
    assert (await GitHubReconciliationService(db_session).view(task.id))["pull_requests"]
    with pytest.raises(AuthorityError):
        await GitHubReconciliationService(db_session).catch_up(task.id)
    assert github.requests == []


async def test_a_replaced_task_points_at_its_successor_and_its_own_pull_request(db_session, task_factory, actor_factory, github):
    project = await _project(db_session)
    original = (await _delivery(db_session, task_factory, actor_factory, project))[0].id
    replacement = (await _delivery(db_session, task_factory, actor_factory, project, submitted=SHA_B,
                                   pr_url=f"{REPO}/pull/58", number=58))[0].id
    db_session.add(TaskReplacement(project_id=project.id, original_task_id=original, replacement_task_id=replacement,
                                   reason="Unattributed work", owner_decision="Replace", base_commit_url=f"{REPO}/commit/{'0' * 40}"))
    await db_session.commit()
    github.pull = github.payload(SHA_B, "2026-07-01T12:00:00Z", number=58)
    _as(db_session, project)
    await GitHubReconciliationService(db_session).catch_up(replacement)
    view = await GitHubReconciliationService(db_session).view(original)
    assert view["replacement"] == {"role": "original", "original_task_id": original, "replacement_task_id": replacement}
    assert view["pull_requests"][0]["next_owner"] == "pm"
    assert "task_replaced" in view["pull_requests"][0]["differences"]
    assert str(replacement) in view["pull_requests"][0]["next_action"]
    successor = view["successor"]["pull_requests"][0]
    assert (successor["url"], successor["observed_head_sha"]) == (f"{REPO}/pull/58", SHA_B)
    own = await GitHubReconciliationService(db_session).view(replacement)
    assert own["replacement"]["role"] == "replacement" and own["successor"] is None
    assert own["pull_requests"][0]["submitted_sha"] == SHA_B


@pytest.mark.parametrize("old_checks, old_owner", [("failure", "worker"), ("success", "pm")])
async def test_checks_read_for_an_older_head_are_not_reported_for_the_new_head(
    db_session, task_factory, actor_factory, github, old_checks, old_owner
):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project, submitted=SHA_B)
    task_id, link_id = task.id, link.id
    _as(db_session, project)
    github.runs = [{"status": "completed", "conclusion": old_checks}]
    github.pull = github.payload(SHA_A, "2026-07-01T10:00:00Z")
    service = GitHubReconciliationService(db_session)
    before = (await service.catch_up(task_id))["pull_requests"][0]
    assert (before["checks"]["state"], before["checks"]["sha"]) == (old_checks, SHA_A)
    assert before["next_owner"] == "pm" and "head_differs_from_submission" in before["differences"]

    await _deliver_webhook(db_session, "d-9", _delivery_payload(
        "synchronize", github.payload(SHA_B, "2026-07-01T11:00:00Z")))
    after = (await service.view(task_id))["pull_requests"][0]
    assert after["observed_head_sha"] == SHA_B
    assert (after["checks"]["state"], after["checks"]["sha"]) == ("not_observed", None)
    assert "checks_not_observed_for_head" in after["differences"]
    assert (after["next_owner"], "catch-up" in after["next_action"]) == ("pm", True)

    github.pull = github.payload(SHA_B, "2026-07-01T11:30:00Z")
    github.runs = [{"status": "completed", "conclusion": "success"}]
    restored = (await service.catch_up(task_id))["pull_requests"][0]
    assert (restored["checks"]["state"], restored["checks"]["sha"]) == ("success", SHA_B)
    assert "checks_not_observed_for_head" not in restored["differences"]
    assert restored["next_owner"] == "pm" and "reviewer" in restored["next_action"]


@pytest.mark.parametrize("observer", ["catch_up", "refresh", "webhook"])
async def test_merge_evidence_and_status_roll_back_together(
    db_session, db_session_factory, task_factory, actor_factory, github, monkeypatch, observer,
):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    task.status = "active"
    await _merge_rule(db_session, project.id)
    task_id, link_id, version, project_id = task.id, link.id, task.version, project.id

    now = "2026-07-01T12:00:00Z"
    github.pull = github.payload(SHA_A, now, state="closed", merged_at=now)

    async def observe():
        async with db_session_factory() as db:
            _as(db, SimpleNamespace(id=project_id))
            if observer == "catch_up":
                await GitHubReconciliationService(db).catch_up(task_id)
            elif observer == "refresh":
                status = await GitHubStatusService.from_runtime(db)
                await status.refresh_pull_request_status(link_id)
            else:
                await _deliver_webhook(db, "merge-retry", _delivery_payload("closed", github.pull))

    original = GitHubStatusAutomationService.apply_merge_rules

    async def fail_after_transition(service, *args, **kwargs):
        matches = await original(service, *args, **kwargs)
        assert [match.outcome for match in matches] == ["applied"]
        raise RuntimeError("injected after merge resolution")

    with monkeypatch.context() as patch:
        patch.setattr(GitHubStatusAutomationService, "apply_merge_rules", fail_after_transition)
        with pytest.raises(RuntimeError, match="injected after merge resolution"):
            await observe()

    async with db_session_factory() as db:
        task, link = await db.get(Task, task_id), await db.get(ExternalLink, link_id)
        assert (task.status, task.version, task.accepted_at) == ("active", version, None)
        assert link.status is None and link.github_merge_observation is None
        for event in ("github_pr_merged", "status_changed", "acceptance_preserved_after_observation"):
            assert await _events(db, task_id, event) == []

    await observe()
    await observe()
    async with db_session_factory() as db:
        task, link = await db.get(Task, task_id), await db.get(ExternalLink, link_id)
        assert (task.status, task.accepted_at, task.accepted_version) == ("resolved", None, None)
        assert link.github_merge_observation["merge_commit_sha"] == MERGE
        for event in ("github_pr_merged", "status_changed"):
            assert len(await _events(db, task_id, event)) == 1


# What a failed or odd read answers, by the keys a page names its sentences with.
_LATER = "2026-07-01T12:00:00Z"


def _answers(monkeypatch, pull, checks=None):
    """Serve ``pull`` for the pull request and ``checks`` for its check runs; each may be a response or an exception."""
    def respond(request):
        answer = (checks or httpx.Response(200, json={"check_runs": []})) if "/check-runs" in request.url.path else pull
        if isinstance(answer, Exception):
            raise answer
        return answer

    async def from_runtime(cls, session, transport=None):
        return GitHubStatusService(session, transport=httpx.MockTransport(respond))

    monkeypatch.setattr(GitHubStatusService, "from_runtime", classmethod(from_runtime))


def _stored(link, status, *, head=SHA_A, **facts):
    link.status = status
    link.metadata_json = {**(link.metadata_json or {}), "head_sha": head, "base_ref": "main", **facts}


async def _linked(db, task_factory, actor_factory, *, stored="open"):
    task, link = await _delivery(db, task_factory, actor_factory, await _project(db))
    if stored:
        _stored(link, stored)
        await db.commit()
    return task.id, link.id


async def _caught_up(db, task_id):
    view = await GitHubReconciliationService(db).catch_up(task_id)
    pull, = view["pull_requests"]
    return pull


async def _metadata(db, link_id):
    return (await db.get(ExternalLink, link_id, populate_existing=True)).metadata_json


_PULL_OK = FakeGitHub.payload(SHA_A, _LATER)


@pytest.mark.parametrize(("answer", "error", "code"), [
    (httpx.ReadTimeout("slow"), "GitHub request timed out", "timeout"),
    (httpx.ConnectError("refused"), "GitHub request failed", "unreachable"),
    (httpx.Response(401, json={}), "GitHub returned 401", "unauthorized"),
    (httpx.Response(403, json={}), "GitHub returned 403", "forbidden"),
    (httpx.Response(403, headers={"x-ratelimit-remaining": "0"}, json={}), "GitHub returned 403", "rate_limited"),
    (httpx.Response(403, headers={"retry-after": "60"}, json={}), "GitHub returned 403", "rate_limited"),
    (httpx.Response(429, json={}), "GitHub returned 429", "rate_limited"),
    (httpx.Response(404, json={}), "GitHub returned 404", "not_found"),
    (httpx.Response(502, json={}), "GitHub returned 502", "server_error"),
    (httpx.Response(422, json={}), "GitHub returned 422", "rejected"),
    (httpx.Response(200, content=b"<html></html>"), "Expecting value: line 1 column 1 (char 0)", "invalid_answer"),
    (httpx.Response(200, json=[]), "GitHub response was not a JSON object", "invalid_answer"),
    (httpx.Response(200, json={"number": 40}), "GitHub returned a different pull request", "invalid_answer"),
    # Bytes that are no text: the decoder's own message would quote them.
    (httpx.Response(200, content=b'\xff{"a":1}'), "GitHub refresh failed", "invalid_answer"),
], ids=["timeout", "network", "401", "403", "403-no-requests-left", "403-retry-after", "429", "404", "502", "422",
        "html", "list", "another-pull", "not-text"])
async def test_a_failed_read_names_what_it_was(db_session, task_factory, actor_factory, monkeypatch, answer, error,
                                               code):
    task_id, _ = await _linked(db_session, task_factory, actor_factory)
    _answers(monkeypatch, answer)
    pull = await _caught_up(db_session, task_id)
    assert (pull["observation_error"], pull["observation_error_code"]) == (error, code)


@pytest.mark.parametrize(("status", "code"), [(301, "moved"), (307, "rejected")])
async def test_a_redirect_is_no_answer_about_the_pull_request(db_session, task_factory, actor_factory, monkeypatch,
                                                              status, code):
    task_id, _ = await _linked(db_session, task_factory, actor_factory, stored="draft")
    _answers(monkeypatch, httpx.Response(status, headers={"location": "https://api.github.com/repositories/1/pulls/39"},
                                         json={"message": "Moved Permanently"}))
    pull = await _caught_up(db_session, task_id)
    assert (pull["state"], pull["observed_head_sha"]) == ("draft", SHA_A)
    assert (pull["observation_error"], pull["observation_error_code"]) == (f"GitHub returned {status}", code)


async def test_failed_checks_are_named_beside_the_checks_alone(db_session, task_factory, actor_factory, monkeypatch):
    task_id, _ = await _linked(db_session, task_factory, actor_factory)
    _answers(monkeypatch, httpx.Response(200, json=_PULL_OK), httpx.Response(403, json={}))
    pull = await _caught_up(db_session, task_id)
    assert (pull["checks"]["error"], pull["checks"]["error_code"]) == ("GitHub returned 403", "forbidden")
    assert (pull["observation_error"], pull["observation_error_code"]) == (None, None)

    for state, environment in (("off", {"GITHUB_ANONYMOUS_READS": "false"}), ("demo", {"WORKCHORD_DEMO_MODE": "true"}),
                               (None, {"GITHUB_TOKEN": "dummy-read-token"})):
        _server(monkeypatch, environment)
        pull, = (await GitHubReconciliationService(db_session).view(task_id))["pull_requests"]
        assert (pull["checks"]["error"], pull["checks"]["error_code"]) == ("GitHub returned 403", "forbidden")
        assert pull["checks"].get("error_reads") == state
        assert (pull["next_action_code"], pull["next_action_reads"]) == ("assign_reviewer", None)


def _server(monkeypatch, environment):
    for name in ("GITHUB_TOKEN", "GITHUB_ANONYMOUS_READS", "WORKCHORD_DEMO_MODE"):
        monkeypatch.delenv(name, raising=False)
    for name, value in environment.items():
        monkeypatch.setenv(name, value)
    get_settings.cache_clear()


async def test_a_later_good_read_forgets_the_failure(db_session, task_factory, actor_factory, monkeypatch):
    task_id, link_id = await _linked(db_session, task_factory, actor_factory)
    _answers(monkeypatch, httpx.Response(401, json={}))
    await _caught_up(db_session, task_id)
    assert (await _metadata(db_session, link_id))["status_refresh_error_code"] == "unauthorized"
    _answers(monkeypatch, httpx.Response(200, json=_PULL_OK))
    pull = await _caught_up(db_session, task_id)
    assert (pull["observation_error"], pull["observation_error_code"]) == (None, None)
    # A host runner of an earlier version compares link metadata key by key, so no empty code is kept.
    assert {"status_refresh_error_code", "checks_error_code"}.isdisjoint(await _metadata(db_session, link_id))


async def test_a_webhook_forgets_the_failure_and_old_checks(db_session, task_factory, actor_factory, monkeypatch):
    task_id, link_id = await _linked(db_session, task_factory, actor_factory)
    _answers(monkeypatch, httpx.Response(401, json={}))
    await _caught_up(db_session, task_id)
    await _deliver_webhook(db_session, "after-failure", _delivery_payload("synchronize", _PULL_OK))
    pull, = (await GitHubReconciliationService(db_session).view(task_id))["pull_requests"]
    assert pull["observation_error_code"] is None
    assert "status_refresh_error_code" not in await _metadata(db_session, link_id)

    _answers(monkeypatch, httpx.Response(200, json=_PULL_OK), httpx.Response(403, json={}))
    await _caught_up(db_session, task_id)
    newer = FakeGitHub.payload(SHA_B, "2026-07-01T13:00:00Z")
    await _deliver_webhook(db_session, "new-head", _delivery_payload("synchronize", newer))
    metadata = await _metadata(db_session, link_id)
    assert metadata["head_sha"] == SHA_B and {"checks_error", "checks_error_code"}.isdisjoint(metadata)


async def test_a_rebound_link_keeps_no_failure_of_the_other_pull_request(db_session, task_factory, actor_factory,
                                                                         monkeypatch):
    task_id, link_id = await _linked(db_session, task_factory, actor_factory)
    _answers(monkeypatch, httpx.Response(401, json={}))
    await _caught_up(db_session, task_id)
    await ExternalLinkService(db_session).update(link_id, ExternalLinkUpdate(url=f"{REPO}/pull/40"))
    await db_session.commit()
    pull, = (await GitHubReconciliationService(db_session).view(task_id))["pull_requests"]
    assert (pull["state"], pull["observation_error_code"]) == ("unobserved", None)
    assert "status_refresh_error_code" not in await _metadata(db_session, link_id)


@pytest.mark.parametrize(("state", "shown", "code"), [("closed", "closed_unmerged", "closed_unmerged"),
                                                      ("open", "draft", "draft")])
async def test_the_draft_mark_counts_only_on_an_open_pull_request(db_session, task_factory, actor_factory, monkeypatch,
                                                                  state, shown, code):
    task_id, _ = await _linked(db_session, task_factory, actor_factory)
    _answers(monkeypatch, httpx.Response(200, json=FakeGitHub.payload(SHA_A, _LATER, state=state, draft=True)),
             httpx.Response(200, json={"check_runs": [{"status": "completed", "conclusion": "success"}]}))
    pull = await _caught_up(db_session, task_id)
    assert (pull["state"], pull["next_action_code"]) == (shown, code)


@pytest.mark.parametrize("observer", ["catch-up", "webhook"])
async def test_a_merged_pull_request_that_kept_the_draft_mark_is_merged(db_session, task_factory, actor_factory,
                                                                        monkeypatch, observer):
    from app.services.delivery_merge_gate import merge_hold

    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    await _merge_rule(db_session, project.id)
    await db_session.commit()
    task_id, link_id = task.id, link.id
    merged = FakeGitHub.payload(SHA_A, _LATER, state="closed", merged_at=_LATER, draft=True)
    if observer == "catch-up":
        _answers(monkeypatch, httpx.Response(200, json=merged))
        await GitHubReconciliationService(db_session).catch_up(task_id)
    else:
        await _deliver_webhook(db_session, "merged-draft", _delivery_payload("closed", merged))
    link = await db_session.get(ExternalLink, link_id, populate_existing=True)
    assert link.status == "merged" and link.github_merge_observation["merge_commit_sha"] == MERGE
    assert await merge_hold(db_session, await db_session.get(Task, task_id, populate_existing=True)) is None


_CHECKED = {"checks_sha": SHA_A, "checks_state": "success"}
_NEXT_CASES = [
    ("unobserved", None, {}, "unobserved", "Run catch-up to read the pull request from GitHub."),
    ("read-failed", "open", {"status_refresh_error": "GitHub returned 500"}, "read_failed",
     "GitHub could not be read; retry catch-up or check the GitHub token."),
    ("closed", "closed", {}, "closed_unmerged", "Closed without merging; reopen the pull request or replace the task."),
    ("another-head", "open", {"head": SHA_B}, "head_differs",
     "The head differs from the submitted commit; have the worker submit the current head, then request review."),
    ("draft", "draft", {}, "draft", "Mark the pull request ready for review."),
    ("checks-unread", "open", {}, "checks_unobserved", "Checks are not observed for the current head; run catch-up."),
    ("checks-failing", "open", {**_CHECKED, "checks_state": "failure"}, "checks_failing",
     "Fix the failing checks on the current head."),
    ("merged", "merged", {}, "merged",
     "Merged outside WorkChord; the independent verdict on the submitted commit is still required."),
    ("review-queued", "open", _CHECKED, "review_pending", "Review the submitted commit; the head matches it."),
    ("no-review", "open", _CHECKED, "assign_reviewer", "Assign an independent reviewer for the submitted commit."),
]


@pytest.mark.parametrize(("case", "status", "facts", "code", "sentence"), _NEXT_CASES,
                         ids=[row[0] for row in _NEXT_CASES])
async def test_each_next_action_has_its_key(db_session, task_factory, actor_factory, case, status, facts, code,
                                            sentence):
    task, link = await _delivery(db_session, task_factory, actor_factory, await _project(db_session))
    if status:
        _stored(link, status, **facts)
    if case == "review-queued":
        db_session.add(AgentTaskAssignment(task_id=task.id, actor_id=(await actor_factory(role="verifier")).id,
                                           purpose="verification", state="queued", task_version=task.version))
    await db_session.commit()
    pull, = (await GitHubReconciliationService(db_session).view(task.id))["pull_requests"]
    assert (pull["next_action_code"], pull["next_action"], pull["next_action_reads"]) == (code, sentence, None)


async def test_a_replaced_original_names_that_key(db_session, task_factory, actor_factory):
    project = await _project(db_session)
    original = (await _delivery(db_session, task_factory, actor_factory, project))[0].id
    replacement = (await _delivery(db_session, task_factory, actor_factory, project, submitted=SHA_B,
                                   pr_url=f"{REPO}/pull/58", number=58))[0].id
    db_session.add(TaskReplacement(project_id=project.id, original_task_id=original, replacement_task_id=replacement,
                                   reason="Unattributed work", owner_decision="Replace",
                                   base_commit_url=f"{REPO}/commit/{'0' * 40}"))
    await db_session.commit()
    pull, = (await GitHubReconciliationService(db_session).view(original))["pull_requests"]
    assert (pull["next_action_code"], pull["next_action"]) == (
        "replaced", f"Continue on replacement task {replacement}; this task is withdrawn.")


async def test_accepted_work_names_that_key(delivery_store):  # noqa: F811
    from tests.test_delivery_merge_prerequisites import accepted_with_pull_request

    factory, scenario, _ = delivery_store
    async with factory() as db:
        task_id, _ = await accepted_with_pull_request(db, scenario)
    async with factory() as db:
        view = await GitHubReconciliationService(db).view(task_id)
    assert view["accepted"] is True
    assert [(pull["next_action_code"], pull["next_action"]) for pull in view["pull_requests"]] == [
        ("accepted", "Accepted by the independent reviewer; nothing further.")]


@pytest.mark.parametrize(("status", "facts", "code"), [
    (None, {}, "unobserved"),
    ("open", {"status_refresh_error": "GitHub returned 500"}, "read_failed"),
    ("open", {}, "checks_unobserved"),
    ("merged", {}, "merged"),
], ids=["unobserved", "read-failed", "checks-unread", "merged"])
async def test_a_next_action_that_needs_a_read_names_why_none_is_made(
    db_session, task_factory, actor_factory, monkeypatch, status, facts, code,
):
    task, link = await _delivery(db_session, task_factory, actor_factory, await _project(db_session))
    if status:
        _stored(link, status, **facts)
    await db_session.commit()
    task_id = task.id
    for cause, environment in (("off", {"GITHUB_ANONYMOUS_READS": "false"}), ("demo", {"WORKCHORD_DEMO_MODE": "true"}),
                               (None, {"GITHUB_TOKEN": "dummy-read-token"})):
        _server(monkeypatch, environment)
        pull, = (await GitHubReconciliationService(db_session).view(task_id))["pull_requests"]
        assert (pull["next_action_code"], pull["next_action_reads"]) == (code, None if code == "merged" else cause)
