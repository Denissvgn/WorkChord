"""A begun attempt stays valid across recorded updates of its linked pull request, and across nothing else."""

import asyncio
from contextlib import asynccontextmanager
from contextvars import ContextVar
from datetime import timedelta
import json
from types import SimpleNamespace

import httpx
import pytest
from sqlalchemy import delete, event, func, select, update
from sqlalchemy.util import await_only

from app.authority import Authority
from app.commands import command_transaction
from app.config import get_settings
from app.main import app
from app.models.agent import AgentIdempotencyRecord, AgentRun, AgentTaskAssignment, TaskEvent
from app.models.capacity import PlanningState
from app.models.delivery_dependency import DeliveryDependency
from app.models.external_link import ExternalLink
from app.models.github import GitHubStatusAutomationRule
from app.models.task import Task
from app.schemas.external_link import ExternalLinkUpdate
from app.schemas.task import TaskUpdate
from app.schemas.task_brief import BriefCriterion, TaskBrief
from app.services import live_attempt
from app.services.delivery_evidence import delivery_evidence
from app.services.external_link_service import ExternalLinkService
from app.services.github_status_service import FetchedPullRequest, GitHubStatusService
from app.services.review_provenance import _submission_candidate
from app.services.task_brief_service import TaskBriefService
from app.services.task_service import TaskService
from app.utils.github_links import parse_github_url
from app.utils.time import utc_now
from tests import test_team_pm_dispatch
from tests.test_github_reconciliation import FakeGitHub, _deliver_webhook, _delivery_payload
from tests.test_planning_only_edit_fence import (
    BEGIN, DISPATCH, RECOVERY, RENEW, SUBMIT, VERDICT, WORK, dispatch_and_begin, team_scope,
)
from tests.test_review_provenance_transports import databases, fence
from tests.test_team_pm_recovery import recovery_api

db_session_factory = test_team_pm_dispatch.db_session_factory
transports = pytest.mark.parametrize("transport", ["rest", "mcp"])
pytestmark = pytest.mark.usefixtures("deployed_agent_skill_release")

FAIL = ("agent_fail_my_work", "/api/agent/me/work/fail")
DISCOVER = ("agent_report_discovery", "/api/agent/discoveries")
REPO = "https://github.com/example/project"
PULL = f"{REPO}/pull/39"
OLD, NEW, NEWER, OTHER = "a" * 40, "b" * 40, "c" * 40, "d" * 40
SCOPE_CHANGED = "scope changed"
OPERATOR_KEY = "operator-key-of-this-test-module"
OTHER_BRIEF = TaskBrief(goal="Write other notes", scope="More", verification="Read them",
                        acceptance_criteria=[BriefCriterion(id="other", text="Other notes exist")])
# Which of two racing requests the running code belongs to.
RACER = ContextVar("racer", default=None)


class Attempt:
    """One attempt in a managed project with strict review, and the ways its task can change."""

    def __init__(self, scope, call, factory):
        self.scope, self.call, self.factory = scope, call, factory
        self.task_id, self.receipt, self.minute = scope.task.id, None, 0
        self.model = f"runtime-{scope.member.default_model_binding_key}"

    @asynccontextmanager
    async def server(self):
        """One committed server command, with the authority of a workspace operator."""
        async with self.factory() as session, command_transaction(session):
            session.info["authority"] = Authority(self.scope.system, "system", workspace_role="operator")
            yield session

    def body(self, **values):
        return {**fence(self.receipt), **values}

    def submission(self, head, **values):
        return self.body(**{"summary": "Revised notes", "evidence": {"check": "repeated"}, "observed_model": self.model,
                            "commit_url": f"{REPO}/commit/{head}", "pr_url": PULL, **values})

    async def renew(self, key="renew", error=None, **values):
        return await self.call(*RENEW, self.scope.wk, payload=self.body(**values), receipt=key, error=error)

    async def submit(self, head, key="submit-rework", error=None, **values):
        return await self.call(*SUBMIT, self.scope.wk, payload=self.submission(head, **values), receipt=key, error=error)

    async def work(self):
        return await self.call(*WORK, self.scope.wk)

    async def begin(self, key):
        queue = await self.work()
        self.receipt = await self.call(*BEGIN, self.scope.wk, receipt=key, payload={
            "assignment_id": queue["next"]["assignment"]["id"], "queue_revision": queue["queue_revision"],
            "model": self.model})

    async def reject(self):
        """Submit the first head, which links the pull request, and begin the rework of its rejection."""
        submitted = await self.submit(OLD, key="submit-first")
        review = await self.call(*DISPATCH, self.scope.pk, receipt="assign-review", payload={
            "actor_id": self.scope.reviewer.id, "task_id": self.task_id, "purpose": "verification",
            "reviewer_profile_id": self.scope.reviewer.profile_id,
            "expected_task_version": submitted["task"]["version"]})
        await self.call(*VERDICT, self.scope.rk, receipt="reject", payload={
            "assignment_id": review["id"], "verdict": "reject", "reason": "Clarify the example",
            "rework_actor_id": self.scope.worker.id, "evidence": {"issue": "unclear"},
            "observed_model": f"runtime-{self.scope.verifier.default_model_binding_key}",
            "reviewed_candidate_digest": review["review_selection"]["candidate"]["digest"],
            "expected_task_version": submitted["task"]["version"]})
        await self.begin("begin-rework")

    def pull(self, head, **values):
        self.minute += 1
        return FakeGitHub.payload(head, f"2026-07-01T10:{self.minute:02}:00Z", **values)

    async def deliver(self, pull, action="synchronize"):
        async with self.factory() as session:
            return await _deliver_webhook(session, f"delivery-{self.minute}", _delivery_payload(action, pull))

    async def recorded_changes(self, delivery_id):
        """How often one GitHub delivery changed the task."""
        async with self.factory() as session:
            payloads = await session.scalars(select(TaskEvent.payload).where(
                TaskEvent.task_id == self.task_id, TaskEvent.event_type == "task_context_changed"))
            return sum(json.loads(payload)["details"].get("delivery_id") == delivery_id for payload in payloads)

    async def saved(self, key):
        """The brief's goal, the assignment's state and how many receipts the command key has."""
        async with self.factory() as session:
            task = await session.get(Task, self.task_id)
            assignment = await session.get(AgentTaskAssignment, self.receipt["assignment"]["id"])
            receipts = await session.scalar(select(func.count()).select_from(AgentIdempotencyRecord)
                                            .where(AgentIdempotencyRecord.idempotency_key == key))
            return (task.brief or {}).get("goal"), assignment.state, receipts

    async def update(self, head, action="synchronize", **values):
        """GitHub reports the linked pull request; WorkChord records it."""
        result = await self.deliver(self.pull(head, **values), action)
        assert result.matched and result.ignored_reason is None

    async def refresh(self, *links, fake):
        """What a manual refresh or a catch-up does: the server itself reads GitHub."""
        async with self.factory() as session:
            session.info["authority"] = Authority(self.scope.system, "system", workspace_role="operator")
            service = GitHubStatusService(session, transport=fake.transport())
            read = [await service.fetch_pull_request(link) for link in links]
            await service.record_fetched_pull_requests(self.task_id, read)

    async def link(self, number=39):
        async with self.server() as session:
            created = await ExternalLinkService(session).create_task_github_link(self.task_id, f"{REPO}/pull/{number}")
            return created.id

    async def pull_link(self):
        async with self.factory() as session:
            return await session.scalar(select(ExternalLink.id).where(
                ExternalLink.entity_id == self.task_id, ExternalLink.url == PULL))

    async def pull_links(self):
        async with self.factory() as session:
            return (await session.scalars(select(ExternalLink.id).where(
                ExternalLink.entity_id == self.task_id, ExternalLink.url.like("%/pull/%")).order_by(ExternalLink.id))).all()

    async def last_change(self, replace=None):
        async with self.factory() as session:
            event = await session.scalar(select(TaskEvent).where(
                TaskEvent.task_id == self.task_id, TaskEvent.event_type == "task_context_changed"
            ).order_by(TaskEvent.id.desc()).limit(1))
            if replace is not None:
                event.payload = json.dumps(replace)
                await session.commit()
            return json.loads(event.payload)

    async def catch_up(self, key):
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001") as client:
            return await client.post(f"/api/tasks/{self.task_id}/github-reconciliation/catch-up",
                                     headers={"X-Agent-API-Key": key})

    async def state(self):
        async with self.factory() as session:
            task = await session.get(Task, self.task_id)
            runs = (await session.scalars(select(AgentRun).where(AgentRun.task_id == self.task_id))).all()
            return SimpleNamespace(version=task.version, status=task.status, expiry=task.claim_expires_at,
                                   runs=sorted((run.id, run.status) for run in runs))

    async def refused(self, error=SCOPE_CHANGED):
        """Every worker command is refused and nothing changes."""
        before = await self.state()
        await self.renew(key="refused-renew", error=error)
        await self.submit(NEW, key="refused-submit", error=error)
        await self.renew(key="refused-current", error=error, expected_task_version=before.version)
        await self.submit(NEW, key="refused-submit-current", error=error, expected_task_version=before.version)
        await self.call(*FAIL, self.scope.wk, receipt="refused-fail", error=error, payload=self.body(
            status="failed", error="Stopped", evidence={"reason": "stopped"}, observed_model=self.model))
        assert vars(await self.state()) == vars(before)


@asynccontextmanager
async def started(db, factory, task_factory, team_member_factory, monkeypatch, transport="rest", *, rework=True,
                  linked=None, brief=None, recorded=None, state="open"):
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "managed")
    monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "shadow")
    get_settings.cache_clear()
    scope = await team_scope(db, task_factory, team_member_factory)
    async with recovery_api(transport, factory, monkeypatch) as call:
        attempt = Attempt(scope, call, factory)
        if linked:
            await attempt.link(linked)
        if recorded:
            # Known before the attempt begins, and not updated during it.
            values = UPDATED_STATES[state]
            await attempt.deliver(attempt.pull(recorded, number=linked, **values), "closed" if values else "synchronize")
        if brief:
            async with attempt.server() as session:
                task = await TaskService(session).get_by_id(attempt.task_id)
                await TaskBriefService(session).apply_brief(task, brief, enforce=False)
        await db.refresh(scope.task)
        _, attempt.receipt = await dispatch_and_begin(call, scope)
        if rework:
            await attempt.reject()
        yield attempt


@pytest.fixture
def attempt(db_session, db_session_factory, task_factory, team_member_factory, monkeypatch):
    def start(transport="rest", **options):
        return started(db_session, db_session_factory, task_factory, team_member_factory, monkeypatch, transport, **options)
    return start


@databases
@transports
@pytest.mark.parametrize("when", ["before_renewal", "before_submission", "several"])
async def test_rework_continues_after_pull_request_updates(attempt, transport, when):
    async with attempt(transport) as work:
        first = work.receipt["task"]["version"]
        updates = 1
        await work.update(NEW)
        if when == "several":
            await work.update(NEWER, "edited")
            await work.update(NEW)
            updates = 3
        assert (await work.state()).version == first + updates
        # The queue shows the attempt as current and carries the new version; the PM has nothing to recover.
        queue = await work.work()
        assert queue["state"] == "resume" and queue["current"]["task"]["version"] == first + updates
        assert queue["current"]["blocker_codes"] == []
        recovery = await work.call(*RECOVERY, work.scope.pk)
        assert all(item["task"]["id"] != work.task_id for item in recovery["items"])
        if when != "before_submission":
            # The worker still names the version it began with and learns the new one from the receipt.
            work.receipt = await work.renew()
            assert work.receipt["task"]["version"] == work.receipt["assignment"]["task_version"] == first + updates + 1
            await work.update(NEW, "edited")
        done = await work.submit(NEW)
        assert done["task"]["status"] == "resolved" and done["assignment"]["state"] == "fulfilled"
        assert done["run"]["id"] == work.receipt["run"]["id"] and done["run"]["status"] == "succeeded"
        assert done["task"]["version"] == (await work.state()).version
        # The attempt was never restarted: the first run and this one are all there is.
        assert len((await work.state()).runs) == 2


@databases
async def test_only_a_version_since_the_last_receipt_is_accepted(attempt):
    async with attempt() as work:
        first = work.receipt["task"]["version"]
        await work.update(NEW)
        await work.renew(key="too-old", expected_task_version=first - 1, error="version")
        await work.renew(key="ahead", expected_task_version=first + 2, error="version")
        renewed = await work.renew(expected_task_version=first + 1)
        assert renewed["task"]["version"] == first + 2
        await work.update(NEW, "edited")
        # The renewal replaced the first version, so that one no longer names this attempt's state.
        await work.renew(key="replaced", error="version")
        await work.submit(NEW, key="replaced-submit", error="version")
        work.receipt = renewed
        await work.submit(NEW)


async def change_title(work, session):
    await TaskService(session).update(work.task_id, TaskUpdate(title="Write other notes"), commit=False)


async def change_priority(work, session):
    await TaskService(session).update(work.task_id, TaskUpdate(priority=1), commit=False)


async def change_brief(work, session):
    task = await TaskService(session).get_by_id(work.task_id)
    await TaskBriefService(session).apply_brief(task, OTHER_BRIEF, enforce=False)


async def create_link(work, session):
    await ExternalLinkService(session).create_task_github_link(work.task_id, f"{REPO}/pull/40")


async def update_link(work, session):
    await ExternalLinkService(session).update(await work.pull_link(), ExternalLinkUpdate(title="Renamed"))


async def delete_link(work, session):
    await ExternalLinkService(session).delete_link(await work.pull_link())


async def unexplained(work, session):
    task = await TaskService(session).get_by_id(work.task_id)
    await TaskService(session).reserve_task_version(task, task.version)


CHANGES = [change_title, change_priority, change_brief, create_link, update_link, delete_link, unexplained]


@databases
@pytest.mark.parametrize("mixed", [False, True], ids=["alone", "mixed"])
@pytest.mark.parametrize("change", CHANGES, ids=lambda change: change.__name__)
async def test_every_other_change_still_stops_the_attempt(attempt, change, mixed):
    async with attempt() as work:
        if mixed:
            await work.update(NEW)
        async with work.server() as session:
            await change(work, session)
        if mixed and change is not delete_link:
            await work.update(NEW, "edited")
        await work.refused()
        queue = await work.work()
        assert queue["state"] == "attention_required"
        assert f"assignment_{work.receipt['assignment']['id']}_task_version_stale" in queue["recovery_codes"]


@databases
@pytest.mark.parametrize("change", [change_title, change_priority, change_brief, create_link, update_link],
                         ids=lambda change: change.__name__)
async def test_a_change_that_shares_its_version_with_an_update_stops_the_attempt(attempt, change):
    async with attempt() as work:
        before = (await work.state()).version
        async with work.server() as session:
            link = await session.get(ExternalLink, await work.pull_link())
            fetched = observed(link, work.pull(NEW))
            await GitHubStatusService(session).record_fetched_pull_requests(work.task_id, [fetched])
            await change(work, session)
        assert (await work.state()).version == before + 1
        await work.refused()


def observed(link, payload):
    return FetchedPullRequest(link.id, link.entity_type, link.entity_id, "example", "project", 39,
                              utc_now().isoformat(), payload=payload,
                              observation=GitHubStatusService.observation_from_payload(payload),
                              checks={"checks_state": "none", "checks_total": 0, "checks_sha": payload["head"]["sha"]})


async def resolve_merged_work(work, event="github_pr_merged"):
    async with work.factory() as session:
        merged = event == "github_pr_merged"
        session.add(GitHubStatusAutomationRule(
            name="Finished work", project_id=work.scope.task.project_id if merged else None, github_event_type=event,
            from_status="active", target_status="resolved", target_branch="main" if merged else None, enabled=True))
        await session.commit()


@databases
@pytest.mark.parametrize("depends", [True, False], ids=["prerequisite", "unrelated"])
async def test_a_prerequisite_changed_by_the_same_delivery_stops_the_attempt(attempt, depends):
    """One merged pull request can finish a task's prerequisite and update the task itself."""
    async with attempt() as work:
        await resolve_merged_work(work)
        async with work.factory() as session:
            await session.execute(update(Task).where(Task.id == work.scope.prerequisite.id).values(status="active"))
            if depends:
                session.add(DeliveryDependency(task_id=work.task_id, prerequisite_task_id=work.scope.prerequisite.id))
            session.add(ExternalLink(entity_type="task", entity_id=work.scope.prerequisite.id, provider="github", url=PULL,
                                     external_key="example/project#39", metadata_json={}))
            await session.commit()
        before = (await work.state()).version
        await work.update(NEW, "closed", state="closed", merged_at="2026-07-01T10:30:00Z")
        async with work.factory() as session:
            assert (await session.get(Task, work.scope.prerequisite.id)).status == "resolved"
        assert (await work.state()).version == before + 1
        if depends:
            await work.refused()
        else:
            assert (await work.submit(NEW))["task"]["status"] == "resolved"


@databases
@pytest.mark.parametrize("damage", ["missing", "unreadable", "repeated", "agent", "person", "other_link", "nothing_applied",
                                    "other_action", "other_kind"])
async def test_only_the_servers_own_complete_record_counts(attempt, damage):
    async with attempt() as work:
        await work.update(NEWER)
        await work.update(NEW)
        async with work.factory() as session:
            events = (await session.scalars(select(TaskEvent).where(
                TaskEvent.task_id == work.task_id, TaskEvent.event_type == "task_context_changed"
            ).order_by(TaskEvent.id.desc()).limit(2))).all()
            event, payload = events[1], json.loads(events[1].payload)
            if damage == "missing":
                await session.delete(event)
            elif damage == "unreadable":
                event.payload = "{"
            elif damage == "repeated":
                session.add(TaskEvent(task_id=work.task_id, actor_type="system", event_type=event.event_type,
                                      payload=event.payload))
            elif damage == "agent":
                event.actor_type, event.actor_id = "agent", work.scope.worker.id
            elif damage == "person":
                event.actor_type = "user"
            elif damage == "other_link":
                payload["details"].update(external_link_id=10 ** 6, applied=[{"external_link_id": 10 ** 6}])
            elif damage == "nothing_applied":
                payload["details"]["applied"] = []
            elif damage == "other_action":
                payload["action"] = "update"
            else:
                payload["context_kind"] = "request_source"
            if damage not in {"missing", "unreadable"}:
                event.payload = json.dumps(payload)
            await session.commit()
        await work.refused()


@databases
async def test_an_agent_cannot_record_an_update_itself(attempt):
    async with attempt() as work:
        async with work.server() as session:
            await unexplained(work, session)
        version = (await work.state()).version
        forged = {"context_kind": "external_link", "action": "github_webhook_update", "version": version,
                  "details": {"external_link_id": await work.pull_link(),
                              "applied": [{"external_link_id": await work.pull_link()}]}}
        await work.call("", f"/api/agent/tasks/{work.task_id}/events", work.scope.wk, receipt="forged",
                        payload={"event_type": "task_context_changed", "payload": forged,
                                 "claim_id": work.receipt["claim_id"],
                                 "claim_generation": work.receipt["claim_generation"]},
                        error="Agent-authored task events", error_status=422)
        async with work.server() as session:
            # Even a service call for a person or an agent is attributed to that principal, never to the server.
            await TaskService(session).record_task_event(work.task_id, "task_context_changed", forged, actor_type="system")
        await work.refused()


@databases
async def test_an_attempt_without_its_receipt_stops(attempt):
    async with attempt() as work:
        await work.update(NEW)
        async with work.factory() as session:
            await session.execute(delete(AgentIdempotencyRecord).where(
                AgentIdempotencyRecord.operation == "work.begin",
                AgentIdempotencyRecord.target_id == work.receipt["assignment"]["id"]))
            await session.commit()
        await work.refused()


@databases
async def test_an_assignment_moved_without_a_receipt_stops(attempt):
    """The scope that the worker received belongs to one version; a later version proves nothing about it."""
    async with attempt() as work:
        async with work.server() as session:
            await unexplained(work, session)
        async with work.factory() as session:
            await session.execute(update(AgentTaskAssignment).where(
                AgentTaskAssignment.id == work.receipt["assignment"]["id"]).values(
                task_version=(await work.state()).version))
            await session.commit()
        await work.update(NEW)
        await work.refused()


@databases
@transports
@pytest.mark.parametrize("renewed", [False, True], ids=["same_version", "after_renewal"])
async def test_submission_names_the_current_head(attempt, transport, renewed):
    async with attempt(transport) as work:
        await work.update(NEW)
        if renewed:
            work.receipt = await work.renew()
        before = vars(await work.state())
        for number, (head, values) in enumerate([
            (OLD, {}),  # the head the review rejected
            (NEWER, {}),  # pushed, but not recorded yet
            (OLD, {"pr_url": None}),  # an unnamed pull request is still the linked one
            (OLD, {"pr_url": None, "artifact_links": [PULL]}),
            (NEW, {"commit_url": None}),
            (NEW, {"commit_url": None, "commit_urls": [f"{REPO}/commit/{OLD}", f"{REPO}/commit/{NEW}"]}),
        ]):
            await work.submit(head, key=f"stale-{number}", error="submission_head_stale", **values)
        assert vars(await work.state()) == before
        # Once the newer push is recorded, the same submission is accepted, and the previous head is not.
        await work.update(NEWER)
        await work.submit(NEW, key="previous", error="submission_head_stale")
        done = await work.submit(NEWER, key="stale-1")
        assert done["task"]["status"] == "resolved" and done["run"]["commit_url"].endswith(NEWER)


@databases
@pytest.mark.parametrize("values", [
    {}, {"pr_url": f"{REPO}/pull/9999"}, {"pr_url": None}, {"commit_url": None},
    {"commit_url": None, "commit_urls": [f"{REPO}/commit/{OLD}", f"{REPO}/commit/{NEW}"]},
], ids=["old_head", "unlinked", "no_pull_request", "no_commit", "several_commits"])
async def test_submission_without_an_update_since_begin_is_unchanged(attempt, values):
    async with attempt(linked=39, recorded=NEW) as work:
        # The head was recorded before this attempt began. The review compares it.
        assert (await work.submit(OLD, **values))["task"]["status"] == "resolved"


FORK = "https://github.com/example/fork"


@pytest.mark.parametrize("values", [
    {"commit_url": f"{REPO}/commit/{NEW}"},
    {"commit_url": f"{REPO}/commit/{NEW}", "commit_urls": [f"{REPO}/commit/{OLD}", f"{REPO}/commit/{NEW}"]},
    {"commit_url": f"{REPO}/commit/{NEW}", "artifact_links": [f"{REPO}/commit/{OLD}"]},
    {"commit_urls": [f"{REPO}/commit/{NEW}"]},
    {"artifact_links": [f"{REPO}/commit/{NEW}"]},
    {"commit_urls": [f"{REPO}/commit/{NEW}"], "artifact_links": [f"{REPO}/commit/{NEW}"]},
    {"commit_urls": [f"{REPO}/commit/{OLD}", f"{REPO}/commit/{NEW}"]},
    {"commit_urls": [f"{REPO}/commit/{NEW}"], "artifact_links": [f"{REPO}/commit/{OLD}"]},
    {"artifact_links": [f"{REPO}/commit/{NEW}", f"{FORK}/commit/{NEW}"]},
    {"commit_url": f"{REPO}/tree/main", "commit_urls": [f"{REPO}/commit/{NEW}"]},
    {"commit_url": f"{REPO}/commit/abc1234", "commit_urls": [f"{REPO}/commit/{NEW}"]},
    {"commit_url": f"{PULL}/commits/{NEW}"},
    {},
])
async def test_the_head_commit_is_read_as_for_the_review_candidate(values):
    data = SimpleNamespace(**{"commit_url": None, "commit_urls": [], "artifact_links": [], **values})
    candidate = await _submission_candidate(None, SimpleNamespace(
        id=1, version=2, brief_revision=1, artifact_revision=1, execution_planning_window=None, accepted_version=None,
    ), {"pr_url": PULL, "commit_url": data.commit_url, "artifact_links": data.artifact_links,
        "execution_provenance": {"submitted_commit_urls": data.commit_urls}}, {}, receipt_only=True)
    assert live_attempt.submitted_commit(data) == (parse_github_url(candidate["commit_url"]).sha if candidate else None)


# Each task column that the scope comparison leaves out, with the reason. A new column needs a decision here
# or an entry in _SCOPE_FIELDS: a refresh can change it under the same version as the observation it records.
NOT_COMPARED = {
    **dict.fromkeys(("id", "version", "updated_at", "sort_order"), "identity, revision or display order"),
    **dict.fromkeys(("claim_id", "claim_generation", "claimed_by", "claim_expires_at"), "checked by the claim fence"),
    "blocked_reason": "the worker's own blocker sets it without a new version",
    "assignee_id": "compared as the receipt's assignee",
    **dict.fromkeys(("started_at", "resolved_at", "accepted_at", "accepted_version", "actual_start_date", "actual_end_date",
                     "executed_by_principal_id", "accepted_by_principal_id"), "follows the status, which is compared"),
    **dict.fromkeys(("canceled_reason", "canceled_by_principal_id"), "follows canceled_at, which is compared"),
    **dict.fromkeys(("baseline_start_date", "baseline_end_date", "baseline_revision", "baseline_provenance"),
                    "a recorded comparison plan, not an input for the worker"),
    **dict.fromkeys(("effort_days", "nominal_day_hours", "calculated_effort_days", "legacy_estimate", "estimate_provenance"),
                    "derived from or describes effort_hours, which is compared"),
    **dict.fromkeys(("legacy_description", "brief_provenance", "brief_migration_notes"),
                    "history of the description and brief, which are compared"),
    **dict.fromkeys(("domain_backfill_version", "domain_migration_notes"), "database migration bookkeeping"),
    "ownership_provenance": "describes owner_profile_id, which is compared",
    "is_summary": "a task with a running attempt has no subtasks",
    "execution_planning_window": "a planning fence with its own check",
    **dict.fromkeys(("planned_actor_id", "planned_binding_id", "planned_binding_revision", "planned_team_revision"),
                    "plans the next assignment, not the begun one"),
}


def test_every_task_column_is_compared_or_left_out_for_a_reason():
    columns = {column.name for column in Task.__table__.columns}
    compared = set(live_attempt._SCOPE_FIELDS)
    assert compared <= columns
    assert not compared & NOT_COMPARED.keys()
    assert columns - compared == NOT_COMPARED.keys(), "Decide whether a pull request update may leave the column unchecked"


@databases
@transports
@pytest.mark.parametrize("command", ["failed", "canceled", "checkpoint", "discovery"])
async def test_other_worker_commands_continue_after_an_update(attempt, transport, command):
    async with attempt(transport) as work:
        await work.update(NEW)
        ended = {"error": "Stopped", "evidence": {"reason": "stopped"}, "observed_model": work.model}
        if command == "checkpoint":
            sealed = await work.renew(interruption_checkpoint={
                "observed_model": work.model, "output_state": "retained", "commit_urls": [f"{REPO}/commit/{NEW}"]})
            assert sealed["run"]["execution_provenance"]["interruption_checkpoint"]["output_state"] == "retained"
        elif command == "discovery":
            item = await work.call(*DISCOVER, work.scope.wk, receipt="discover", payload=work.body(
                task_id=work.task_id, title="Broken link", description="A page is missing"))
            assert item["source"] == "agent-discovery"
            assert (await work.submit(NEW))["task"]["status"] == "resolved"
        else:
            done = await work.call(*FAIL, work.scope.wk, receipt="end", payload=work.body(status=command, **ended))
            assert done["recovery_required"] and done["run"]["status"] == command


@databases
@pytest.mark.parametrize("ended", ["expired", "canceled"])
async def test_an_ended_attempt_stays_ended_after_an_update(attempt, ended):
    async with attempt() as work:
        await work.update(NEW)
        async with work.factory() as session:
            if ended == "expired":
                await session.execute(update(Task).where(Task.id == work.task_id).values(
                    claim_expires_at=utc_now() - timedelta(seconds=1)))
            else:
                await session.execute(update(AgentTaskAssignment).where(
                    AgentTaskAssignment.id == work.receipt["assignment"]["id"]).values(state="cancelled"))
            await session.commit()
        await work.refused("Claim fence" if ended == "expired" else "not active")
        async with work.factory() as session:
            task = await session.get(Task, work.task_id)
            assignment = await session.get(AgentTaskAssignment, work.receipt["assignment"]["id"])
            assert await live_attempt.only_observed_updates(session, task, assignment) == (ended == "expired")


@databases
async def test_a_lost_reply_is_repeated_after_an_update(attempt):
    async with attempt() as work:
        renewed = await work.renew()
        await work.update(NEW)
        before = vars(await work.state())
        assert await work.renew() == renewed
        assert vars(await work.state()) == before
        work.receipt = renewed
        await work.submit(NEW)


@databases
async def test_an_attempt_holds_a_bounded_number_of_updates(attempt, monkeypatch):
    monkeypatch.setattr(live_attempt, "MAX_ATTEMPT_UPDATES", 2)
    async with attempt() as work:
        for _ in range(2):
            await work.update(NEW, "edited")
        work.receipt = await work.renew()  # a renewal starts a new count
        for _ in range(2):
            await work.update(NEW, "edited")
        # More updates than one check reads: the head of the linked pull request is still compared.
        await work.submit(OLD, key="old", error="submission_head_stale")
        await work.update(NEW, "edited")
        await work.refused()


@databases
async def test_a_head_updated_long_ago_is_still_compared(attempt, monkeypatch):
    monkeypatch.setattr(live_attempt, "MAX_ATTEMPT_UPDATES", 2)
    async with attempt(linked=40) as work:
        await work.deliver(work.pull(OTHER, number=40))
        for key in ("first", "second"):
            await work.update(NEW, "edited")
            work.receipt = await work.renew(key=key)
        await work.update(NEW, "edited")
        # The other pull request's update is older than the events one check reads.
        await work.submit(OLD, key="old", pr_url=f"{REPO}/pull/40", error="submission_head_stale")
        assert (await work.submit(OTHER, pr_url=f"{REPO}/pull/40"))["task"]["status"] == "resolved"


@databases
@pytest.mark.parametrize("outcome", ["merged", "closed"])
async def test_a_finished_pull_request_does_not_end_the_attempt(attempt, outcome):
    async with attempt() as work:
        finished = {"merged_at": "2026-07-01T10:30:00Z"} if outcome == "merged" else {}
        await work.update(NEW, "closed", state="closed", **finished)
        work.receipt = await work.renew()
        await work.submit(NEWER, key="after", error="submission_head_stale")
        # Further work goes into another pull request, which the submission names.
        done = await work.submit(NEWER, pr_url=f"{REPO}/pull/41")
        assert done["task"]["status"] == "resolved"


@databases
async def test_a_status_rule_that_an_update_triggers_ends_the_attempt(attempt):
    async with attempt() as work:
        await resolve_merged_work(work, "github_pr_ready_for_review")
        before = await work.state()
        await work.update(NEW, "ready_for_review")
        after = await work.state()
        assert (after.version, after.status) == (before.version + 1, "resolved")
        await work.refused()


@databases
async def test_two_pull_requests_updated_in_one_read(attempt):
    async with attempt(linked=40) as work:
        before, fake = (await work.state()).version, FakeGitHub()
        fake.pulls = {39: work.pull(NEW), 40: work.pull(OTHER, number=40)}
        await work.refresh(*await work.pull_links(), fake=fake)
        assert (await work.state()).version == before + 1
        await work.submit(OTHER, key="swapped", error="submission_head_stale")
        assert (await work.submit(NEW))["task"]["status"] == "resolved"


OPEN, MERGED, CLOSED = "open", "merged", "closed"
UPDATED_STATES = {OPEN: {}, MERGED: {"state": "closed", "merged_at": "2026-07-01T10:30:00Z"}, CLOSED: {"state": "closed"}}
NEW_PULL, OTHER_PULL = f"{REPO}/pull/9999", f"{REPO}/pull/40"
# What a submission names, and its current head. The updated pull request is 39 with head NEW. Number 40 is
# linked, still open and has the recorded head OTHER from before the attempt. Number 9999 is not linked.
NAMED = {
    "updated": ({"pr_url": PULL}, NEW),
    "linked_not_updated": ({"pr_url": OTHER_PULL}, OTHER),
    "unlinked": ({"pr_url": NEW_PULL}, NEWER),
    "unlinked_artifact": ({"pr_url": None, "artifact_links": [NEW_PULL]}, NEWER),
    "none": ({"pr_url": None}, NEW),
    "updated_and_linked": ({"pr_url": PULL, "artifact_links": [OTHER_PULL]}, NEW),
    "updated_and_unlinked": ({"pr_url": PULL, "artifact_links": [NEW_PULL]}, NEW),
    "unlinked_and_updated": ({"pr_url": NEW_PULL, "artifact_links": [PULL]}, NEW),
    "only_artifacts": ({"pr_url": None, "artifact_links": [PULL, NEW_PULL]}, NEW),
}
COMMITS = {
    "current": lambda head: {"commit_url": f"{REPO}/commit/{head}", "commit_urls": [f"{REPO}/commit/{OLD}", f"{REPO}/commit/{head}"]},
    "old": lambda head: {"commit_url": f"{REPO}/commit/{OLD}"},
    "none": lambda head: {"commit_url": None},
    "several": lambda head: {"commit_url": None, "commit_urls": [f"{REPO}/commit/{OLD}", f"{REPO}/commit/{head}"]},
}


def accepted_commits(named, state):
    """The decided table. Everything it does not list is refused."""
    if named in {"updated", "linked_not_updated", "none", "updated_and_unlinked", "only_artifacts"}:
        return ["current"]
    if named in {"unlinked", "unlinked_artifact", "unlinked_and_updated"} and state != OPEN:
        # A new pull request has no recorded head, so its review compares the commit.
        return ["current", "old"]
    return []


TABLE = [(named, state, commit) for named in NAMED for state in UPDATED_STATES
         for commit in accepted_commits(named, state) or [None]]


@databases
@transports
@pytest.mark.parametrize(("named", "state", "accepted"), TABLE)
async def test_what_a_submission_may_name_after_an_update(attempt, transport, named, state, accepted):
    async with attempt(transport, linked=40, recorded=OTHER) as work:
        await work.update(NEW, "synchronize" if state == OPEN else "closed", **UPDATED_STATES[state])
        names, head = NAMED[named]
        before = vars(await work.state())
        for commit in COMMITS.keys() - accepted_commits(named, state):
            await work.submit(None, key=f"refused-{commit}", error="submission_head_stale", **names, **COMMITS[commit](head))
        assert vars(await work.state()) == before
        if accepted:
            done = await work.submit(None, **names, **COMMITS[accepted](head))
            assert done["task"]["status"] == "resolved"


@databases
async def test_a_head_of_another_linked_pull_request_is_refused(attempt):
    async with attempt(linked=40, recorded=OTHER) as work:
        await work.update(NEW)
        await work.submit(NEW, key="named-40", pr_url=OTHER_PULL, error="submission_head_stale")
        await work.submit(OTHER, key="named-39", error="submission_head_stale")
        await work.submit(OTHER, key="unnamed", pr_url=None, error="submission_head_stale")


@databases
@transports
@pytest.mark.parametrize("state", [MERGED, CLOSED])
async def test_a_finished_pull_request_that_was_not_updated_still_needs_its_head(attempt, transport, state):
    async with attempt(transport, linked=40, recorded=OTHER, state=state) as work:
        await work.update(NEW)
        await work.submit(OLD, key="old", pr_url=OTHER_PULL, error="submission_head_stale")
        await work.submit(NEW, key="other-head", pr_url=OTHER_PULL, error="submission_head_stale")
        assert (await work.submit(OTHER, pr_url=OTHER_PULL))["task"]["status"] == "resolved"


@databases
async def test_a_closed_pull_request_may_be_mentioned(attempt):
    async with attempt(linked=40) as work:
        await work.deliver(work.pull(OTHER, number=40, state="closed"), "closed")
        await work.update(NEW)
        assert (await work.submit(NEW, artifact_links=[OTHER_PULL]))["task"]["status"] == "resolved"


@databases
async def test_a_reopened_or_draft_pull_request_is_open(attempt):
    async with attempt() as work:
        await work.update(NEW, "closed", state="closed")
        await work.update(NEW, "reopened", draft=True)
        await work.submit(NEWER, key="open", pr_url=NEW_PULL, error="submission_head_stale")
        await work.update(NEW, "closed", state="closed", draft=True)
        assert (await work.submit(NEWER, pr_url=NEW_PULL))["task"]["status"] == "resolved"


@databases
@transports
@pytest.mark.parametrize("read", ["webhook", "catch_up"])
async def test_a_missing_head_is_read_and_the_same_attempt_goes_on(attempt, transport, read, monkeypatch):
    async with attempt(transport, linked=40) as work:
        await work.deliver(work.pull(OTHER, number=40))
        # Nothing was recorded for the named pull request yet. The refusal names the next step.
        await work.submit(NEW, key="unread", error="submission_head_stale")
        await work.submit(NEW, key="unread-step", error="submit_current_head")
        if read == "webhook":
            await work.update(NEW)
        else:
            fake = FakeGitHub()
            fake.pulls = {39: work.pull(NEW), 40: work.pull(OTHER, number=40)}
            monkeypatch.setattr(GitHubStatusService, "from_runtime", classmethod(_with(fake)))
            before = (await work.state()).version
            refused = await work.catch_up(work.scope.wk)
            assert refused.status_code == 403 and (await work.state()).version == before
            read_by_pm = await work.catch_up(work.scope.pk)
            assert read_by_pm.status_code == 200, read_by_pm.text
            assert (await work.state()).version == before + 1
        done = await work.submit(NEW)
        assert done["task"]["status"] == "resolved" and done["run"]["id"] == work.receipt["run"]["id"]
        assert len((await work.state()).runs) == 2


def _with(fake):
    async def from_runtime(cls, db):
        return cls(db, transport=fake.transport())
    return from_runtime


@databases
@transports
@pytest.mark.parametrize("reverse", [False, True], ids=["first_read_first", "last_read_first"])
@pytest.mark.parametrize("failing", [39, 40])
async def test_one_failed_read_in_a_refresh_stops_the_attempt(attempt, transport, failing, reverse):
    async with attempt(transport, linked=40) as work:
        fake = FakeGitHub()
        fake.pulls = {39: work.pull(NEW), 40: work.pull(OTHER, number=40)}
        fake.pulls[failing] = {**fake.pulls[failing], "base": {"ref": "main", "repo": {"full_name": "example/renamed"}}}
        links = await work.pull_links()
        await work.refresh(*(reversed(links) if reverse else links), fake=fake)
        assert sorted(read["result"] for read in (await work.last_change())["details"]["reads"]) == ["applied", "failed"]
        await work.refused()


@databases
@transports
@pytest.mark.parametrize("result", ["stale", "unrecorded", "failed_too"])
async def test_a_stale_read_in_a_refresh_changes_nothing(attempt, transport, result):
    async with attempt(transport, linked=40, recorded=OTHER) as work:
        old = {**work.pull(OLD, number=40), "updated_at": "2026-06-01T10:00:00Z"}
        fake = FakeGitHub()
        fake.pulls = {39: work.pull(NEW), 40: old}
        if result == "failed_too":
            fake.pulls[39] = {**fake.pulls[39], "base": {"ref": "main", "repo": {"full_name": "example/renamed"}}}
        await work.refresh(*await work.pull_links(), fake=fake)
        change = await work.last_change()
        results = {read["external_link_id"]: read["result"] for read in change["details"]["reads"]}
        assert sorted(results.values()) == sorted(["stale", "failed" if result == "failed_too" else "applied"])
        if result == "unrecorded":
            # A server that did not record results left it open whether the other read failed.
            change["details"].pop("reads")
            await work.last_change(replace=change)
        if result == "stale":
            assert (await work.submit(NEW))["task"]["status"] == "resolved"
        else:
            await work.refused()


@databases
async def test_a_failed_read_or_a_moved_pull_request_is_not_an_update(attempt):
    async with attempt() as work:
        link, fake = await work.pull_link(), FakeGitHub()
        fake.pull = {**work.pull(NEW), "base": {"ref": "main", "repo": {"full_name": "example/renamed"}}}
        await work.refresh(link, fake=fake)
        async with work.factory() as session:
            stored = await session.get(ExternalLink, link)
            assert stored.metadata_json["status_refresh_error"] and stored.metadata_json.get("head_sha") is None
        await work.refused()


@databases
async def test_a_refresh_by_a_person_records_what_the_server_read(attempt):
    async with attempt() as work:
        fake = FakeGitHub()
        fake.pull = work.pull(NEW)
        await work.refresh(await work.pull_link(), fake=fake)
        assert fake.requests
        await work.submit(OLD, key="old", error="submission_head_stale")
        assert (await work.submit(NEW))["task"]["status"] == "resolved"


@databases
@pytest.mark.parametrize("linked", [39, None], ids=["linked_before", "linked_during"])
async def test_the_first_attempt_follows_the_same_rule(attempt, linked):
    async with attempt(rework=False, linked=linked) as work:
        if not linked:
            await work.link()
            await work.update(NEW)
            await work.refused()
            return
        await work.update(NEW)
        work.receipt = await work.renew()
        await work.update(NEW, "edited")
        assert (await work.submit(NEW))["task"]["status"] == "resolved"


@databases
@transports
async def test_criterion_progress_is_submitted_after_an_update(attempt, transport):
    brief = TaskBrief(goal="Write notes", scope="Notes", verification="Read them",
                      acceptance_criteria=[BriefCriterion(id="notes", text="The notes exist")])
    async with attempt(transport, rework=False, linked=39, brief=brief) as work:
        await work.update(NEW)
        done = await work.submit(NEW, criterion_progress=[{
            "criterion_id": "notes", "criterion_revision": work.receipt["task"]["brief"]["acceptance_criteria"][0]["revision"],
            "state": "completed", "evidence": "Read them"}])
        assert done["task"]["status"] == "resolved"
        assert done["task"]["progress"]["criteria"][0]["state"] == "completed"
        # One command, one version: progress, status and links share it.
        assert done["task"]["version"] == work.receipt["task"]["version"] + 2


@databases
async def test_a_queued_assignment_and_a_review_keep_the_exact_version(attempt):
    async with attempt() as work:
        submitted = await work.submit(NEW)
        review = await work.call(*DISPATCH, work.scope.pk, receipt="assign-second-review", payload={
            "actor_id": work.scope.reviewer.id, "task_id": work.task_id, "purpose": "verification",
            "reviewer_profile_id": work.scope.reviewer.profile_id,
            "expected_task_version": submitted["task"]["version"]})
        await work.update(NEW, "edited")
        async with work.factory() as session:
            task = await session.get(Task, work.task_id)
            assignment = await session.get(AgentTaskAssignment, review["id"])
            assert not await live_attempt.only_observed_updates(session, task, assignment)
            evidence = (await delivery_evidence(session, [task]))[task.id]
            assert evidence.review.state == "stale"
        for number, version in enumerate((submitted["task"]["version"], submitted["task"]["version"] + 1)):
            await work.call(*VERDICT, work.scope.rk, receipt=f"stale-{number}", error="stale", payload={
                "assignment_id": review["id"], "verdict": "reject", "reason": "Unclear", "evidence": {"issue": "x"},
                "rework_actor_id": work.scope.worker.id, "expected_task_version": version,
                "observed_model": f"runtime-{work.scope.verifier.default_model_binding_key}",
                "reviewed_candidate_digest": review["review_selection"]["candidate"]["digest"]})


@databases
@pytest.mark.parametrize("command", ["renew", "submit"])
@pytest.mark.parametrize("rival", ["update", "two_updates", "brief"])
async def test_concurrent_changes_have_one_result(attempt, command, rival, monkeypatch):
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", OPERATOR_KEY)
    async with attempt() as work:
        # Record the submitted head first, so an update that wins the race leaves the submission current.
        await work.update(NEW)
        before = await work.state()

        pull = work.pull(NEW)
        delivery = f"delivery-{work.minute}"
        rivals = [work.deliver(pull, "edited")]
        if rival == "two_updates":
            # The same delivery again, as GitHub sends one that it repeats.
            rivals.append(work.deliver(pull, "edited"))
        elif rival == "brief":
            rivals.append(_put_brief(work, before.version))
        path, payload = _worker_command(work, command)
        results = await asyncio.gather(_post(work, path, payload, command), *rivals, return_exceptions=True)
        for result in results:
            assert not isinstance(result, BaseException), result
        if rival == "two_updates":
            assert sorted(str(result.ignored_reason) for result in results[1:]) == ["None", "duplicate_delivery"]
        assert await work.recorded_changes(delivery) == 1
        brief = results[2] if rival == "brief" else None
        await _assert_one_result(work, command, payload, results[0], brief, before, deliveries=1)


@databases
@pytest.mark.parametrize("planning", ["planning_row", "new_database"])
@pytest.mark.parametrize("command", ["renew", "submit"])
@pytest.mark.parametrize("first", ["brief", "command"])
async def test_the_brief_route_and_a_worker_command_in_either_order(attempt, first, command, planning, monkeypatch):
    """The second request asks for the planning lock while the first one holds it and has not locked the task.

    Neither may hold a task row while it waits, or the two deadlock on PostgreSQL.
    """
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", OPERATOR_KEY)
    async with attempt() as work:
        await work.update(NEW)
        before = await work.state()
        if planning == "new_database":
            async with work.factory() as session:
                await session.execute(delete(PlanningState))
                await session.commit()
        path, payload = _worker_command(work, command)
        requests = {"brief": lambda: _put_brief(work, before.version),
                    "command": lambda: _post(work, path, payload, command)}
        second = next(name for name in requests if name != first)

        answers = await _first_then_second(work, {name: requests[name] for name in (first, second)})

        for answer in answers.values():
            assert not isinstance(answer, BaseException), answer
        # The request that had the lock first is the one applied.
        assert answers[first].status_code == 200, answers[first].text
        await _assert_one_result(work, command, payload, answers["command"], answers["brief"], before, deliveries=0)


async def _first_then_second(work, requests):
    """Send two requests so that the first has the planning lock when the second one asks for it."""
    first, second = requests
    holds, asks = asyncio.Event(), asyncio.Event()
    engine = work.factory.kw["bind"].sync_engine
    one_writer = engine.dialect.name == "sqlite"

    def before_execute(connection, cursor, statement, parameters, context, executemany):
        # SQLite has one write lock, so there any write already asks for it: the brief route first
        # notes the use of the operator key, in a commit of its own.
        writes = not statement.startswith(("SELECT", "PRAGMA"))
        if RACER.get() == second and ("planning_state" in statement or one_writer and writes):
            asks.set()

    def after_execute(connection, cursor, statement, parameters, context, executemany):
        if RACER.get() == first and statement.startswith("UPDATE planning_state") and not holds.is_set():
            holds.set()
            # The limit only ends a test in which the second request never gets as far as the lock.
            await_only(asyncio.wait_for(asks.wait(), 30))

    async def send(name):
        RACER.set(name)
        if name == second:
            await asyncio.wait_for(holds.wait(), 30)
        return await requests[name]()

    event.listen(engine, "before_cursor_execute", before_execute)
    event.listen(engine, "after_cursor_execute", after_execute)
    try:
        answers = await asyncio.gather(send(first), send(second), return_exceptions=True)
    finally:
        event.remove(engine, "before_cursor_execute", before_execute)
        event.remove(engine, "after_cursor_execute", after_execute)
    return dict(zip(requests, answers))


async def _assert_one_result(work, command, payload, answer, brief, before, *, deliveries):
    """One of the worker command and the brief change is applied; the other is refused and leaves nothing."""
    path = (RENEW if command == "renew" else SUBMIT)[1]
    after = await work.state()
    saved = await work.saved(f"race-{command}")
    goal, assignment, receipts = saved
    run = dict(after.runs)[work.receipt["run"]["id"]]
    # One version for each delivery and one for the change that was applied.
    assert after.version == before.version + deliveries + 1
    if brief is not None and brief.status_code == 200:
        assert answer.status_code == 409, answer.text
        assert answer.json()["detail"]["code"] == "agent_state_conflict"
        assert SCOPE_CHANGED in answer.json()["detail"]["message"]
        assert (goal, receipts) == (OTHER_BRIEF.goal, 0)
        assert (after.status, run, assignment, after.expiry) == ("active", "running", "accepted", before.expiry)
    else:
        assert answer.status_code == 200, answer.text
        if brief is not None:
            assert brief.status_code == 409, brief.text
            assert brief.json()["detail"]["code"] == "task_version_conflict"
        assert (goal, receipts) == (None, 1)
        if command == "submit":
            assert (after.status, run, assignment, after.expiry) == ("resolved", "succeeded", "fulfilled", None)
        else:
            assert (after.status, run, assignment) == ("active", "running", "accepted")
            assert after.expiry > before.expiry
    # The same command again changes nothing more, whichever way the race went.
    again = await _post(work, path, payload, command)
    assert again.status_code == answer.status_code, again.text
    assert vars(await work.state()) == vars(after)
    assert await work.saved(f"race-{command}") == saved


def _worker_command(work, command):
    if command == "renew":
        return RENEW[1], work.body()
    return SUBMIT[1], work.submission(NEW)


def _client():
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001")


async def _put_brief(work, version):
    """An operator changes the brief through the route that people use."""
    async with _client() as client:
        return await client.put(f"/api/tasks/{work.task_id}/brief", headers={"X-Admin-API-Key": OPERATOR_KEY},
                                json={"expected_version": version,
                                      "brief": OTHER_BRIEF.model_dump(mode="json", exclude_unset=True)})


async def _post(work, path, payload, key):
    async with _client() as client:
        return await client.post(path, json=payload,
                                 headers={"X-Agent-API-Key": work.scope.wk, "Idempotency-Key": f"race-{key}"})
