"""A begun attempt stays valid across recorded updates of its linked pull request, and across nothing else."""

import asyncio
from contextlib import asynccontextmanager
from datetime import timedelta
import json
from types import SimpleNamespace

import httpx
import pytest
from sqlalchemy import delete, select, update

from app.authority import Authority
from app.commands import command_transaction
from app.config import get_settings
from app.main import app
from app.models.agent import AgentIdempotencyRecord, AgentRun, AgentTaskAssignment, TaskEvent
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
from app.services.task_brief_service import TaskBriefService
from app.services.task_service import TaskService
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
                  linked=None, brief=None):
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "managed")
    monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "shadow")
    get_settings.cache_clear()
    scope = await team_scope(db, task_factory, team_member_factory)
    async with recovery_api(transport, factory, monkeypatch) as call:
        attempt = Attempt(scope, call, factory)
        if linked:
            await attempt.link(linked)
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
    await TaskBriefService(session).apply_brief(task, TaskBrief(
        goal="Write other notes", scope="More", verification="Read them",
        acceptance_criteria=[BriefCriterion(id="other", text="Other notes exist")]), enforce=False)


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
async def test_submission_without_a_recorded_update_is_unchanged(attempt):
    async with attempt() as work:
        # The link still stores no head for this push. The review compares it.
        assert (await work.submit(NEW))["task"]["status"] == "resolved"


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
@pytest.mark.parametrize("together", [False, True], ids=["one_updated", "both_in_one_read"])
async def test_two_linked_pull_requests(attempt, together):
    async with attempt(linked=40) as work:
        other = await work.deliver(work.pull(OTHER, number=40))
        assert other.matched and other.ignored_reason is None
        if not together:
            # Only the other pull request was updated, so only its head is known to be current.
            await work.submit(NEW, key="unnamed", pr_url=None, error="submission_head_stale")
            assert (await work.submit(NEW))["task"]["status"] == "resolved"
            return
        async with work.factory() as session:
            links = (await session.scalars(select(ExternalLink.id).where(
                ExternalLink.entity_id == work.task_id, ExternalLink.url.like("%/pull/%")))).all()
        assert len(links) == 2
        before, fake = (await work.state()).version, FakeGitHub()
        fake.pulls = {39: work.pull(NEW), 40: work.pull(OTHER, number=40)}
        await work.refresh(*links, fake=fake)
        assert (await work.state()).version == before + 1
        await work.submit(OTHER, key="swapped", error="submission_head_stale")
        assert (await work.submit(NEW))["task"]["status"] == "resolved"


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
async def test_concurrent_changes_have_one_result(attempt, command, rival):
    async with attempt() as work:
        first = await work.state()
        # Record the submitted head first, so an update that wins the race leaves the submission current.
        await work.update(NEW)

        async def change():
            async with work.server() as session:
                await change_brief(work, session)

        rivals = [work.deliver(work.pull(NEW), "edited")]
        if rival == "two_updates":
            rivals.append(work.deliver(work.pull(NEW), "edited"))
        elif rival == "brief":
            rivals.append(change())
        path = RENEW if command == "renew" else SUBMIT
        payload = work.body() if command == "renew" else work.submission(NEW)
        response, *others = await asyncio.gather(
            _post(work, path[1], payload, command), *rivals, return_exceptions=True)
        for other in others:
            assert not isinstance(other, BaseException) or rival == "brief", other
        after = await work.state()
        run_status = dict(after.runs)[work.receipt["run"]["id"]]
        if response.status_code == 200:
            assert run_status == ("running" if command == "renew" else "succeeded")
            assert response.json()["task"]["version"] <= after.version
            assert (after.expiry is None) == (command == "submit")
        else:
            # Only the changed brief can refuse the worker, and then nothing of its command remains.
            assert rival == "brief" and response.status_code == 409, response.text
            assert SCOPE_CHANGED in response.text
            assert run_status == "running" and after.status == "active" and after.expiry == first.expiry


async def _post(work, path, payload, key):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001") as client:
        return await client.post(path, json=payload,
                                 headers={"X-Agent-API-Key": work.scope.wk, "Idempotency-Key": f"race-{key}"})
