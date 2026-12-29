"""Each way a task's status or executor can change, and whether an owner may still accept the work as their own."""

import json
from contextlib import asynccontextmanager

import pytest
from sqlalchemy import func, select, update

from app.config import get_settings
from app.models.agent import AgentActor, AgentRun, AgentTaskAssignment, TaskEvent
from app.models.identity import Principal, ProjectMembership, WorkspaceMembership
from app.models.task import Task
from app.models.task_brief import TaskReviewRecord
from app.models.task_replacement import TaskReplacement
from app.models.user_session import UserSession
from app.services.agent_service import hash_api_key
from app.services.owner_acceptance import REFUSALS
from app.services.work_metrics import working_today
from app.utils.time import utc_now
from tests.test_delivery_merge_gate import agent_api
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_managed_authority import client, managed_store  # noqa: F401
from tests.test_owner_accepts_own_work import ADMIN_KEY, REASON, Person, decision_task, refusal, roles, signed_in


AGENTS = {
    "admin": ("worker", ["admin"]),
    "pm": ("pm", ["planning:read", "planning:write", "tasks:read", "tasks:write"]),
    "worker": ("worker", ["work:execute", "tasks:read"]),
    "verifier": ("verifier", ["verification:read", "verification:write", "tasks:read"]),
}
BASE = f"https://github.com/example/project/commit/{'b' * 40}"


class Desk:
    """One planned task, its owner, a second person and the agents that reach it over one transport."""

    def __init__(self, factory, scenario, transport, call, monkeypatch, owner, other):
        self.factory, self.scenario, self.transport, self.call = factory, scenario, transport, call
        self.monkeypatch, self.owner, self.other = monkeypatch, owner, other
        self.keys, self.actors, self.receipts = {}, {}, 0

    async def new_task(self, *, backlog=False, **fields):
        """A planned decision task that is ready for an agent as well; ``backlog`` leaves it out of the iteration."""
        today = working_today()
        task_id = await decision_task(self.factory, self.scenario, description="Two decisions", tags='["agent", "cap:research"]', **fields)
        async with self.factory() as db:
            task = await db.get(Task, task_id)
            task.brief = {**task.brief, "scope": "Two decisions", "verification": "Read them"}
            if backlog:
                task.iteration_id = None
            else:
                task.start_date = task.end_date = today
            await db.commit()
        return task_id

    async def version(self, task_id):
        async with self.factory() as db:
            return await db.scalar(select(Task.version).where(Task.id == task_id))

    async def add_agents(self):
        async with self.factory() as db:
            for name, (role, scopes) in AGENTS.items():
                self.keys[name] = f"history-{name}-key"
                actor = AgentActor(name=f"history-{name}", display_name=name, role=role,
                                   api_key_hash=hash_api_key(self.keys[name]), scopes=json.dumps(scopes))
                db.add(actor)
                await db.flush()
                principal = Principal(kind="agent", display_name=name, agent_actor_id=actor.id)
                db.add(principal)
                await db.flush()
                db.add(ProjectMembership(principal_id=principal.id, project_id=self.scenario.projects[0], role="manager"))
                self.actors[name] = actor.id
            await db.commit()

    async def agent(self, name, tool, path, body, *, method="POST", **arguments):
        self.receipts += 1
        ok, result = await self.call(self.keys[name], tool, method, path, arguments=arguments, body=body,
                                     receipt=f"history-{self.receipts}")
        assert ok, result
        return result

    async def patch(self, task_id, status):
        return await self.agent("admin", "agent_patch_task", f"/api/agent/tasks/{task_id}",
                                {"status": status, "expected_version": await self.version(task_id)}, method="PATCH", task_id=task_id)

    async def task_command(self, task_id, action, name="pm"):
        return await self.agent(name, "agent_apply_task_command", f"/api/tasks/{task_id}/commands",
                                {"action": action, "expected_version": await self.version(task_id), "reason": "Planning"}, task_id=task_id)

    async def assign(self, task_id, name, purpose):
        async with self.factory() as db:
            assignment = AgentTaskAssignment(task_id=task_id, actor_id=self.actors[name], purpose=purpose, state="queued",
                                             task_version=await self.version(task_id))
            db.add(assignment)
            await db.commit()
            return assignment.id, (await db.get(AgentActor, self.actors[name])).queue_revision

    async def begin(self, task_id):
        assignment_id, revision = await self.assign(task_id, "worker", "execution")
        begun = await self.agent("worker", "agent_begin_my_work", "/api/agent/me/work/begin",
                                 {"assignment_id": assignment_id, "queue_revision": revision})
        return {"assignment_id": assignment_id, "run_id": begun["run"]["id"], "claim_id": begun["claim_id"],
                "claim_generation": begun["claim_generation"], "expected_task_version": begun["task"]["version"],
                "summary": "Tried", "evidence": {"notes": "seen"}}

    async def verdict(self, task_id, verdict):
        assignment_id, _ = await self.assign(task_id, "verifier", "verification")
        return await self.agent("verifier", "agent_submit_review_verdict", "/api/agent/me/reviews/verdict", {
            "assignment_id": assignment_id, "expected_task_version": await self.version(task_id), "verdict": verdict,
            "reason": "One decision is unclear", "evidence": {"notes": "read both decisions"}})

    async def set_status(self, person, task_id, status):
        moved = await person.http.put(f"/api/tasks/{task_id}/status",
                                      json={"status": status, "expected_version": await self.version(task_id)})
        assert moved.status_code == 200, moved.text

    async def owner_command(self, task_id, *actions):
        for action in actions:
            done = await self.owner.command(task_id, action)
            assert done.status_code == 200, done.text

    async def owner_finishes(self, task_id):
        """The owner does whatever is left, so that they are the recorded executor of finished work."""
        async with self.factory() as db:
            status = await db.scalar(select(Task.status).where(Task.id == task_id))
        if status == "resolved":
            # Their own last step is on record, whoever moved the task before.
            await self.set_status(self.owner, task_id, "active")
        if status == "planned":
            await self.set_status(self.owner, task_id, "active")
        saved = await self.owner.progress(task_id)
        assert saved.status_code == 200, saved.text
        await self.set_status(self.owner, task_id, "resolved")

    async def owner_is_refused(self, task_id, reason):
        offered = (await self.owner.actions(task_id))["accept_as_owner"]
        assert not offered["allowed"] and offered["blockers"][0]["message"] == REFUSALS[reason], offered
        for headers in (None, {"X-Review-Override": "true", "X-Command-Reason": "Mine"}):
            detail = refusal(await self.owner.accept_as_owner(task_id, headers=headers), 403, "independent_review_required",
                             "use_another_reviewer")
            assert detail["message"] == REFUSALS[reason]
        async with self.factory() as db:
            assert await db.scalar(select(Task.status).where(Task.id == task_id)) == "resolved"

    async def owner_accepts(self, task_id):
        accepted = await self.owner.accept_as_owner(task_id)
        assert accepted.status_code == 200 and accepted.json()["status"] == "closed", accepted.text


@asynccontextmanager
async def desk(managed_store, monkeypatch, transport="rest"):  # noqa: F811
    factory, scenario, _, _ = managed_store
    await roles(managed_store)
    async with signed_in(managed_store) as http, signed_in(managed_store, 1) as other_http:
        async with agent_api(transport, factory, monkeypatch) as call:
            opened = Desk(factory, scenario, transport, call, monkeypatch, Person(http), Person(other_http))
            await opened.add_agents()
            yield opened


# What an agent can do to a task. Each entry leaves the task where the owner can finish it.

async def starts(at, task):
    await at.patch(task, "active")


async def resumes_finished_work(at, task):
    await at.owner_finishes(task)
    await at.patch(task, "active")


async def finishes_work_the_owner_started(at, task):
    await at.owner_command(task, "start_manual")
    await at.patch(task, "resolved")


async def reopens_closed_work(at, task):
    await at.owner_finishes(task)
    await at.owner_accepts(task)
    await at.task_command(task, "reopen")
    async with at.factory() as db:
        # The recorded executor is still the owner; only the event names the agent.
        assert await db.scalar(select(Principal.kind).join(Task, Task.executed_by_principal_id == Principal.id)
                               .where(Task.id == task)) == "human"


async def reopens_canceled_work_that_had_begun(at, task):
    await at.owner_command(task, "start_manual", "cancel")
    await at.task_command(task, "reopen")


async def returns_closed_work_to_wait_for_its_merge(at, task):
    from app.services import delivery_merge_gate, task_domain_service
    await at.owner_finishes(task)
    await at.owner_accepts(task)

    async def pending(db, item):
        return delivery_merge_gate._hold(item.id, "open", "example/project#7")

    with at.monkeypatch.context() as patched:
        patched.setattr(task_domain_service, "merge_hold", pending)
        await at.task_command(task, "hold_for_merge", "admin")


async def claims_and_releases(at, task):
    await at.agent("admin", "agent_claim_task", f"/api/agent/tasks/{task}/claim", {}, task_id=task)
    await at.agent("admin", "agent_release_task", f"/api/agent/tasks/{task}/release", {}, task_id=task)


async def starts_a_run(at, task):
    async with at.factory() as db:
        principal = await db.scalar(select(Principal.id).where(Principal.agent_actor_id == at.actors["admin"]))
        db.add(WorkspaceMembership(principal_id=principal, role="operator"))
        await db.commit()
    await at.agent("admin", "agent_start_run", "/api/agent/runs", {"task_id": task})
    async with at.factory() as db:
        await db.execute(update(AgentRun).where(AgentRun.task_id == task).values(status="failed", ended_at=utc_now()))
        await db.commit()


async def begins_and_gives_up(at, task):
    fence = await at.begin(task)
    await at.agent("worker", "agent_fail_my_work", "/api/agent/me/work/fail", {**fence, "status": "failed", "error": "Stopped"})


async def submits_assigned_work(at, task):
    fence = await at.begin(task)
    async with at.factory() as db:
        criteria = (await db.get(Task, task)).brief["acceptance_criteria"]
    await at.agent("worker", "agent_submit_my_work", "/api/agent/me/work/submit", {**fence, "criterion_progress": [
        {"criterion_id": item["id"], "criterion_revision": 1, "state": "completed", "evidence": "Chosen"} for item in criteria]})


AGENT_WORK = (starts, resumes_finished_work, finishes_work_the_owner_started, reopens_closed_work,
              reopens_canceled_work_that_had_begun, returns_closed_work_to_wait_for_its_merge, claims_and_releases,
              starts_a_run, begins_and_gives_up, submits_assigned_work)


@pytest.mark.parametrize("transport", ["rest", "mcp"])
@pytest.mark.parametrize("way", AGENT_WORK, ids=lambda way: way.__name__)
async def test_work_an_agent_began_resumed_or_ended_needs_another_reviewer(managed_store, monkeypatch, transport, way):  # noqa: F811
    async with desk(managed_store, monkeypatch, transport) as at:
        task = await at.new_task()
        await way(at, task)
        await at.owner_finishes(task)
        await at.owner_is_refused(task, "by_agent")
        # The step the refusal names works: somebody who did not contribute reviews the work.
        reviewed = await at.other.review(task)
        assert reviewed.status_code == 200 and reviewed.json()["status"] == "closed", reviewed.text


async def rejects_in_review(at, task):
    await at.owner_finishes(task)
    rejected = await at.verdict(task, "reject")
    assert rejected["task"]["status"] == "active"


async def accepts_in_review_and_the_owner_reopens(at, task):
    await at.owner_finishes(task)
    assert (await at.verdict(task, "pass"))["task"]["status"] == "closed"
    await at.owner_command(task, "reopen")


async def _postpones_and_reactivates(at, task):
    for step, body in (("postpone", {"requirements": [{"kind": "owner_decision", "description": "Is it still needed?"}]}), ("reactivate", {})):
        await at.agent("pm", f"agent_{step}_task", f"/api/tasks/{task}/{step}",
                       {"expected_version": await at.version(task), "reason": "Planning", **body}, task_id=task)


async def moves_postponed_work_back_into_the_plan(at, task):
    await at.owner_command(task, "start_manual")
    await _postpones_and_reactivates(at, task)


async def moves_postponed_finished_work_back(at, task):
    await at.owner_finishes(task)
    await _postpones_and_reactivates(at, task)
    async with at.factory() as db:
        assert await db.scalar(select(Task.status).where(Task.id == task)) == "resolved"


async def cancels_and_reopens_planned_work(at, task):
    for action in ("cancel", "reopen"):
        await at.task_command(task, action)


@pytest.mark.parametrize("transport", ["rest", "mcp"])
@pytest.mark.parametrize("way", [rejects_in_review, accepts_in_review_and_the_owner_reopens, moves_postponed_work_back_into_the_plan,
                                 moves_postponed_finished_work_back, cancels_and_reopens_planned_work], ids=lambda way: way.__name__)
async def test_an_agent_that_reviewed_or_planned_the_work_did_not_execute_it(managed_store, monkeypatch, transport, way):  # noqa: F811
    async with desk(managed_store, monkeypatch, transport) as at:
        task = await at.new_task()
        await way(at, task)
        await at.owner_finishes(task)
        await at.owner_accepts(task)


@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_a_replacement_does_not_shake_off_an_agents_attempt(managed_store, monkeypatch, transport):  # noqa: F811
    async with desk(managed_store, monkeypatch, transport) as at:
        for attempted, reason in ((True, "by_agent"), (False, None)):
            original, fresh = await at.new_task(), await at.new_task(title="Decide again")
            if attempted:
                await at.patch(original, "active")
            await at.agent("pm", "agent_record_task_replacement", f"/api/agent/planning/tasks/{original}/replacement", {
                "replacement_task_id": fresh, "expected_original_version": await at.version(original),
                "expected_replacement_version": await at.version(fresh), "reason": "Start again", "owner_decision": "Start again",
                "base_commit_url": BASE, "carried_run_ids": []}, task_id=original)
            await at.owner_finishes(fresh)
            if reason:
                await at.owner_is_refused(fresh, reason)
            else:
                await at.owner_accepts(fresh)


async def test_a_chain_of_replacements_that_does_not_end_is_refused(managed_store, monkeypatch):  # noqa: F811
    async with desk(managed_store, monkeypatch) as at:
        first, second = await at.new_task(), await at.new_task(title="Decide again")
        await at.owner_finishes(first)
        async with at.factory() as db:
            for original, replacement in ((first, second), (second, first)):
                db.add(TaskReplacement(project_id=at.scenario.projects[0], original_task_id=original, replacement_task_id=replacement,
                    disposition="supersession", reason="Loop", carried_run_ids=[], moved_dependencies=[], moved_release_ids=[],
                    original_snapshot={}, review_policy={}, decided_at=utc_now()))
            await db.commit()
        async with at.factory() as db:
            from app.services.owner_acceptance import foreign_execution
            assert await foreign_execution(db, await db.get(Task, first)) == "unrecorded"


# Steps whose author is not a signed-in person. The server cannot tell who that was, so it does not guess.

async def the_shared_admin_key_starts(at, task):
    async with client(**{"X-Admin-API-Key": ADMIN_KEY}) as shared:
        await at.set_status(Person(shared), task, "active")


async def the_shared_admin_key_finishes(at, task):
    await at.owner_command(task, "start_manual")
    async with client(**{"X-Admin-API-Key": ADMIN_KEY}) as shared:
        await at.set_status(Person(shared), task, "resolved")


async def the_shared_admin_key_writes_the_evidence(at, task):
    await at.owner_command(task, "start_manual")
    async with client(**{"X-Admin-API-Key": ADMIN_KEY}) as shared:
        assert (await Person(shared).progress(task)).status_code == 200


async def a_local_browser_starts(at, task):
    from app.services.identity_service import digest
    token = "l" * 43
    async with at.factory() as db:
        db.add(UserSession(session_token_hash=digest(token), csrf_token="local", ip_address="127.0.0.1", user_agent="test"))
        await db.commit()
    with at.monkeypatch.context() as patched:
        patched.setenv("WORKCHORD_AUTH_MODE", "trusted_local")
        get_settings.cache_clear()
        async with client(token, **{"X-CSRF-Token": "local", "Origin": "https://test"}) as browser:
            await at.set_status(Person(browser), task, "active")
    get_settings.cache_clear()


async def github_automation_starts(at, task):
    from app.schemas.github import GitHubStatusAutomationRuleCreate
    from app.services.github_status_automation_service import GitHubStatusAutomationService
    from app.services.identity_service import bind_verified_system
    async with at.factory() as db:
        await bind_verified_system(db, source="github_webhook", reason="Verified signature")
        service = GitHubStatusAutomationService(db)
        await service.create_rule(GitHubStatusAutomationRuleCreate(name="Start", github_event_type="github_pr_opened",
                                                                   from_status="planned", target_status="active", enabled=True))
        results = await service.apply_rules(task_id=task, github_event_type="github_pr_opened", delivery_id="opened",
                                            context={"repo": "example/project", "pr_number": 7, "url": "https://github.com/example/project/pull/7"})
        assert [item.outcome for item in results if item.target_status == "active"][:1] == ["applied"], results


async def _rewrite_event(at, task, **changes):
    """Turn the last status event into one an older server wrote."""
    async with at.factory() as db:
        event = await db.scalar(select(TaskEvent).where(TaskEvent.task_id == task, TaskEvent.event_type == "status_changed")
                                .order_by(TaskEvent.id.desc()).limit(1))
        fields = {key: value for key, value in {**json.loads(event.payload), **changes}.items() if value is not None}
        await db.execute(update(TaskEvent).where(TaskEvent.id == event.id).values(payload=json.dumps(fields)))
        await db.commit()


async def an_old_event_names_nobody(at, task):
    await at.owner_command(task, "start_manual")
    await _rewrite_event(at, task, principal_id=None)


async def an_event_cannot_be_read(at, task):
    await at.owner_command(task, "start_manual")
    async with at.factory() as db:
        await db.execute(update(TaskEvent).where(TaskEvent.task_id == task, TaskEvent.event_type == "status_changed").values(payload="[]"))
        await db.commit()


async def an_import_sets_the_status(at, task):
    # A file import writes the status of the file and no event for it.
    async with at.factory() as db:
        await db.execute(update(Task).where(Task.id == task).values(status="active"))
        await db.commit()


async def a_provenance_record_cannot_be_read(at, task):
    async with at.factory() as db:
        db.add(TaskEvent(task_id=task, event_type="manual_provenance_recorded", actor_type="user", payload="{}"))
        await db.commit()


@pytest.mark.parametrize("way", [the_shared_admin_key_starts, the_shared_admin_key_finishes, the_shared_admin_key_writes_the_evidence,
                                 a_local_browser_starts, github_automation_starts, an_old_event_names_nobody, an_event_cannot_be_read,
                                 an_import_sets_the_status, a_provenance_record_cannot_be_read], ids=lambda way: way.__name__)
async def test_a_history_that_does_not_name_signed_in_people_needs_another_reviewer(managed_store, monkeypatch, way):  # noqa: F811
    async with desk(managed_store, monkeypatch) as at:
        task = await at.new_task()
        await way(at, task)
        await at.owner_finishes(task)
        await at.owner_is_refused(task, "unrecorded")
        reviewed = await at.other.review(task)
        assert reviewed.status_code == 200 and reviewed.json()["status"] == "closed", reviewed.text


async def test_a_present_status_without_an_event_is_a_gap(managed_store, monkeypatch):  # noqa: F811
    async with desk(managed_store, monkeypatch) as at:
        task = await at.new_task()
        await at.owner_finishes(task)
        async with at.factory() as db:
            last = await db.scalar(select(func.max(TaskEvent.id)).where(TaskEvent.task_id == task, TaskEvent.event_type == "status_changed"))
            await db.execute(update(TaskEvent).where(TaskEvent.id == last).values(event_type="note"))
            await db.commit()
        await at.owner_is_refused(task, "unrecorded")


async def _backlog_restore(at, http, snapshot_id):
    async with at.factory() as db:
        versions = dict((await db.execute(select(Task.id, Task.version).where(
            Task.project_id == at.scenario.projects[0], Task.iteration_id.is_(None)))).all())
    restored = await http.post(f"/api/projects/{at.scenario.projects[0]}/backlog/snapshots/{snapshot_id}/restore",
                               json={"expected_versions": versions, "reason": "Go back"})
    assert restored.status_code == 200, restored.text


async def _capture_backlog(at):
    from app.authority import Authority
    from app.services.backlog_snapshot_service import BacklogSnapshotService
    async with at.factory() as db:
        db.info["authority"] = Authority(None, "system", workspace_role="operator")
        saved = await BacklogSnapshotService(db).capture(at.scenario.projects[0])
        await db.commit()
        return saved


@pytest.mark.parametrize("case", ["people", "agent-before", "agent-restores-started-work", "older-restore"])
async def test_a_restored_task_keeps_its_history_while_it_was_never_deleted(managed_store, monkeypatch, case):  # noqa: F811
    async with desk(managed_store, monkeypatch) as at:
        task = await at.new_task(backlog=True)
        planned = await _capture_backlog(at)
        if case == "agent-before":
            await starts_a_run(at, task)
        await at.owner_command(task, "start_manual")
        started = await _capture_backlog(at)
        await _backlog_restore(at, at.owner.http, planned)
        if case == "agent-restores-started-work":
            async with client(**{"X-Agent-API-Key": at.keys["admin"]}) as agent:
                await _backlog_restore(at, agent, started)
        elif case == "older-restore":
            async with at.factory() as db:
                await db.execute(update(TaskEvent).where(TaskEvent.task_id == task, TaskEvent.event_type == "backlog_snapshot_restored")
                                 .values(payload=json.dumps({"principal_id": 1})))
                await db.commit()
        if case != "agent-restores-started-work":
            await at.owner_command(task, "start_manual")
        assert (await at.owner.progress(task)).status_code == 200
        await at.set_status(at.owner, task, "resolved")
        if case == "people":
            await at.owner_accepts(task)
        else:
            await at.owner_is_refused(task, "unrecorded" if case == "older-restore" else "by_agent")


async def _iteration_restore(at, name_part):
    path = f"/api/iterations/{at.scenario.iterations[0]}/snapshots"
    async with client(**{"X-Admin-API-Key": ADMIN_KEY}) as shared:
        name = next(item["filename"] for item in (await shared.get(path)).json() if name_part in item["filename"])
        restored = await shared.post(f"{path}/{name}/restore", json={"confirm": True})
        assert restored.status_code == 200, restored.text


async def test_restoring_an_iteration_to_planned_work_does_not_take_it_from_the_owner(managed_store, monkeypatch):  # noqa: F811
    async with desk(managed_store, monkeypatch) as at:
        task = await at.new_task()
        await at.owner_command(task, "start_manual")
        await _iteration_restore(at, "before_task_command")
        async with at.factory() as db:
            assert await db.scalar(select(Task.status).where(Task.id == task)) == "planned"
        await at.owner_finishes(task)
        await at.owner_accepts(task)


async def test_a_restore_cannot_present_a_state_the_task_never_had(managed_store, monkeypatch):  # noqa: F811
    async with desk(managed_store, monkeypatch) as at:
        task = await at.new_task()
        await at.owner_finishes(task)
        async with at.factory() as db:
            await db.execute(update(TaskEvent).where(TaskEvent.task_id == task, TaskEvent.event_type == "status_changed").values(
                event_type="snapshot_task_restored", payload=json.dumps({"status": "resolved", "principal_id": 1})))
            await db.commit()
        await at.owner_is_refused(task, "unrecorded")


@pytest.mark.parametrize("scope", ["iteration", "backlog"])
async def test_a_deleted_and_restored_task_has_lost_its_history(managed_store, monkeypatch, scope):  # noqa: F811
    async with desk(managed_store, monkeypatch) as at:
        task = await at.new_task(backlog=scope == "backlog")
        await starts_a_run(at, task)
        if scope == "backlog":
            saved = await _capture_backlog(at)
        deleted = await at.owner.http.delete(f"/api/tasks/{task}", params={"expected_version": await at.version(task)})
        assert deleted.is_success, deleted.text
        if scope == "backlog":
            await _backlog_restore(at, at.owner.http, saved)
        else:
            await _iteration_restore(at, f"before_delete_task_{task}")
        async with at.factory() as db:
            # The run still exists, but nothing leads from the task to it any more.
            assert await db.scalar(select(AgentRun.id)) and await db.scalar(select(AgentRun.id).where(AgentRun.task_id == task)) is None
        if scope == "iteration":
            await at.owner_finishes(task)
        else:
            await at.owner_command(task, "start_manual")
            assert (await at.owner.progress(task)).status_code == 200
            await at.set_status(at.owner, task, "resolved")
        await at.owner_is_refused(task, "unrecorded")


@pytest.mark.parametrize("start", ["manual", "status-control"])
async def test_every_refusal_names_a_step_that_can_be_carried_out(managed_store, monkeypatch, start):  # noqa: F811
    """Follow each step literally, as an agent-free owner meets them, for work started either way."""
    async with desk(managed_store, monkeypatch) as at:
        task, owner = await at.new_task(), at.owner

        async def begin():
            await (at.owner_command(task, "start_manual") if start == "manual" else at.set_status(owner, task, "active"))

        async def told(code, kind, status=422):
            """The step of the refused acceptance and of the refused review, which must agree."""
            steps = [refusal(await attempt(task), status, code, kind)["next_step"] for attempt in (owner.accept_as_owner, owner.review)]
            assert steps[0] == steps[1]
            return steps[0]

        async def follow(step, **body):
            method, path = step["commands"]["rest"].split(" ")
            followed = await owner.http.request(method, path, json={"expected_version": await at.version(task), "reason": "Next step", **body}
                                                if method != "GET" else None)
            assert followed.status_code == 200, followed.text

        await begin()
        assert (await owner.command(task, "block", "Waiting for a price")).status_code == 200
        await follow(await told("task_blocked", "unblock_task"), action="unblock")

        # A deferred task cannot be finished before the mark is cleared; that step has no single command.
        marked = await owner.http.put(f"/api/tasks/{task}", json={"is_deferred": True, "expected_version": await at.version(task)})
        assert marked.status_code == 200, marked.text
        assert (await told("review_requires_resolved_leaf", "resume_deferred_work"))["commands"] == {}
        cleared = await owner.http.put(f"/api/tasks/{task}", json={"is_deferred": False, "expected_version": await at.version(task)})
        assert cleared.status_code == 200, cleared.text

        await follow(await told("review_requires_resolved_leaf", "finish_own_work"), status="resolved")

        saved = await owner.task(task)
        evidence = [{"criterion_id": item["id"], "criterion_revision": item["revision"], "state": "completed", "evidence": "Decided"}
                    for item in saved["brief"]["acceptance_criteria"]]
        step = refusal(await owner.accept_as_owner(task), 422, "brief_evidence_stale", "record_own_evidence")["next_step"]
        method, path = step["commands"]["rest"].split(" ")
        recorded = await owner.http.request(method, path, json={"expected_version": saved["version"], "criteria": evidence, "artifacts": []})
        assert recorded.status_code == 200, recorded.text

        assert (await owner.command(task, "block", "Waiting again")).status_code == 200
        await follow(await told("task_blocked", "unblock_task"), action="unblock")

        assert (await owner.command(task, "cancel")).status_code == 200
        await follow(refusal(await owner.accept_as_owner(task), 422, "review_requires_resolved_leaf", "reopen_canceled_work")["next_step"],
                     action="reopen")
        await follow(await told("review_requires_resolved_leaf", "finish_own_work"), status="resolved")
        assert (await owner.progress(task)).status_code == 200

        step = refusal(await owner.review(task), 403, "independent_review_required", "accept_own_work_as_owner")["next_step"]
        current = await owner.task(task)
        await follow(step, brief_revision=current["brief_revision"], artifact_revision=current["artifact_revision"], reason=REASON)
        assert (await owner.task(task))["status"] == "closed"


async def test_a_replaced_task_points_to_its_replacement_and_not_to_a_reopening_that_is_refused(managed_store, monkeypatch):  # noqa: F811
    async with desk(managed_store, monkeypatch) as at:
        original, fresh = await at.new_task(), await at.new_task(title="Decide again")
        await at.owner_finishes(original)
        await at.agent("pm", "agent_record_task_replacement", f"/api/agent/planning/tasks/{original}/replacement", {
            "replacement_task_id": fresh, "expected_original_version": await at.version(original),
            "expected_replacement_version": await at.version(fresh), "reason": "Start again", "owner_decision": "Start again",
            "base_commit_url": BASE, "carried_run_ids": []}, task_id=original)
        assert (await at.owner.command(original, "reopen")).status_code == 409
        for attempt in (at.owner.accept_as_owner, at.owner.review):
            detail = refusal(await attempt(original), 409, "task_replaced", "review_replacement")
            assert f"task {fresh}" in detail["message"]


async def test_work_an_agent_holds_is_not_sent_to_a_finish_that_is_refused(managed_store, monkeypatch):  # noqa: F811
    async with desk(managed_store, monkeypatch) as at:
        task = await at.new_task()
        await at.agent("admin", "agent_claim_task", f"/api/agent/tasks/{task}/claim", {}, task_id=task)
        await at.set_status(at.owner, task, "active")
        assert (await at.owner.command(task, "resolve_manual")).status_code == 409
        refusal(await at.owner.accept_as_owner(task), 422, "review_requires_resolved_leaf", "resolve_work_first")


async def test_a_contributor_is_not_told_that_a_person_did_an_agents_work(managed_store, monkeypatch):  # noqa: F811
    async with desk(managed_store, monkeypatch) as at:
        task = await at.new_task()
        for status in ("active", "resolved"):
            await at.patch(task, status)
        assert (await at.owner.progress(task)).status_code == 200
        detail = refusal(await at.owner.accept_as_owner(task), 403, "independent_review_required", "use_another_reviewer")
        assert detail["message"] == "You contributed to this work but are not its recorded executor, so another reviewer must review it."
        assert (await at.other.review(task)).status_code == 200


async def test_a_rejection_is_known_by_its_review_record(managed_store, monkeypatch):  # noqa: F811
    """The same status change without the reviewer's verdict is an agent taking work back."""
    async with desk(managed_store, monkeypatch) as at:
        task = await at.new_task()
        await rejects_in_review(at, task)
        await at.owner_finishes(task)
        async with at.factory() as db:
            record = await db.scalar(select(TaskReviewRecord).where(TaskReviewRecord.task_id == task))
            event = await db.scalar(select(TaskEvent).where(TaskEvent.task_id == task, TaskEvent.event_type == "status_changed",
                                                            TaskEvent.actor_type == "agent"))
            assert json.loads(event.payload)["version"] == record.task_version
            await db.execute(update(TaskEvent).where(TaskEvent.id == event.id).values(
                payload=json.dumps({**json.loads(event.payload), "version": record.task_version - 1})))
            await db.commit()
        await at.owner_is_refused(task, "by_agent")
