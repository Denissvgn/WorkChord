"""Concurrent webhook and catch-up observations record each closure and resolution once."""

from __future__ import annotations

import asyncio
import json
from datetime import date

import httpx
import pytest
import pytest_asyncio
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from app.authority import Authority, AuthorityError
from app.config import get_settings
from app.database_config import parse_database_configuration
from app.models.agent import TaskEvent
from app.models.calendar import Calendar
from app.models.external_link import ExternalLink
from app.models.identity import Principal, WorkspaceAuthorityState
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.task import Task
from app.models.task_status_log import TaskStatusLog
from app.routers.tasks import refresh_github_external_link, update_external_link
from app.schemas.external_link import ExternalLinkUpdate, TaskExternalLinkCreate
from app.schemas.github import GitHubStatusAutomationRuleCreate
from app.services.external_link_service import ExternalLinkService
from app.services.github_reconciliation_service import GitHubReconciliationService
from app.services.github_status_automation_service import GitHubStatusAutomationService
from app.services.github_status_service import GitHubStatusService
from app.services.upgrade_service import bootstrap_database_schema
from tests.support import AsyncBarrier
from tests.test_github_reconciliation import FakeGitHub, _deliver_webhook, _delivery_payload

REPO = "https://github.com/example/project"
HEAD = "a" * 40
MERGE = "c" * 40
CLOSED_AT = "2026-07-01T12:00:00Z"

pytestmark = pytest.mark.asyncio


@pytest_asyncio.fixture(params=[
    pytest.param("sqlite", marks=pytest.mark.sqlite),
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network]),
])
async def factory(request, configure_database, db_session_factory) -> async_sessionmaker[AsyncSession]:
    if request.param == "sqlite":
        yield db_session_factory
        return
    postgres_database = request.getfixturevalue("postgres_database")
    configure_database(postgres_database.url)
    bootstrap_database_schema()
    configuration = parse_database_configuration(get_settings())
    options = configuration.async_engine_kwargs()
    options.update(pool_size=6, max_overflow=0)
    engine: AsyncEngine = create_async_engine(configuration.async_url, **options)
    try:
        yield async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    finally:
        await engine.dispose()
        get_settings.cache_clear()


def _pull(number: int, *, merged: bool) -> dict:
    return {
        "number": number, "title": "Add export", "state": "closed", "draft": False, "merged": merged,
        "merged_at": CLOSED_AT if merged else None, "closed_at": CLOSED_AT, "updated_at": CLOSED_AT,
        "merge_commit_sha": MERGE, "head": {"sha": HEAD, "ref": "feature"},
        "html_url": f"{REPO}/pull/{number}", "base": {"ref": "main", "repo": {"full_name": "example/project"}},
    }


def _session(factory, project_id: int) -> AsyncSession:
    db = factory()
    db.info["authority"] = Authority(None, "human", projects={project_id: "manager"})
    return db


async def _seed(factory, number: int, *, target_branch: str | None = "main") -> tuple[int, int, int]:
    """An open pull request linked to a task, as the last observation left it."""
    async with factory() as db:
        project = Project(name=f"Race project {number}")
        calendar = Calendar(name=f"Race calendar {number}", year=2026)
        db.add_all([project, calendar])
        await db.flush()
        iteration = Iteration(name=f"Race iteration {number}", start_date=date(2026, 7, 1),
                              end_date=date(2026, 7, 14), calendar_id=calendar.id, project_id=project.id)
        db.add(iteration)
        await db.flush()
        task = Task(title=f"Race task {number}", iteration_id=iteration.id, project_id=project.id, status="active")
        db.add(task)
        await db.flush()
        if target_branch:
            await GitHubStatusAutomationService(db).create_rule(GitHubStatusAutomationRuleCreate(
                name="Implement on merge", github_event_type="github_pr_merged", enabled=True, project_id=project.id,
                target_branch=target_branch, from_status="active", target_status="resolved",
            ))
        db.info["authority"] = Authority(None, "human", projects={project.id: "manager"})
        link = await ExternalLinkService(db).create_task_github_link(task.id, f"{REPO}/pull/{number}", commit=False)
        link.status = "open"
        await db.commit()
        return project.id, task.id, link.id


def _transport(pull: dict, barrier: AsyncBarrier) -> httpx.MockTransport:
    async def respond(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/check-runs"):
            # Every racer has fetched the pull request and read nothing locked yet.
            await barrier.wait()
            return httpx.Response(200, json={"total_count": 0, "check_runs": []})
        return httpx.Response(200, json=pull)

    return httpx.MockTransport(respond)


async def _catch_up(factory, project_id: int, link_id: int, pull: dict, barrier: AsyncBarrier) -> None:
    async with _session(factory, project_id) as db:
        service = GitHubStatusService(db, transport=_transport(pull, barrier))
        await service.refresh_pull_request_status(link_id)


async def _webhook(factory, pull: dict, barrier: AsyncBarrier, delivery_id: str):
    async with factory() as db:
        await barrier.wait()
        return await _deliver_webhook(db, delivery_id, _delivery_payload("closed", pull))


async def _closure_events(factory, task_id: int) -> list[str]:
    async with factory() as db:
        rows = await db.scalars(select(TaskEvent.event_type).where(
            TaskEvent.task_id == task_id, TaskEvent.event_type.in_(["github_pr_merged", "github_pr_closed"])))
        return list(rows.all())


async def _assert_resolution(factory, task_id: int, merged: bool) -> None:
    async with factory() as db:
        task = await db.get(Task, task_id)
        status_logs = (await db.scalars(select(TaskStatusLog).where(TaskStatusLog.task_id == task_id))).all()
        assert task.status == ("resolved" if merged else "active")
        assert (task.accepted_at, task.accepted_version, task.accepted_by_principal_id) == (None, None, None)
        assert [(log.from_status, log.to_status) for log in status_logs] == ([("active", "resolved")] if merged else [])


@pytest.mark.parametrize(("replacement_time", "source", "historical"), [
    pytest.param("11:00", "webhook", False, id="earlier-webhook"),
    pytest.param("11:00", "refresh", False, id="earlier-refresh"),
    pytest.param("11:00", "catch-up", False, id="earlier-catch-up"),
    pytest.param("12:00", "webhook", False, id="equal-webhook"),
    pytest.param("13:00", "webhook", False, id="later-webhook"),
    pytest.param("11:00", "webhook", True, id="historical-webhook"),
    pytest.param("11:00", "catch-up", True, id="historical-catch-up"),
])
async def test_retargeted_pull_uses_its_own_observations(factory, monkeypatch, replacement_time, source, historical):
    project_id, task_id, link_id = await _seed(factory, 51)
    fake = FakeGitHub()

    async def from_runtime(cls, db):
        return cls(db, transport=fake.transport())

    monkeypatch.setattr(GitHubStatusService, "from_runtime", classmethod(from_runtime))
    former = _pull(51, merged=True)
    sibling = _pull(53, merged=True)
    fake.pulls[53] = FakeGitHub.payload(HEAD, "2026-07-01T10:00:00Z", number=53)
    former_delivery = _delivery_payload("closed", former)
    async with _session(factory, project_id) as db:
        links = ExternalLinkService(db)
        sibling_id = (await links.create_task_github_link(task_id, f"{REPO}/pull/53")).id
        await update_external_link(link_id, {"metadata_json": {"note": "Release checklist"}}, links)
        observed = await _deliver_webhook(db, "former-merge", former_delivery)
        assert [result.outcome for result in observed.automation_results] == ["skipped"]
        original = links.link_to_response(await links.get_by_id(link_id))
        assert original.status == "merged"

    equivalent_url = "https://github.com:443/Example/Project/pull/051/files?view=split"
    async with factory() as db:
        db.info["authority"] = Authority(None, "human", projects={project_id: "viewer"})
        with pytest.raises(AuthorityError):
            await update_external_link(link_id, {"url": f"{REPO}/pull/52"}, ExternalLinkService(db))

    async with _session(factory, project_id) as db:
        links = ExternalLinkService(db)
        equivalent = await update_external_link(link_id, {
            "url": equivalent_url, "status": original.status, "metadata_json": {"note": "Release checklist"},
        }, links)
        assert equivalent.status == original.status and equivalent.metadata_json == original.metadata_json
        assert (await links.get_by_id(link_id)).github_merge_observation["external_key"] == "example/project#51"
        duplicate = await _deliver_webhook(db, "former-merge", former_delivery)
        assert duplicate.ignored_reason == "duplicate_delivery"
        assert await _closure_events(factory, task_id) == ["github_pr_merged"]

        replacement_url = f"{REPO}/pull/52"
        if historical:
            # A row edited before the current binding reset still has the former provider cache.
            link = await links.get_by_id(link_id)
            link.url = "github.com/Example/Project/pull/052"
            link.github_merge_observation = None
            await db.commit()
            edited = links.link_to_response(link)
        else:
            edit = {"url": replacement_url}
            if source == "refresh":
                edit.update(status=equivalent.status, metadata_json=equivalent.metadata_json)
            edited = await update_external_link(link_id, edit, links)
            assert edited.external_key == "example/project#52"
        assert edited.status is None
        assert edited.metadata_json["note"] == "Release checklist"
        assert edited.metadata_json["number"] == 52
        assert set(edited.metadata_json).isdisjoint({
            "merged", "base_ref", "merge_commit_sha", "github_updated_at", "observed_at", "webhook_delivery_id",
        })

    async with _session(factory, project_id) as db:
        reconciliation = GitHubReconciliationService(db)
        view = await reconciliation.view(task_id)
        replacement_view, sibling_view = view["pull_requests"]
        assert [replacement_view["link_id"], sibling_view["link_id"]] == [link_id, sibling_id]
        assert (replacement_view["state"], replacement_view["target_branch"], replacement_view["merge_commit_sha"],
                replacement_view["observed_at"]) == ("unobserved", None, None, None)
        assert not (await _deliver_webhook(db, "former-merge", former_delivery)).matched
        assert (await db.get(ExternalLink, link_id)).github_merge_observation is None

        updated_at = f"2026-07-01T{replacement_time}:00Z"
        replacement = _pull(52, merged=True)
        replacement["updated_at"] = replacement["merged_at"] = replacement["closed_at"] = updated_at
        replacement["head"]["sha"] = "d" * 40
        if replacement_time != "13:00":
            replacement["merge_commit_sha"] = "e" * 40

        if not historical:
            # An open GitHub pull may report a provisional test-merge SHA.
            fake.pulls[52] = FakeGitHub.payload("d" * 40, "2026-07-01T10:30:00Z", number=52)
            fake.pulls[52]["base"]["ref"] = "release"
            opened = await reconciliation.catch_up(task_id)
            pull = opened["pull_requests"][0]
            assert (pull["state"], pull["target_branch"], pull["merge_commit_sha"]) == ("open", "release", None)
            assert pull["observed_at"] is not None and pull["observation_source"] == "refresh"
            link = await db.get(ExternalLink, link_id, populate_existing=True)
            assert link.metadata_json["github_updated_at"] == "2026-07-01T10:30:00Z"
            assert link.github_merge_observation is None

        fake.pulls[52] = replacement
        if source == "webhook":
            received = await _deliver_webhook(db, "replacement-merge", _delivery_payload("closed", replacement))
            assert received.ignored_reason is None
            assert [result.outcome for result in received.automation_results] == ["skipped"]
        elif source == "refresh":
            refreshed = await refresh_github_external_link(
                link_id, await GitHubStatusService.from_runtime(db), ExternalLinkService(db),
            )
            assert refreshed.status == "merged"
        else:
            assert (await reconciliation.catch_up(task_id))["task_status"] == "active"
    await _assert_resolution(factory, task_id, False)

    async with _session(factory, project_id) as db:
        reconciliation = GitHubReconciliationService(db)
        view = await reconciliation.view(task_id)
        pull = view["pull_requests"][0]
        assert (pull["state"], pull["target_branch"], pull["merge_commit_sha"], pull["observed_head_sha"]) == (
            "merged", "main", replacement["merge_commit_sha"], replacement["head"]["sha"],
        )
        assert pull["observed_at"] is not None and pull["merged_at"] == updated_at
        link = await db.get(ExternalLink, link_id)
        if not historical:
            assert link.external_key == "example/project#52"
        assert link.metadata_json["github_updated_at"] == updated_at
        assert link.metadata_json["note"] == "Release checklist"
        assert link.github_merge_observation == {
            "external_key": "example/project#52", "base_ref": "main", "merge_commit_sha": replacement["merge_commit_sha"],
        }

        fake.pulls[53] = sibling
        sibling_delivery = _delivery_payload("closed", sibling)
        resolved = await _deliver_webhook(db, "sibling-merge", sibling_delivery)
        assert [result.outcome for result in resolved.automation_results] == ["applied"]
        await _deliver_webhook(db, "sibling-merge", sibling_delivery)
        await _deliver_webhook(db, "replacement-merge", _delivery_payload("closed", replacement))
        await refresh_github_external_link(link_id, await GitHubStatusService.from_runtime(db), ExternalLinkService(db))
        for _ in range(2):
            view = await reconciliation.catch_up(task_id)
            assert (view["task_status"], view["accepted"]) == ("resolved", False)

    await _assert_resolution(factory, task_id, True)
    assert await _closure_events(factory, task_id) == ["github_pr_merged"] * 3


@pytest.mark.parametrize("merged", [True, False], ids=["merge", "unmerged-closure"])
async def test_two_racing_catch_ups_record_the_closure_once(factory, merged) -> None:
    for round_number in range(3):
        project_id, task_id, link_id = await _seed(factory, 100 + round_number)
        pull = _pull(100 + round_number, merged=merged)
        barrier = AsyncBarrier(2)
        await asyncio.gather(
            _catch_up(factory, project_id, link_id, pull, barrier),
            _catch_up(factory, project_id, link_id, pull, barrier),
        )
        expected = "github_pr_merged" if merged else "github_pr_closed"
        assert await _closure_events(factory, task_id) == [expected]
        async with factory() as db:
            assert (await db.get(ExternalLink, link_id)).status == ("merged" if merged else "closed")
        await _assert_resolution(factory, task_id, merged)


@pytest.mark.parametrize("merged", [True, False], ids=["merge", "unmerged-closure"])
async def test_a_catch_up_racing_the_closure_webhook_records_the_closure_once(factory, merged) -> None:
    for round_number in range(4):
        number = 200 + round_number
        project_id, task_id, link_id = await _seed(factory, number)
        pull = _pull(number, merged=merged)
        barrier = AsyncBarrier(2)
        racers = [
            _catch_up(factory, project_id, link_id, pull, barrier),
            _webhook(factory, pull, barrier, f"delivery-{number}"),
        ]
        # Start either side first so both lock orders are exercised.
        await asyncio.gather(*(racers if round_number % 2 == 0 else reversed(racers)))
        expected = "github_pr_merged" if merged else "github_pr_closed"
        assert await _closure_events(factory, task_id) == [expected]
        async with factory() as db:
            assert (await db.get(ExternalLink, link_id)).status == ("merged" if merged else "closed")
        # A redelivery of the same closure adds nothing either.
        await _webhook(factory, pull, AsyncBarrier(1), f"delivery-{number}")
        assert await _closure_events(factory, task_id) == [expected]
        await _assert_resolution(factory, task_id, merged)


async def test_batch_catch_up_racing_second_link_webhook_resolves_once(factory, monkeypatch) -> None:
    project_id, task_id, _ = await _seed(factory, 300)
    async with _session(factory, project_id) as db:
        await ExternalLinkService(db).create_task_github_link(task_id, f"{REPO}/pull/301")
    first, second = _pull(300, merged=True), _pull(301, merged=True)
    barrier = AsyncBarrier(2)

    async def respond(request):
        if request.url.path.endswith("/check-runs"):
            return httpx.Response(200, json={"check_runs": []})
        if request.url.path.endswith("/301"):
            await barrier.wait()
            return httpx.Response(200, json=second)
        return httpx.Response(200, json=first)

    async def from_runtime(cls, db):
        return GitHubStatusService(db, transport=httpx.MockTransport(respond))

    monkeypatch.setattr(GitHubStatusService, "from_runtime", classmethod(from_runtime))
    async with _session(factory, project_id) as db:
        await asyncio.gather(
            GitHubReconciliationService(db).catch_up(task_id),
            _webhook(factory, second, barrier, "second-link"),
        )
    assert await _closure_events(factory, task_id) == ["github_pr_merged"] * 2
    await _assert_resolution(factory, task_id, True)


SHARED_PR = 400
SHARED_DELIVERY = "shared-pr-merge"


async def _shared_pull(factory, branches=("main", "main")):
    async with factory() as db:
        principal = Principal(kind="system", display_name="Fixture GitHub operator")
        db.add(principal)
        await db.flush()
        db.add(WorkspaceAuthorityState(id=1, operator_principal_id=principal.id))
        await db.commit()
    return [await _seed(factory, SHARED_PR, target_branch=branch) for branch in branches]


async def _assert_shared_merge(factory, tasks, resolutions):
    for (_, task_id, _), resolved in zip(tasks, resolutions, strict=True):
        await _assert_resolution(factory, task_id, resolved)
        assert await _closure_events(factory, task_id) == ["github_pr_merged"]
    async with factory() as db:
        audit, = (await db.scalars(select(TaskEvent).where(TaskEvent.idempotency_key == SHARED_DELIVERY))).all()
        assert (audit.event_type, audit.task_id) == ("github_merge_delivery", None)
        audit_payload = json.loads(audit.payload)
        assert audit_payload["source"] == "github_webhook"
        assert set(audit_payload["external_link_ids"]) == {link_id for _, _, link_id in tasks}
        for _, _, link_id in tasks:
            link = await db.get(ExternalLink, link_id)
            assert link.status == "merged"
            assert link.github_merge_observation == {
                "external_key": f"example/project#{SHARED_PR}", "base_ref": "main", "merge_commit_sha": MERGE,
            }


@pytest.mark.parametrize(("branches", "extra_pull", "resolutions"), [
    pytest.param((None, "main"), False, (False, True), id="eligible-second"),
    pytest.param(("main", "main"), False, (True, True), id="both-eligible"),
    pytest.param(("release", "main"), False, (False, True), id="different-targets"),
    pytest.param(("main", "main"), True, (False, True), id="other-open-pull"),
])
async def test_shared_pull_merge_evaluates_each_tasks_own_project(factory, branches, extra_pull, resolutions):
    tasks = await _shared_pull(factory, branches)
    project_id, task_id, first_link_id = tasks[0]
    second_project_id, _, second_link_id = tasks[1]
    async with _session(factory, second_project_id) as db:
        await ExternalLinkService(db).update(second_link_id, ExternalLinkUpdate(
            url=f"https://github.com:443/example//project/pull/0{SHARED_PR}/files",
            external_key=None, metadata_json={},
        ))
    async with _session(factory, project_id) as db:
        # A generic GitHub issue with the same key cannot receive PR evidence.
        links = ExternalLinkService(db)
        issue = await links.create_task_link(task_id, TaskExternalLinkCreate(
            provider="github", url=f"{REPO}/issues/{SHARED_PR}", external_key=f"example/project#{SHARED_PR}",
        ))
        if extra_pull:
            other = await links.create_task_github_link(task_id, f"{REPO}/pull/{SHARED_PR + 1}")
            opened = {**_pull(SHARED_PR + 1, merged=False), "state": "open", "closed_at": None}
            await _deliver_webhook(db, "other-pull-opened", _delivery_payload("opened", opened))
            assert other.status == "open"
        assert first_link_id < tasks[1][2]

    receipt = await _webhook(factory, _pull(SHARED_PR, merged=True), AsyncBarrier(1), SHARED_DELIVERY)
    assert receipt.matched and receipt.ignored_reason is None
    await _assert_shared_merge(factory, tasks, resolutions)
    assert receipt.task_id is None and receipt.external_link_id is None
    async with factory() as db:
        assert (await db.get(ExternalLink, issue.id)).github_merge_observation is None
        if extra_pull:
            assert (await db.get(ExternalLink, other.id)).status == "open"


async def test_shared_pull_merge_redelivery_skips_all_recorded_links(factory):
    tasks = await _shared_pull(factory)
    pull = _pull(SHARED_PR, merged=True)
    await _webhook(factory, pull, AsyncBarrier(1), SHARED_DELIVERY)
    async with factory() as db:
        versions = [(await db.get(Task, task_id)).version for _, task_id, _ in tasks]
    repeat = await _webhook(factory, pull, AsyncBarrier(1), SHARED_DELIVERY)
    assert repeat.matched and repeat.ignored_reason == "duplicate_delivery" and repeat.automation_results == []
    await _assert_shared_merge(factory, tasks, (True, True))
    async with factory() as db:
        assert [(await db.get(Task, task_id)).version for _, task_id, _ in tasks] == versions


async def test_shared_pull_merge_retry_recovers_link_missing_from_legacy_receipt(factory):
    ((_, first_task_id, _),) = await _shared_pull(factory, (None,))
    pull = _pull(SHARED_PR, merged=True)
    await _webhook(factory, pull, AsyncBarrier(1), SHARED_DELIVERY)
    async with factory() as db:
        # Persist the older receipt format on the genuine first observation.
        audit = await db.scalar(select(TaskEvent).where(TaskEvent.idempotency_key == SHARED_DELIVERY))
        closure = await db.scalar(select(TaskEvent).where(TaskEvent.task_id == first_task_id,
                                                        TaskEvent.event_type == "github_pr_merged"))
        closure.idempotency_key = SHARED_DELIVERY
        await db.delete(audit)
        await db.commit()

    project_id, second_task_id, second_link_id = await _seed(factory, SHARED_PR)
    async with _session(factory, project_id) as db:
        # Generic links may have an unnormalized PR URL and no external key.
        await ExternalLinkService(db).update(second_link_id, ExternalLinkUpdate(
            url=f"https://github.com/example//project/pull/0{SHARED_PR}/files", external_key=None, metadata_json={},
        ))
    recovered = await _webhook(factory, pull, AsyncBarrier(1), SHARED_DELIVERY)
    assert recovered.ignored_reason is None
    repeated = await _webhook(factory, pull, AsyncBarrier(1), SHARED_DELIVERY)
    assert repeated.ignored_reason == "duplicate_delivery"
    await _assert_resolution(factory, first_task_id, False)
    await _assert_resolution(factory, second_task_id, True)
    for task_id in (first_task_id, second_task_id):
        assert await _closure_events(factory, task_id) == ["github_pr_merged"]
    async with factory() as db:
        audit, = (await db.scalars(select(TaskEvent).where(TaskEvent.idempotency_key == SHARED_DELIVERY))).all()
        assert (audit.event_type, audit.task_id) == ("github_pr_merged", first_task_id)


async def test_shared_pull_merge_rolls_back_all_links_and_can_retry(factory, monkeypatch):
    tasks = await _shared_pull(factory)
    pull = _pull(SHARED_PR, merged=True)
    original = GitHubStatusAutomationService.apply_merge_rules
    applied = []

    async def fail_on_second(service, *, task_id, **kwargs):
        results = await original(service, task_id=task_id, **kwargs)
        assert [result.outcome for result in results] == ["applied"]
        applied.append(task_id)
        if len(applied) == 2:
            raise RuntimeError("injected after both merge transitions")
        return results

    with monkeypatch.context() as patch:
        patch.setattr(GitHubStatusAutomationService, "apply_merge_rules", fail_on_second)
        with pytest.raises(RuntimeError, match="injected after both merge transitions"):
            await _webhook(factory, pull, AsyncBarrier(1), SHARED_DELIVERY)
    assert set(applied) == {task_id for _, task_id, _ in tasks}
    async with factory() as db:
        assert await db.scalar(select(TaskEvent.id).where(TaskEvent.idempotency_key == SHARED_DELIVERY)) is None
        for _, task_id, link_id in tasks:
            link = await db.get(ExternalLink, link_id)
            assert link.status == "open" and link.github_merge_observation is None
            assert await _closure_events(factory, task_id) == []
            await _assert_resolution(factory, task_id, False)
    await _webhook(factory, pull, AsyncBarrier(1), SHARED_DELIVERY)
    await _assert_shared_merge(factory, tasks, (True, True))


async def test_shared_pull_merge_races_catch_up_and_duplicate_delivery(factory):
    tasks = await _shared_pull(factory)
    project_id, _, link_id = tasks[1]
    pull = _pull(SHARED_PR, merged=True)
    barrier = AsyncBarrier(3)
    _, first, second = await asyncio.gather(
        _catch_up(factory, project_id, link_id, pull, barrier),
        _webhook(factory, pull, barrier, SHARED_DELIVERY),
        _webhook(factory, pull, barrier, SHARED_DELIVERY),
    )
    assert [receipt.ignored_reason for receipt in (first, second)].count("duplicate_delivery") == 1
    await _assert_shared_merge(factory, tasks, (True, True))
