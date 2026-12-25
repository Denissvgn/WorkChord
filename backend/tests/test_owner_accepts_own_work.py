"""An owner closes work they did by hand themselves, and nobody comes closer to accepting an agent's work."""

import json

import pytest
from sqlalchemy import func, select, update

from app.authority import AuthorityError
from app.commands import command_transaction
from app.models.agent import AgentActor, AgentRun, AgentTaskAssignment, TaskEvent
from app.models.autonomy import AgentWorkPackage
from app.models.identity import CommandAudit, Principal, ProjectMembership, WorkspaceMembership
from app.models.project import Project
from app.models.release import Release
from app.models.task import Task, TaskDependency
from app.models.task_brief import TaskReviewRecord
from app.models.team_member import TeamMemberProfile
from app.models.user_session import UserSession
from app.services.agent_service import hash_api_key
from app.services.task_brief_service import TaskBriefService
from app.utils.time import utc_now
from tests.test_agent_admin_session import create_agent, csrf_of, open_session
from tests.test_delivery_merge_gate import agent_api
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_managed_authority import client, managed_store  # noqa: F401
from tests.test_observer_sessions import pair_managed


DECISIONS = ("Which database the report uses", "Who may open the report")
REASON = "I made both decisions myself"
ADMIN_KEY = "managed-operator-fixture"


class Person:
    """A signed-in person working on tasks through the public routes."""

    def __init__(self, http):
        self.http = http

    async def task(self, task_id):
        return (await self.http.get(f"/api/tasks/{task_id}/detail")).json()["task"]

    async def command(self, task_id, action, reason="Next step"):
        task = await self.task(task_id)
        return await self.http.post(f"/api/tasks/{task_id}/commands",
                                    json={"action": action, "expected_version": task["version"], "reason": reason})

    async def progress(self, task_id, **changes):
        """Save the evidence of every criterion; ``changes`` replaces single evidence texts by criterion."""
        task = await self.task(task_id)
        criteria = [{"criterion_id": item["id"], "criterion_revision": item["revision"], "state": "completed",
                     "evidence": changes.get(item["id"], f"Decided: {item['text']}")}
                    for item in task["brief"]["acceptance_criteria"]]
        for item in criteria:
            if not item["evidence"]:
                item["state"] = "pending"
        return await self.http.post(f"/api/tasks/{task_id}/progress", json={
            "expected_version": task["version"], "criteria": criteria, "artifacts": []})

    async def do_by_hand(self, task_id):
        for step in (self.command(task_id, "start_manual"), self.progress(task_id), self.command(task_id, "resolve_manual")):
            response = await step
            assert response.status_code == 200, response.text

    async def write(self, task_id, path, *, headers=None, **changes):
        task = await self.task(task_id)
        body = {"expected_version": task["version"], "brief_revision": task["brief_revision"],
                "artifact_revision": task["artifact_revision"], "reason": REASON}
        return await self.http.post(f"/api/tasks/{task_id}/{path}", json={**body, **changes}, headers=headers)

    async def accept_as_owner(self, task_id, **changes):
        return await self.write(task_id, "owner-acceptance", **changes)

    async def review(self, task_id, verdict="accept", **changes):
        return await self.write(task_id, "review", verdict=verdict, evidence="", **changes)

    async def actions(self, task_id):
        return {item["action"]: item for item in (await self.http.get(f"/api/tasks/{task_id}/actions")).json()["actions"]}


def signed_in(managed_store, index=0, **headers):  # noqa: F811
    return client(managed_store[2][index], **{"X-CSRF-Token": f"csrf-{index}", "Origin": "https://test", **headers})


def refusal(response, status, code, step):
    assert response.status_code == status, response.text
    detail = response.json()["detail"]
    assert isinstance(detail, dict), detail
    assert (detail.get("code"), (detail.get("next_step") or {}).get("kind")) == (code, step), detail
    return detail


async def decision_task(factory, scenario, *, title="Decide how the report works", **fields):
    async with factory() as db:
        task = Task(title=title, project_id=scenario.projects[0], iteration_id=scenario.iterations[0], effort_days=1,
                    effort_hours=8, brief_revision=1, brief={
                        "schema_version": 1, "goal": title, "context": "", "scope": "", "exclusions": "", "verification": "",
                        "artifact_expectations": "", "acceptance_criteria": [
                            {"id": f"decision-{index}", "revision": 1, "text": text, "verification": ""}
                            for index, text in enumerate(DECISIONS)]}, **fields)
        db.add(task)
        await db.commit()
        return task.id


async def roles(managed_store, first="owner", second=None):  # noqa: F811
    """Give the first person a workspace role, and the second one a workspace role or review rights in the project."""
    factory, scenario, _, people = managed_store
    async with factory() as db:
        db.add(WorkspaceMembership(principal_id=people[0], role=first))
        if second:
            db.add(WorkspaceMembership(principal_id=people[1], role=second))
        else:
            db.add(ProjectMembership(principal_id=people[1], project_id=scenario.projects[0], role="manager"))
        await db.commit()


async def still_open(factory, task_id):
    async with factory() as db:
        assert (await db.get(Task, task_id)).status == "resolved"
        assert await db.scalar(select(func.count(TaskReviewRecord.id)).where(TaskReviewRecord.task_id == task_id)) == 0


@pytest.mark.parametrize("role", ["owner", "operator"])
async def test_an_owner_closes_their_own_decision_task_and_it_never_reads_as_a_review(managed_store, role):  # noqa: F811
    factory, scenario, _, people = managed_store
    await roles(managed_store, role)
    task_id = await decision_task(factory, scenario)
    async with factory() as db:
        release = Release(name="Decisions", project_id=scenario.projects[0], tasks=[await db.get(Task, task_id)])
        db.add(release)
        await db.commit()
    async with signed_in(managed_store, **{"X-Correlation-ID": "own-work"}) as http:
        owner = Person(http)
        await owner.do_by_hand(task_id)
        assert (await owner.actions(task_id)).get("accept_as_owner") == {
            "action": "accept_as_owner", "allowed": True, "blockers": []}

        accepted = await owner.accept_as_owner(task_id)
        assert accepted.status_code == 200, accepted.text
        assert accepted.json()["status"] == "closed" and accepted.json()["is_accepted"] is True

        reviews = (await http.get(f"/api/tasks/{task_id}/reviews")).json()
        assert [(row["verdict"], row["kind"], row["principal_id"], row["reason"]) for row in reviews] == [
            ("accept", "owner_override", people[0], REASON)]
        assert (await http.get(f"/api/tasks/{task_id}/reviews/current")).json()["review"]["kind"] == "owner_override"
        counts = (await http.get(f"/api/releases/{release.id}")).json()
        assert (counts["implemented_tasks"], counts["accepted_tasks"], counts["acceptance_unknown_tasks"]) == (1, 0, 1)
        metrics = (await http.get("/api/tasks/delivery-metrics", params={"project_id": scenario.projects[0]})).json()
        assert (metrics["acceptance_events"], metrics["owner_override_acceptance_events"]) == (1, 1)
        closed = await owner.task(task_id)
        assert [item["evidence"] for item in closed["progress"]["criteria"]] == [f"Decided: {text}" for text in DECISIONS]
        assert closed["is_accepted"] and not closed["acceptance_unknown"]
        # Closed work offers no acceptance, and asking for one names the state.
        assert "accept_as_owner" not in await owner.actions(task_id)
        refusal(await owner.accept_as_owner(task_id), 422, "review_requires_resolved_leaf", "resolve_work_first")
    async with factory() as db:
        event = await db.scalar(select(TaskEvent).where(TaskEvent.task_id == task_id,
                                                        TaskEvent.event_type == "owner_acceptance_override"))
        assert json.loads(event.payload)["reason"] == REASON and json.loads(event.payload)["principal_id"] == people[0]
        audits = (await db.scalars(select(CommandAudit).where(CommandAudit.action == "tasks:review",
                                                              CommandAudit.correlation_id == "own-work"))).all()
        assert audits and all(row.details["owner_acceptance_override_task_ids"] == [task_id] and row.reason == REASON
                              for row in audits)


async def test_work_finished_with_the_status_control_is_own_work_too(managed_store):  # noqa: F811
    factory, scenario, _, _ = managed_store
    await roles(managed_store)
    today = utc_now().date()
    task_id = await decision_task(factory, scenario, start_date=today, end_date=today)
    async with signed_in(managed_store) as http:
        owner = Person(http)
        for status in ("active", "resolved"):
            task = await owner.task(task_id)
            moved = await http.put(f"/api/tasks/{task_id}/status", json={"status": status, "expected_version": task["version"]})
            assert moved.status_code == 200, moved.text
        assert (await owner.progress(task_id)).status_code == 200
        assert (await owner.task(task_id))["execution_mode"] == "scheduled"
        assert (await owner.accept_as_owner(task_id)).status_code == 200


async def test_the_refused_review_and_the_owner_acceptance_no_longer_point_at_each_other(managed_store):  # noqa: F811
    factory, scenario, _, _ = managed_store
    await roles(managed_store)
    task_id = await decision_task(factory, scenario)
    async with signed_in(managed_store) as http:
        owner = Person(http)
        await owner.do_by_hand(task_id)
        for verdict in ("accept", "reject"):
            detail = refusal(await owner.review(task_id, verdict), 403, "independent_review_required", "accept_own_work_as_owner")
            assert detail["next_step"]["ui_action"] == "accept_as_owner"
        actions = await owner.actions(task_id)
        for name in ("review", "accept_review"):
            assert [(item["code"], item["next_step"]["kind"]) for item in actions[name]["blockers"]] == [
                ("independent_review_required", "accept_own_work_as_owner")]
        # Follow the step the refusal names, literally.
        method, path = detail["next_step"]["commands"]["rest"].split(" ")
        task = await owner.task(task_id)
        followed = await http.request(method, path, json={"expected_version": task["version"], "reason": REASON,
            "brief_revision": task["brief_revision"], "artifact_revision": task["artifact_revision"]})
        assert followed.status_code == 200 and followed.json()["status"] == "closed"


async def test_missing_evidence_and_an_empty_reason_are_refused_with_a_step_that_works(managed_store):  # noqa: F811
    factory, scenario, _, _ = managed_store
    await roles(managed_store)
    task_id = await decision_task(factory, scenario)
    async with signed_in(managed_store) as http:
        owner = Person(http)
        await owner.command(task_id, "start_manual")
        # Unfinished work: finish it first.
        refusal(await owner.accept_as_owner(task_id), 422, "review_requires_resolved_leaf", "finish_own_work")
        refusal(await owner.review(task_id), 422, "review_requires_resolved_leaf", "finish_own_work")
        assert (await owner.progress(task_id, **{"decision-1": ""})).status_code == 200
        assert (await owner.command(task_id, "resolve_manual")).status_code == 200
        for headers in (None, {"X-Review-Override": "true", "X-Command-Reason": "Mine"}):
            # The review override header never waives the evidence of an owner acceptance.
            detail = refusal(await owner.accept_as_owner(task_id, headers=headers), 422, "criterion_evidence_missing",
                             "record_own_evidence")
        assert detail["next_step"]["commands"] == {"rest": f"POST /api/tasks/{task_id}/progress"}
        offered = (await owner.actions(task_id))["accept_as_owner"]
        assert not offered["allowed"]
        assert [(item["code"], item["next_step"]["kind"]) for item in offered["blockers"]] == [
            ("criterion_evidence_missing", "record_own_evidence")]
        assert (await owner.progress(task_id)).status_code == 200
        for reason in ("", "   "):
            assert (await owner.accept_as_owner(task_id, reason=reason)).status_code == 422
        await still_open(factory, task_id)

        # An edited criterion makes the evidence stale; saving it again is the step.
        task = await owner.task(task_id)
        brief = task["brief"]
        brief["acceptance_criteria"][0]["text"] = "Which database the report reads"
        edited = await http.put(f"/api/tasks/{task_id}/brief", json={"expected_version": task["version"], "brief": brief})
        assert edited.status_code == 200, edited.text
        refusal(await owner.accept_as_owner(task_id), 422, "brief_evidence_stale", "record_own_evidence")
        assert (await owner.progress(task_id)).status_code == 200
        old = (await owner.task(task_id))["version"] - 1
        stale = await owner.accept_as_owner(task_id, expected_version=old)
        assert stale.status_code == 409, stale.text
        older = await owner.accept_as_owner(task_id, artifact_revision=0)
        assert older.status_code == 422 and "Read the task again" in older.text
        assert (await owner.accept_as_owner(task_id)).status_code == 200


async def test_blocked_and_canceled_own_work_names_the_step_that_leads_to_acceptance(managed_store):  # noqa: F811
    factory, scenario, _, _ = managed_store
    await roles(managed_store)
    task_id = await decision_task(factory, scenario)
    async with signed_in(managed_store) as http:
        owner = Person(http)
        await owner.do_by_hand(task_id)
        assert (await owner.command(task_id, "block", "Waiting for a price")).status_code == 200
        for attempt in (owner.accept_as_owner, owner.review):
            assert "Waiting for a price" in refusal(await attempt(task_id), 422, "task_blocked", "unblock_task")["message"]
        assert (await owner.actions(task_id))["accept_as_owner"]["blockers"][0]["code"] == "task_blocked"
        assert (await owner.command(task_id, "unblock")).status_code == 200
        assert (await owner.command(task_id, "cancel")).status_code == 200
        refusal(await owner.accept_as_owner(task_id), 422, "review_requires_resolved_leaf", "reopen_canceled_work")
        assert (await owner.command(task_id, "reopen")).status_code == 200
        assert (await owner.progress(task_id)).status_code == 200
        assert (await owner.command(task_id, "resolve_manual")).status_code == 200
        assert (await owner.accept_as_owner(task_id)).status_code == 200


async def test_an_unfinished_prerequisite_and_a_pending_merge_still_hold_own_work(managed_store, monkeypatch):  # noqa: F811
    from app.services import delivery_merge_gate
    factory, scenario, _, _ = managed_store
    await roles(managed_store)
    first, task_id = await decision_task(factory, scenario, title="Choose the vendor"), await decision_task(factory, scenario)
    async with signed_in(managed_store) as http:
        owner = Person(http)
        for item in (first, task_id):
            await owner.do_by_hand(item)
        async with factory() as db:
            db.add(TaskDependency(task_id=task_id, depends_on_id=first))
            await db.commit()
        refusal(await owner.accept_as_owner(task_id), 409, "prerequisites_not_closed", "close_prerequisites")
        assert (await owner.accept_as_owner(first)).status_code == 200

        hold = delivery_merge_gate._hold(task_id, "open", "example/project#7")
        real = delivery_merge_gate.merge_hold

        async def pending(db, task):
            return hold

        monkeypatch.setattr(delivery_merge_gate, "merge_hold", pending)
        refusal(await owner.accept_as_owner(task_id), 409, "delivery_merge_pending", "wait_for_delivery_merge")
        monkeypatch.setattr(delivery_merge_gate, "merge_hold", real)
        assert (await owner.accept_as_owner(task_id)).status_code == 200


async def test_a_summary_is_never_accepted_as_own_work(managed_store):  # noqa: F811
    factory, scenario, _, _ = managed_store
    await roles(managed_store)
    async with signed_in(managed_store) as http:
        refusal(await Person(http).accept_as_owner(scenario.tasks["parent"]), 422, "review_requires_resolved_leaf",
                "resolve_work_first")


async def test_other_work_keeps_its_ordinary_review(managed_store):  # noqa: F811
    factory, scenario, _, people = managed_store
    await roles(managed_store)
    done_by_another = await decision_task(factory, scenario, title="Another person's work")
    evidence_by_owner = await decision_task(factory, scenario, title="Another person's work with the owner's evidence")
    unrecorded = await decision_task(factory, scenario, title="Nobody recorded", status="resolved", progress={
        "brief_revision": 1, "artifact_revision": 0, "artifacts": [], "criteria": [
            {"criterion_id": f"decision-{index}", "criterion_revision": 1, "state": "completed", "evidence": "Seen"}
            for index in range(2)]})
    async with signed_in(managed_store) as http, signed_in(managed_store, 1) as other_http:
        owner, other = Person(http), Person(other_http)
        await other.do_by_hand(done_by_another)
        await other.do_by_hand(evidence_by_owner)
        assert (await owner.progress(evidence_by_owner)).status_code == 200
        for task_id in (done_by_another, unrecorded):
            assert not (await owner.actions(task_id))["accept_as_owner"]["allowed"]
            for headers in (None, {"X-Review-Override": "true", "X-Command-Reason": "Mine"}):
                refusal(await owner.accept_as_owner(task_id, headers=headers), 409, "owner_override_not_required", "use_ordinary_review")
            followed = await owner.review(task_id)
            assert followed.status_code == 200 and followed.json()["status"] == "closed", followed.text
            assert (await http.get(f"/api/tasks/{task_id}/reviews/current")).json()["review"]["kind"] == "review"
        # The owner contributed the evidence, so an ordinary review is not open to them either.
        for attempt in (owner.accept_as_owner, owner.review):
            refusal(await attempt(evidence_by_owner), 403, "independent_review_required", "use_another_reviewer")
        # A person who did not do the work may review it, which is what the step says.
        own = await decision_task(factory, scenario, title="The owner's own work")
        await owner.do_by_hand(own)
        assert (await other.review(own)).status_code == 200


AGENT_TRACES = {
    "failed-run": lambda task, actor: [AgentRun(task_id=task.id, actor_id=actor.id, status="failed", ended_at=utc_now())],
    "fulfilled-assignment": lambda task, actor: [AgentTaskAssignment(
        task_id=task.id, actor_id=actor.id, purpose="execution", state="fulfilled", task_version=1)],
    "claim-without-a-run": lambda task, actor: [TaskEvent(
        task_id=task.id, event_type="task_claimed", actor_type="agent", actor_id=actor.id, payload="{}")],
    "submission-event": lambda task, actor: [TaskEvent(
        task_id=task.id, event_type="agent.work_submitted", actor_type="agent", actor_id=actor.id, payload="{}")],
    "resolved-by-an-agent": lambda task, actor: [TaskEvent(
        task_id=task.id, event_type="status_changed", actor_type="agent", actor_id=actor.id,
        payload='{"from_status": "active", "to_status": "resolved"}')],
    "provenance-names-an-agent": lambda task, actor: [TaskEvent(
        task_id=task.id, event_type="manual_provenance_recorded", actor_type="user", payload="{}")],
    "work-package": lambda task, actor: [AgentWorkPackage(
        package_key="decision", package_version=1, execution_task_id=task.id, state="planned", artifact_set_digest="a" * 64,
        contract_manifest_digest="b" * 64, source_contract_digest="c" * 64, creation_request_digest="d" * 64,
        external_journal_revision=1)],
    "live-claim": lambda task, actor: [],
    "carried-run": lambda task, actor: [],
}


@pytest.mark.parametrize("trace", AGENT_TRACES)
async def test_one_agent_attempt_keeps_the_independent_review_for_good(managed_store, monkeypatch, trace):  # noqa: F811
    from app.services import task_replacement_service
    factory, scenario, _, _ = managed_store
    await roles(managed_store)
    task_id = await decision_task(factory, scenario)
    async with signed_in(managed_store) as http, signed_in(managed_store, 1) as other_http:
        owner = Person(http)
        await owner.do_by_hand(task_id)
        async with factory() as db:
            task, actor = await db.get(Task, task_id), await db.get(AgentActor, scenario.actors[0])
            db.add_all(AGENT_TRACES[trace](task, actor))
            if trace == "live-claim":
                task.claimed_by = actor.id
            await db.commit()
        if trace == "carried-run":
            async def carried(db, task):
                return [{"run_id": 5, "profile_id": 1, "publisher_key": "example", "actor_id": 1}]
            monkeypatch.setattr(task_replacement_service, "carried_contributors", carried)
        for headers in (None, {"X-Review-Override": "true", "X-Command-Reason": "Mine"}):
            detail = refusal(await owner.accept_as_owner(task_id, headers=headers), 403, "independent_review_required", "use_another_reviewer")
        assert "agent has worked" in detail["message"]
        refusal(await owner.review(task_id), 403, "independent_review_required", "use_another_reviewer")
        actions = await owner.actions(task_id)
        assert not actions["accept_as_owner"]["allowed"]
        assert actions["accept_review"]["blockers"][0]["next_step"]["kind"] == "use_another_reviewer"
        await still_open(factory, task_id)
        if trace not in {"live-claim", "work-package"}:
            # The step works: somebody who did not contribute reviews the work.
            assert (await Person(other_http).review(task_id)).status_code == 200


async def test_evidence_an_agent_wrote_stays_agent_work_after_the_owner_replaces_it(managed_store):  # noqa: F811
    from app.models.task_brief import TaskProgressRecord
    factory, scenario, _, _ = managed_store
    await roles(managed_store)
    task_id = await decision_task(factory, scenario)
    async with factory() as db:
        principal = await db.scalar(select(Principal).where(Principal.agent_actor_id == scenario.actors[0]))
        db.add(TaskProgressRecord(task_id=task_id, original_task_id=task_id, task_version=1, brief_revision=1,
                                  artifact_revision=1, principal_id=principal.id, payload={"criteria": [], "artifacts": []}))
        await db.commit()
    async with signed_in(managed_store) as http:
        owner = Person(http)
        await owner.do_by_hand(task_id)
        assert (await owner.progress(task_id)).status_code == 200
        refusal(await owner.accept_as_owner(task_id), 403, "independent_review_required", "use_another_reviewer")


@pytest.mark.parametrize("state", ["queued", "cancelled"])
async def test_an_offered_assignment_that_never_began_and_an_agents_review_are_not_agent_work(managed_store, state):  # noqa: F811
    factory, scenario, _, _ = managed_store
    await roles(managed_store)
    task_id = await decision_task(factory, scenario)
    async with signed_in(managed_store) as http:
        owner = Person(http)
        await owner.do_by_hand(task_id)
        async with factory() as db:
            db.add_all([
                AgentTaskAssignment(task_id=task_id, actor_id=scenario.actors[0], purpose="execution", state=state, task_version=1),
                AgentTaskAssignment(task_id=task_id, actor_id=scenario.actors[1], purpose="verification", state="fulfilled", task_version=1),
                TaskEvent(task_id=task_id, event_type="agent.verification_verdict", actor_type="agent",
                          actor_id=scenario.actors[1], payload='{"verdict": "reject"}'),
                TaskEvent(task_id=task_id, event_type="status_changed", actor_type="agent", actor_id=scenario.actors[1],
                          payload='{"from_status": "resolved", "to_status": "active"}'),
                TaskEvent(task_id=task_id, event_type="status_changed", actor_type="agent", actor_id=scenario.actors[1],
                          payload='{"from_status": "postponed", "to_status": "resolved"}')])
            await db.commit()
        assert (await owner.accept_as_owner(task_id)).status_code == 200


async def test_an_agent_that_only_planned_the_decisions_does_not_stand_in_the_owners_way(managed_store):  # noqa: F811
    factory, scenario, _, _ = managed_store
    await roles(managed_store)
    actor_id, key = await create_agent("decision-planner", ["planning:read", "planning:write", "tasks:read", "tasks:write", "events:write"])
    async with factory() as db:
        principal = await db.scalar(select(Principal).where(Principal.agent_actor_id == actor_id))
        if principal is None:
            principal = Principal(kind="agent", display_name="Planner", agent_actor_id=actor_id)
            db.add(principal)
            await db.flush()
        db.add(ProjectMembership(principal_id=principal.id, project_id=scenario.projects[0], role="editor"))
        await db.commit()
    async with client(**{"X-Agent-API-Key": key}) as agent, signed_in(managed_store) as http:
        created = await agent.post("/api/agent/tasks", params={"iteration_id": scenario.iterations[0]},
                                   headers={"Idempotency-Key": "file-decisions"}, json={
            "title": "Decide the report", "project_id": scenario.projects[0], "effort_hours": 1,
            "brief": {"goal": "Decide", "acceptance_criteria": [{"text": text} for text in DECISIONS]}})
        assert created.status_code == 201, created.text
        task_id, task = created.json()["id"], created.json()
        brief = {**task["brief"], "context": "The owner decides both."}
        edited = await agent.put(f"/api/tasks/{task_id}/brief", json={"expected_version": task["version"], "brief": brief})
        assert edited.status_code == 200, edited.text
        # Agents cannot join the discussion; the note they leave on a task is a timeline event.
        note = await agent.post(f"/api/agent/tasks/{task_id}/events", headers={"Idempotency-Key": "note"},
                                json={"event_type": "agent.progress", "payload": {"summary": "Please file both decisions here."}})
        assert note.is_success, note.text
        async with factory() as db:
            by_agent = (await db.scalars(select(TaskEvent.event_type).where(TaskEvent.task_id == task_id, TaskEvent.actor_type == "agent"))).all()
        assert {"task_created", "brief_changed", "agent.progress"} <= set(by_agent)

        owner = Person(http)
        await owner.do_by_hand(task_id)
        assert (await owner.accept_as_owner(task_id)).status_code == 200


async def test_people_without_owner_rights_and_read_only_sessions_cannot_use_it(managed_store):  # noqa: F811
    factory, scenario, tokens, people = managed_store
    await roles(managed_store)
    task_id = await decision_task(factory, scenario)
    async with signed_in(managed_store, 1) as http, signed_in(managed_store) as owner_http:
        # A project manager who did the work themselves is not an owner or operator.
        manager = Person(http)
        await manager.do_by_hand(task_id)
        refusal(await manager.accept_as_owner(task_id), 403, "owner_acceptance_required", "sign_in_as_owner")
        refusal(await manager.review(task_id), 403, "independent_review_required", "use_another_reviewer")
        actions = await manager.actions(task_id)
        assert "accept_as_owner" not in actions
        assert actions["accept_review"]["blockers"][0]["next_step"]["kind"] == "use_another_reviewer"
        for role in ("viewer", "editor", "reviewer"):
            async with factory() as db:
                await db.execute(update(ProjectMembership).where(ProjectMembership.principal_id == people[1],
                    ProjectMembership.project_id == scenario.projects[0]).values(role=role))
                await db.commit()
            assert (await manager.accept_as_owner(task_id)).status_code == 403
        await still_open(factory, task_id)
        # The step works: an owner who did not contribute accepts it.
        assert (await Person(owner_http).review(task_id)).status_code == 200

        own = await decision_task(factory, scenario, title="The owner's own work")
        await Person(owner_http).do_by_hand(own)
        body = {"expected_version": (await Person(owner_http).task(own))["version"], "brief_revision": 1,
                "artifact_revision": 1, "reason": REASON}
        # A paired observer of the very same owner reads and changes nothing.
        observer = await pair_managed(tokens[0], "csrf-0")
        async with client(**{"Authorization": f"Bearer {observer['access_token']}"}) as watching:
            assert (await watching.post(f"/api/tasks/{own}/owner-acceptance", json=body)).status_code == 403
            assert "accept_as_owner" not in await Person(watching).actions(own)
        async with factory() as db:
            await db.execute(update(UserSession).where(UserSession.principal_id == people[0]).values(access="observe"))
            await db.commit()
        assert (await owner_http.post(f"/api/tasks/{own}/owner-acceptance", json=body)).status_code == 403
        await still_open(factory, own)


async def test_no_agent_or_shared_key_comes_closer_to_accepting_work(managed_store, monkeypatch):  # noqa: F811
    factory, scenario, _, _ = managed_store
    await roles(managed_store)
    own, by_agent = await decision_task(factory, scenario), await decision_task(factory, scenario, title="Agent work")
    async with signed_in(managed_store) as http:
        await Person(http).do_by_hand(own)
        version = (await Person(http).task(own))["version"]
    agents = {}
    async with factory() as db:
        for role, scopes in (("worker", ["work:execute", "tasks:read", "tasks:write"]), ("verifier", ["verification:read", "verification:write", "tasks:read", "tasks:write"]),
                             ("pm", ["planning:read", "planning:write", "tasks:read", "tasks:write"]), ("admin", ["admin"])):
            key = f"own-work-{role}-key"
            actor = AgentActor(name=f"own-work-{role}", display_name=role, role="worker" if role == "admin" else role,
                               api_key_hash=hash_api_key(key), scopes=json.dumps(scopes))
            db.add(actor)
            await db.flush()
            principal = Principal(kind="agent", display_name=role, agent_actor_id=actor.id)
            db.add(principal)
            await db.flush()
            db.add(ProjectMembership(principal_id=principal.id, project_id=scenario.projects[0], role="manager"))
            db.add(WorkspaceMembership(principal_id=principal.id, role="operator"))
            agents[role] = key, principal.id
        # The worker is the recorded executor of its own finished task, as the rule asks of a person.
        task = await db.get(Task, by_agent)
        task.status, task.executed_by_principal_id = "resolved", agents["worker"][1]
        await db.commit()
        agent_version = task.version
    override = {"X-Review-Override": "true", "X-Command-Reason": "I approve my own work"}
    bodies = {own: {"expected_version": version, "brief_revision": 1, "artifact_revision": 1, "reason": REASON},
              by_agent: {"expected_version": agent_version, "brief_revision": 1, "artifact_revision": 0, "reason": REASON}}
    credentials = {role: {"X-Agent-API-Key": key} for role, (key, _) in agents.items()}
    credentials["admin-key"] = {"X-Admin-API-Key": ADMIN_KEY}
    for name, headers in credentials.items():
        for extra in ({}, override):
            async with client(**headers, **extra) as caller:
                for task_id, body in bodies.items():
                    refused = await caller.post(f"/api/tasks/{task_id}/owner-acceptance", json=body)
                    assert refused.status_code == 403, (name, refused.text)
                    if refused.json()["detail"]["code"] == "owner_acceptance_required":
                        assert refused.json()["detail"]["next_step"]["kind"] == "sign_in_as_owner"
                    listed = await caller.get(f"/api/tasks/{task_id}/actions")
                    assert "accept_as_owner" not in listed.text, name
    # An agent's own browser session is read-only, whatever admin facts it may read.
    _, reader = await create_agent("own-work-reader", ["admin:read", "planning:read"])
    _, cookie = await open_session(reader)
    async with client(cookie, **{"X-CSRF-Token": await csrf_of(factory, cookie), "Origin": "https://test"}) as session:
        assert (await session.post(f"/api/tasks/{own}/owner-acceptance", json=bodies[own])).status_code == 403
        # Adding the admin key to an agent's session makes neither a person.
        mixed = await session.post(f"/api/tasks/{own}/owner-acceptance", json=bodies[own], headers={"X-Admin-API-Key": ADMIN_KEY})
        assert mixed.status_code in {401, 403}, mixed.text
    # No MCP tool accepts as owner, and the actions an agent reads there do not offer it.
    from app.mcp_server import mcp
    tools = {tool.name for tool in await mcp.list_tools()}
    assert not {name for name in tools if "owner_accept" in name or "accept_as_owner" in name}
    async with agent_api("mcp", factory, monkeypatch) as call:
        ok, listed = await call(agents["verifier"][0], "agent_get_task_actions", "GET", "", arguments={"task_id": own})
        assert ok, listed
        assert "accept_as_owner" not in {item["action"] for item in listed["actions"]}
    for task_id in bodies:
        await still_open(factory, task_id)


@pytest.mark.parametrize("profile", [False, True], ids=["without-a-profile", "with-a-profile"])
async def test_a_trusted_local_browser_without_a_signed_in_person_cannot_use_it(delivery_store, profile):  # noqa: F811
    from app.services.identity_service import digest
    factory, scenario, _ = delivery_store
    task_id = await decision_task(factory, scenario)
    token = "l" * 43
    async with factory() as db:
        person = TeamMemberProfile(seed_key="local-person", display_name="Local person", profile_kind="human", automation_enabled=False)
        db.add(person)
        await db.flush()
        db.add(UserSession(session_token_hash=digest(token), csrf_token="local", ip_address="127.0.0.1", user_agent="test",
                           local_profile_id=person.id if profile else None))
        await db.commit()
    async with client(token, **{"X-CSRF-Token": "local", "Origin": "https://test"}) as browser:
        local = Person(browser)
        await local.do_by_hand(task_id)
        assert "accept_as_owner" not in await local.actions(task_id)
        for headers in (None, {"X-Review-Override": "true", "X-Command-Reason": "Mine"}):
            refusal(await local.accept_as_owner(task_id, headers=headers), 403, "owner_acceptance_required", "sign_in_as_owner")
        if profile:
            refusal(await local.review(task_id), 403, "independent_review_required", "use_another_reviewer")
    await still_open(factory, task_id)


async def test_the_policy_keeps_its_own_rule_for_self_executed_work(managed_store):  # noqa: F811
    factory, scenario, _, _ = managed_store
    await roles(managed_store)
    task_id = await decision_task(factory, scenario)
    async with factory() as db:
        await db.execute(update(Project).where(Project.id == scenario.projects[0]).values(require_different_review_publisher=True))
        await db.commit()
    async with signed_in(managed_store) as http:
        owner = Person(http)
        await owner.do_by_hand(task_id)
        refusal(await owner.accept_as_owner(task_id), 403, "independent_review_required", "use_another_reviewer")
        assert not (await owner.actions(task_id))["accept_as_owner"]["allowed"]
        accepted = await owner.accept_as_owner(task_id, headers={"X-Review-Override": "true"})
        assert accepted.status_code == 200, accepted.text


async def test_the_grant_covers_one_task_at_one_revision_and_only_its_acceptance(managed_store):  # noqa: F811
    from app.authority import Authority
    factory, scenario, _, people = managed_store
    await roles(managed_store)
    first, second = await decision_task(factory, scenario), await decision_task(factory, scenario, title="Another decision")
    async with signed_in(managed_store) as http:
        for task_id in (first, second):
            await Person(http).do_by_hand(task_id)
    async with factory() as db:
        db.info["authority"] = Authority(people[0], "human", workspace_role="owner")
        service = TaskBriefService(db)
        async with command_transaction(db, mode="preview") as command:
            task, other = await db.get(Task, first), await db.get(Task, second)
            command.own_work_acceptances.add((task.id, task.brief_revision, task.artifact_revision))
            await service.require_review(task, accepting=True)
            for target, accepting in ((task, False), (other, True)):
                with pytest.raises(AuthorityError) as refused:
                    await service.require_review(target, accepting=accepting)
                assert refused.value.code == "independent_review_required"
            granted = (task.id, task.brief_revision, task.artifact_revision)
            command.own_work_acceptances = {(task.id, task.brief_revision, task.artifact_revision - 1)}
            with pytest.raises(AuthorityError):
                await service.require_review(task, accepting=True)
            # Under the different-publisher policy the grant for own work waives nothing.
            command.own_work_acceptances = {granted}
            command.owner_acceptance_overrides = {(task.id, task.version, task.brief_revision, task.artifact_revision)}
            await db.execute(update(Project).where(Project.id == task.project_id).values(require_different_review_publisher=True))
            with pytest.raises(AuthorityError) as refused:
                await service.require_review(task, accepting=True)
            assert refused.value.code == "independent_review_required"
