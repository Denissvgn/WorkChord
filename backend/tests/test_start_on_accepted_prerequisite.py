"""Work may start on a prerequisite that is accepted and only waits for its merge.

Accepting the dependant still waits until its prerequisites close, an iteration that
requires merged prerequisites keeps refusing, and a start whose prerequisite later
loses that acceptance is flagged without changing the dependant.
"""

import json
from datetime import date

import httpx
import pytest
from sqlalchemy import select

from app.main import app
from app.models.agent import AgentActor, AgentRun, AgentTaskAssignment, TaskEvent
from app.models.delivery_dependency import DeliveryDependency
from app.models.iteration import Iteration
from app.models.task import Task, TaskDependency
from app.models.task_merge_approval import TaskMergeApproval
from app.schemas.agent import AgentTaskPatch
from app.schemas.task import TaskCreate
from app.authority import Authority
from app.services.accepted_prerequisites import (
    START_EVENT, PrerequisitesNotClosed, acceptance_flags, awaiting_merge_approval, require_closed_prerequisites,
)
from app.services.agent_service import AgentService, hash_api_key
from app.services.delivery_dependency_service import DeliveryDependencyService
from app.services.execution_planning_window import task_context
from app.services.task_brief_service import TaskBriefService
from app.services.task_domain_service import TaskDomainService
from app.services.task_root_blocker_service import TaskRootBlockerService
from app.services.task_service import TaskService
from app.utils.time import utc_now
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_schedule_follows_actual_dates import (  # noqa: F401
    TODAY, _begin_next, _client, _headers, _seed, _submit, fixed_clock,
)

REPO = "https://github.com/example/project"
SHA_A, SHA_B = "a" * 40, "b" * 40


async def approve(db, task, verifier_id, *, sha=SHA_A, number=71):
    """Implemented work whose verifier passed the exact submitted candidate while its pull request is open."""
    await db.refresh(task)
    task.status = "resolved"
    db.add(AgentRun(task_id=task.id, actor_id=verifier_id, status="succeeded",
                    commit_url=f"{REPO}/commit/{sha}", pr_url=f"{REPO}/pull/{number}"))
    assignment = await db.scalar(select(AgentTaskAssignment).where(
        AgentTaskAssignment.task_id == task.id, AgentTaskAssignment.purpose == "verification"))
    if assignment is None:
        assignment = AgentTaskAssignment(task_id=task.id, actor_id=verifier_id, purpose="verification",
                                         state="queued", task_version=task.version)
        db.add(assignment)
    await db.flush()
    approval = TaskMergeApproval(
        task_id=task.id, assignment_id=assignment.id, actor_id=verifier_id, reviewed_task_version=task.version,
        brief_revision=task.brief_revision, artifact_revision=task.artifact_revision,
        task_context_digest=task_context(task), commit_sha=sha, pr_url=f"{REPO}/pull/{number}", hold_reason="open",
        evidence={"reviewed_head": sha}, state="pending", created_at=utc_now())
    db.add(approval)
    await db.commit()
    return approval


async def work(db, scenario, title, *, depends_on=(), iteration=None):
    task = await TaskService(db).create(iteration or scenario.iterations[0], TaskCreate(
        title=title, project_id=scenario.projects[0], effort_hours=8, depends_on=list(depends_on)))
    task.start_date, task.end_date = date(2026, 1, 21), date(2026, 1, 22)
    await db.commit()
    return task


async def start(db, task):
    await db.refresh(task)
    return await TaskService(db).change_status(task.id, "active", expected_version=task.version)


async def refuse(factory, task_id, match):
    """A refused start, in its own session: the refusal rolls its transaction back."""
    async with factory() as db:
        task = await db.get(Task, task_id)
        with pytest.raises(ValueError, match=match):
            await TaskService(db).change_status(task_id, "active", expected_version=task.version)


async def start_records(db, task_id):
    rows = (await db.scalars(select(TaskEvent.payload).where(
        TaskEvent.task_id == task_id, TaskEvent.event_type == START_EVENT).order_by(TaskEvent.id))).all()
    return [[(entry["task_id"], entry["approval_id"]) for entry in json.loads(row)["prerequisites"]] for row in rows]


async def test_admin_starts_on_accepted_prerequisites_and_the_start_records_them(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        linked = await work(db, scenario, "Shared parser")
        delivered = await work(db, scenario, "Schema migration")
        dependant = await work(db, scenario, "Report export", depends_on=[linked.id])
        db.add(DeliveryDependency(task_id=dependant.id, prerequisite_task_id=delivered.id))
        await db.commit()
        linked_approval = await approve(db, linked, scenario.actors[1])
        delivered.status = "resolved"
        await db.commit()

        # Implemented is not accepted: the delivery prerequisite still holds the start.
        await refuse(factory, dependant.id, "Delivery prerequisites must be accepted")
        delivered_approval = await approve(db, delivered, scenario.actors[1], number=72)

        (entry,) = await DeliveryDependencyService(db).projection(dependant.id)
        assert (entry["ready"], entry["reason"], entry["accepted_awaiting_merge"]) == (True, None, True)
        assert not await DeliveryDependencyService(db).ready(dependant.id, for_acceptance=True)
        actions = await TaskDomainService(db).allowed_actions(dependant.id)
        assert next(item for item in actions.actions if item.action == "start_manual").allowed

        started, _, _ = await start(db, dependant)
        assert started.status == "active"
        assert await start_records(db, dependant.id) == [[(linked.id, linked_approval.id),
                                                          (delivered.id, delivered_approval.id)]]
        # Starting changes nothing on the prerequisites.
        for prerequisite in (linked, delivered):
            await db.refresh(prerequisite)
            assert prerequisite.status == "resolved" and await awaiting_merge_approval(db, prerequisite) is not None


async def test_a_start_on_closed_or_merely_implemented_prerequisites_records_nothing(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        prerequisite = await work(db, scenario, "Shared parser")
        dependant = await work(db, scenario, "Report export", depends_on=[prerequisite.id])
        prerequisite.status = "resolved"
        await db.commit()
        await start(db, dependant)
        assert await start_records(db, dependant.id) == []


async def test_a_prerequisite_that_is_not_accepted_is_still_refused(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        unfinished = await work(db, scenario, "Shared parser")
        unfinished.status = "active"
        dependant = await work(db, scenario, "Report export", depends_on=[unfinished.id])
        await db.commit()
        await refuse(factory, dependant.id, "dependency 'Shared parser' is not complete")
        root = await TaskRootBlockerService(db).root_blocker(dependant.id)
        assert (root["task_id"], root["code"]) == (unfinished.id, "dependency_not_complete")

        # A delivery prerequisite whose approval no longer describes the work is not accepted.
        delivered = await work(db, scenario, "Schema migration")
        other = await work(db, scenario, "Usage report")
        db.add(DeliveryDependency(task_id=other.id, prerequisite_task_id=delivered.id))
        await db.commit()
        await approve(db, delivered, scenario.actors[1])
        delivered.artifact_revision += 1
        await db.commit()
        assert await awaiting_merge_approval(db, delivered) is None
        (hold,) = await DeliveryDependencyService(db).holds(other.id)
        assert (hold["reason"], hold["accepted_awaiting_merge"]) == ("prerequisite_acceptance_required", False)
        await refuse(factory, other.id, "Delivery prerequisites must be accepted")
        # Work waiting on that task names its delivery hold as the root blocker.
        last = await work(db, scenario, "Quarterly digest", depends_on=[other.id])
        root = await TaskRootBlockerService(db).root_blocker(last.id)
        assert (root["task_id"], root["code"]) == (other.id, "prerequisite_acceptance_required")
        # With a current approval the hold is gone; only the unfinished task itself remains.
        await approve(db, delivered, scenario.actors[1], number=74)
        root = await TaskRootBlockerService(db).root_blocker(last.id)
        assert (root["task_id"], root["code"]) == (other.id, "dependency_not_complete")


async def test_the_dependant_is_accepted_only_after_its_prerequisites_close(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        prerequisite = await work(db, scenario, "Shared parser")
        dependant = await work(db, scenario, "Report export", depends_on=[prerequisite.id])
        await approve(db, prerequisite, scenario.actors[1])
        await start(db, dependant)
        dependant = await db.get(Task, dependant.id)
        dependant.status = "resolved"
        await db.commit()

        with pytest.raises(PrerequisitesNotClosed) as refused:
            await TaskBriefService(db).require_review(dependant, accepting=True)
        assert refused.value.code == "prerequisites_not_closed"
        assert refused.value.prerequisites == [{"task_id": prerequisite.id, "title": "Shared parser", "status": "resolved"}]
        assert str(refused.value) == (f"Prerequisites must be closed before this work can be accepted: task {prerequisite.id} "
                                      f"'Shared parser' (resolved). Close task {prerequisite.id} first.")
        # A non-closing approval of the dependant may wait for its merge beside the prerequisite.
        await TaskBriefService(db).require_review(dependant, accepting=True, merge_gate=False)
        actions = await TaskDomainService(db).allowed_actions(dependant.id)
        accept = next(item for item in actions.actions if item.action == "accept_review")
        (blocker,) = accept.blockers
        assert not accept.allowed and blocker.code == "prerequisites_not_closed"
        assert f"Close task {prerequisite.id} first." in blocker.message
        assert blocker.next_step.kind == "close_prerequisites"

        # Over HTTP the review is refused with the code, the named prerequisite and the next step.
        dependant_id, prerequisite_id = dependant.id, prerequisite.id
        await db.refresh(dependant)
        body = {"expected_version": dependant.version, "brief_revision": dependant.brief_revision,
                "artifact_revision": dependant.artifact_revision, "verdict": "accept", "reason": "Checked", "evidence": "Ran it"}
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post(f"/api/tasks/{dependant_id}/review", json=body)
        assert response.status_code == 409, response.text
        detail = response.json()["detail"]
        assert detail["code"] == "prerequisites_not_closed" and detail["hidden_prerequisites"] == 0
        assert detail["prerequisites"] == [{"task_id": prerequisite_id, "title": "Shared parser", "status": "resolved"}]
        assert detail["next_step"]["kind"] == "close_prerequisites"

        prerequisite = await db.get(Task, prerequisite_id)
        prerequisite.status, prerequisite.accepted_at, prerequisite.accepted_version = "closed", utc_now(), prerequisite.version
        await db.commit()
        await TaskBriefService(db).require_review(await db.get(Task, dependant_id), accepting=True)


async def test_other_actions_on_a_dependant_with_open_prerequisites_still_apply(delivery_store):
    """Only accepting waits for closed prerequisites; the availability probe of every command does not."""
    from app.schemas.task_domain import TaskActionRequest
    factory, scenario, _ = delivery_store
    async with factory() as db:
        prerequisite = await work(db, scenario, "Shared parser")
        dependant = await work(db, scenario, "Report export", depends_on=[prerequisite.id])
        await approve(db, prerequisite, scenario.actors[1])
        await start(db, dependant)
        dependant = await db.get(Task, dependant.id)
        dependant.status = "resolved"
        await db.commit()
        dependant_id = dependant.id

        blocked = await TaskDomainService(db).command(dependant_id, TaskActionRequest(
            action="block", expected_version=dependant.version, reason="Supplier unavailable"))
        assert blocked.blocked_reason == "Supplier unavailable" and blocked.status == "resolved"
        unblocked = await TaskDomainService(db).command(dependant_id, TaskActionRequest(
            action="unblock", expected_version=blocked.version, reason="Supplier back"))
        assert unblocked.blocked_reason is None

        actions = await TaskDomainService(db).allowed_actions(dependant_id)
        accept = next(item for item in actions.actions if item.action == "accept_review")
        assert not accept.allowed and [blocker.code for blocker in accept.blockers] == ["prerequisites_not_closed"]


async def test_the_refusal_names_only_prerequisites_the_reviewer_can_read(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        readable = await work(db, scenario, "Shared parser")
        hidden = await work(db, scenario, "Harbor migration")
        dependant = await work(db, scenario, "Report export", depends_on=[readable.id, hidden.id])
        # The second prerequisite belongs to a project the reviewer cannot read.
        readable.status, hidden.status, hidden.project_id = "resolved", "active", scenario.projects[1]
        await db.commit()
        db.info["authority"] = Authority(None, "human", projects={scenario.projects[0]: "manager"})
        try:
            with pytest.raises(PrerequisitesNotClosed) as refused:
                await require_closed_prerequisites(db, dependant)
        finally:
            db.info.pop("authority", None)
        assert refused.value.prerequisites == [{"task_id": readable.id, "title": "Shared parser", "status": "resolved"}]
        assert refused.value.hidden == 1 and "Harbor" not in str(refused.value)
        assert "1 more you cannot read" in str(refused.value)
        assert refused.value.detail()["hidden_prerequisites"] == 1


async def test_the_project_tree_and_status_change_show_the_acceptance_state(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        prerequisite = await work(db, scenario, "Shared parser")
        dependant = await work(db, scenario, "Report export", depends_on=[prerequisite.id])
        await approve(db, prerequisite, scenario.actors[1])
        prerequisite_id, dependant_id = prerequisite.id, dependant.id
        await db.refresh(dependant)
        version = dependant.version
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        started = await client.put(f"/api/tasks/{dependant_id}/status", json={"status": "active", "expected_version": version})
        assert started.status_code == 200, started.text
        assert started.json()["task"]["prerequisite_acceptance_flags"] == []
        tree = await client.get(f"/api/projects/{scenario.projects[0]}/tasks")
        assert tree.status_code == 200, tree.text
        rows = {row["id"]: row for row in tree.json()}
        assert rows[prerequisite_id]["accepted_awaiting_merge"] is True
        assert rows[dependant_id]["accepted_awaiting_merge"] is False
    async with factory() as db:
        prerequisite = await db.get(Task, prerequisite_id)
        prerequisite.status = "active"
        await db.commit()
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        rows = {row["id"]: row for row in (await client.get(f"/api/projects/{scenario.projects[0]}/tasks")).json()}
        (flag,) = rows[dependant_id]["prerequisite_acceptance_flags"]
        assert (flag["task_id"], flag["reason"]) == (prerequisite_id, "acceptance_withdrawn")
        assert rows[prerequisite_id]["accepted_awaiting_merge"] is False


async def test_an_iteration_that_requires_merged_prerequisites_still_refuses(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        iteration = await db.get(Iteration, scenario.iterations[0])
        iteration.require_merged_prerequisites = True
        iteration.prerequisite_repository, iteration.prerequisite_branch = "example/project", "main"
        prerequisite = await work(db, scenario, "Shared parser")
        dependant = await work(db, scenario, "Report export", depends_on=[prerequisite.id])
        await approve(db, prerequisite, scenario.actors[1])
        (hold,) = await DeliveryDependencyService(db).holds(dependant.id)
        assert hold["reason"] == "prerequisite_acceptance_required" and "accepted_awaiting_merge" not in hold
        await refuse(factory, dependant.id, "Delivery prerequisites must be accepted")


async def test_a_withdrawn_or_superseded_acceptance_flags_the_dependant_without_changing_it(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        prerequisite = await work(db, scenario, "Shared parser")
        dependant = await work(db, scenario, "Report export", depends_on=[prerequisite.id])
        first = await approve(db, prerequisite, scenario.actors[1])
        await start(db, dependant)

        dependant_id, prerequisite_id, first_id = dependant.id, prerequisite.id, first.id

        async def flags():
            db.expire_all()
            return (await acceptance_flags(db, [await db.get(Task, dependant_id)])).get(dependant_id, [])

        async def board(path):
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
                response = await client.get(path)
            assert response.status_code == 200, response.text
            rows, pending = {}, list(response.json() if isinstance(response.json(), list) else response.json()["tasks"])
            while pending:
                row = pending.pop()
                rows[row["id"]] = row
                pending.extend(row.get("children") or [])
            return rows

        assert await flags() == []
        for path in (f"/api/iterations/{scenario.iterations[0]}/tasks", f"/api/iterations/{scenario.iterations[0]}/gantt"):
            rows = await board(path)
            assert rows[prerequisite_id]["accepted_awaiting_merge"] is True
            assert rows[dependant_id]["accepted_awaiting_merge"] is False
            assert rows[dependant_id]["prerequisite_acceptance_flags"] == []

        # The reviewer's pass is withdrawn: the prerequisite returns to work.
        prerequisite = await db.get(Task, prerequisite_id)
        prerequisite.status = "active"
        await db.commit()
        (flag,) = await flags()
        assert (flag["task_id"], flag["reason"], flag["approval_id"]) == (prerequisite_id, "acceptance_withdrawn", first_id)
        single = (await board(f"/api/iterations/{scenario.iterations[0]}/tasks"))[dependant_id]
        assert single["prerequisite_acceptance_flags"][0]["reason"] == "acceptance_withdrawn"
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            read = (await client.get(f"/api/tasks/{dependant_id}")).json()
        assert read["prerequisite_acceptance_flags"][0]["task_id"] == prerequisite_id
        # Nothing is reverted: the dependant stays started with its dates.
        current = await db.get(Task, dependant_id)
        assert current.status == "active" and current.actual_start_date is not None

        # A new candidate is approved: the start relied on the earlier one.
        second_id = (await approve(db, prerequisite, scenario.actors[1], sha=SHA_B, number=73)).id
        (flag,) = await flags()
        assert (flag["reason"], flag["current_approval_id"]) == ("acceptance_superseded", second_id)

        prerequisite = await db.get(Task, prerequisite_id)
        prerequisite.status, prerequisite.accepted_at, prerequisite.accepted_version = "closed", utc_now(), prerequisite.version
        await db.commit()
        assert await flags() == []


async def test_a_worker_and_a_pm_agent_start_on_an_accepted_prerequisite(delivery_store, fixed_clock):
    factory, scenario, _ = delivery_store
    ids = await _seed(factory, scenario, {
        "first": (TODAY, TODAY, (), 1, False),
        "second": (date(2026, 1, 21), date(2026, 1, 21), (), 1, True),
        "third": (date(2026, 1, 21), date(2026, 1, 21), (), 2, False),
    })
    async with factory() as db:
        for key in ("second", "third"):
            db.add(DeliveryDependency(task_id=ids[key], prerequisite_task_id=ids["first"]))
        first = await db.get(Task, ids["first"])
        first.status = "resolved"
        await db.commit()
    async with _client() as client:
        decision = (await client.get("/api/agent/me/work", headers=_headers(scenario, "poll"))).json()
        assert decision["state"] == "wait" and "delivery_prerequisite_unavailable" in decision["blocked_assigned"][0]["blocker_codes"]
        async with factory() as db:
            approval = await approve(db, await db.get(Task, ids["first"]), scenario.actors[1])
        receipt = await _begin_next(client, scenario, "begin-second")
        assert receipt["task"]["id"] == ids["second"] and receipt["task"]["status"] == "active"
    async with factory() as db:
        assert await start_records(db, ids["second"]) == [[(ids["first"], approval.id)]]
        pm = AgentActor(name="delivery-pm", display_name="PM", role="pm", api_key_hash=hash_api_key("delivery-pm-key"),
                        scopes=json.dumps(["planning:write"]))
        db.add(pm)
        await db.commit()
        third = await db.get(Task, ids["third"])
        started = await AgentService(db).patch_task(third.id, pm, AgentTaskPatch(status="active", expected_version=third.version))
        assert started.status == "active"
        assert await start_records(db, ids["third"]) == [[(ids["first"], approval.id)]]


async def _forget_commit(factory, task_id, *started):
    """Leave the approval, its submission and the start records as an earlier server kept them without a commit."""
    async with factory() as db:
        approval = await db.scalar(select(TaskMergeApproval).where(TaskMergeApproval.task_id == task_id))
        run = await db.scalar(select(AgentRun).where(AgentRun.task_id == task_id))
        approval.commit_sha = run.commit_url = None
        for event in (await db.scalars(select(TaskEvent).where(
                TaskEvent.task_id.in_(started), TaskEvent.event_type == START_EVENT))).all():
            payload = json.loads(event.payload)
            for entry in payload["prerequisites"]:
                entry["commit_sha"] = None
            event.payload = json.dumps(payload)
        await db.commit()
        return approval.id


async def test_work_started_on_an_approval_without_a_commit_is_flagged_and_goes_on(delivery_store, fixed_clock):
    factory, scenario, _ = delivery_store
    ids = await _seed(factory, scenario, {
        "first": (TODAY, TODAY, (), 1, False),
        "second": (date(2026, 1, 21), date(2026, 1, 21), (), 1, True),
    })
    first, second = ids["first"], ids["second"]
    async with factory() as db:
        db.add(DeliveryDependency(task_id=second, prerequisite_task_id=first))
        await db.commit()
        await approve(db, await db.get(Task, first), scenario.actors[1])
    async with _client() as client:
        receipt = await _begin_next(client, scenario, "begin-second")
        approval_id = await _forget_commit(factory, first, second)
        before = await _state(factory, second)

        async def flagged(stage):
            """Every read of the started task names the prerequisite whose acceptance no longer counts."""
            flag = {"task_id": first, "title": "Work first", "reason": "acceptance_withdrawn",
                    "approval_id": approval_id, "current_approval_id": None}
            one = (await client.get(f"/api/tasks/{second}")).json()
            detail = (await client.get(f"/api/tasks/{second}/detail")).json()["task"]
            rows = (await client.get(f"/api/iterations/{scenario.iterations[0]}/tasks")).json()
            board = {row["id"]: row for row in rows}
            chart = {row["id"]: row for row in (await client.get(
                f"/api/iterations/{scenario.iterations[0]}/gantt")).json()["tasks"]}
            for read in (one, detail, board[second], chart[second]):
                assert read["prerequisite_acceptance_flags"] == [flag]
            for read in (board[first], chart[first]):
                assert read["accepted_awaiting_merge"] is False
            assert (board[first]["agent_readiness"] or {}).get("stage") != "waiting_on_merge"
            assert (board[second]["agent_readiness"] or {}).get("stage") == stage

        await flagged("active")
        # The delivery prerequisite reads as not accepted again, with its reason.
        (edge,) = (await client.get(f"/api/tasks/{second}/delivery-dependencies")).json()
        assert (edge["ready"], edge["reason"], edge["accepted_awaiting_merge"]) == (
            False, "prerequisite_acceptance_required", False)
        # The reads changed nothing: the worker still holds its run and is told to go on with it.
        assert await _state(factory, second) == before
        decision = (await client.get("/api/agent/me/work", headers=_headers(scenario, "poll"))).json()
        assert decision["state"] == "resume", decision

        renewed = await client.post("/api/agent/me/work/renew", headers=_headers(scenario, "renew-second"), json={
            "assignment_id": receipt["assignment"]["id"], "run_id": receipt["run"]["id"], "claim_id": receipt["claim_id"],
            "claim_generation": receipt["claim_generation"], "expected_task_version": receipt["task"]["version"],
            "lease_seconds": 120})
        assert renewed.status_code == 200, renewed.text

        submitted = await _submit(client, scenario, renewed.json(), "submit-second")
        assert submitted["task"]["status"] == "resolved"
        await flagged("in_review")
        actions = (await client.get(f"/api/tasks/{second}/actions")).json()["actions"]
        accept = next(item for item in actions if item["action"] == "accept_review")
        # The finished work waits for its prerequisite, and the refusal says so.
        assert not accept["allowed"]
        assert [(item["code"], item["next_step"]["kind"]) for item in accept["blockers"]] == [
            ("delivery_prerequisites_not_accepted", "accept_delivery_prerequisites")]
        async with factory() as db:
            assert (await db.get(Task, first)).status == "resolved"
            # The flag names a newer approval once one exists, and ends when the prerequisite closes.
            newer = (await approve(db, await db.get(Task, first), scenario.actors[1], sha=SHA_B)).id
        (flag,) = (await client.get(f"/api/tasks/{second}")).json()["prerequisite_acceptance_flags"]
        assert (flag["reason"], flag["current_approval_id"]) == ("acceptance_superseded", newer)


async def _state(factory, task_id):
    async with factory() as db:
        task = await db.get(Task, task_id)
        return (task.status, task.version, task.start_date, task.end_date, task.blocked_reason,
                [(row.id, row.state) for row in (await db.scalars(select(AgentTaskAssignment).where(
                    AgentTaskAssignment.task_id == task_id).order_by(AgentTaskAssignment.id))).all()],
                [(row.id, row.status) for row in (await db.scalars(select(AgentRun).where(
                    AgentRun.task_id == task_id).order_by(AgentRun.id))).all()])


async def test_no_work_starts_on_an_approval_without_a_commit(delivery_store, fixed_clock):
    factory, scenario, _ = delivery_store
    ids = await _seed(factory, scenario, {
        "first": (TODAY, TODAY, (), 1, False),
        "second": (date(2026, 1, 21), date(2026, 1, 21), (), 1, True),
        "third": (date(2026, 1, 21), date(2026, 1, 21), (), 2, False),
        "linked": (date(2026, 1, 21), date(2026, 1, 21), ("first",), 3, False),
    })
    async with factory() as db:
        for key in ("second", "third"):
            db.add(DeliveryDependency(task_id=ids[key], prerequisite_task_id=ids["first"]))
        await db.commit()
        await approve(db, await db.get(Task, ids["first"]), scenario.actors[1])
    await _forget_commit(factory, ids["first"])

    async with _client() as client:
        decision = (await client.get("/api/agent/me/work", headers=_headers(scenario, "poll"))).json()
        assert decision["state"] == "wait", decision
        assert "delivery_prerequisite_unavailable" in decision["blocked_assigned"][0]["blocker_codes"]
        actions = (await client.get(f"/api/tasks/{ids['third']}/actions")).json()["actions"]
        assert not next(item for item in actions if item["action"] == "start_manual")["allowed"]
    await refuse(factory, ids["third"], "Delivery prerequisites must be accepted")

    # An ordinary link needs only implemented work, so this start relies on no approval and records none.
    async with factory() as db:
        started, _, _ = await start(db, await db.get(Task, ids["linked"]))
        assert started.status == "active"
        assert await start_records(db, ids["linked"]) == []


async def test_an_ordinary_link_counts_once_when_it_is_also_a_delivery_prerequisite(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        prerequisite = await work(db, scenario, "Shared parser")
        dependant = await work(db, scenario, "Report export", depends_on=[prerequisite.id])
        db.add(DeliveryDependency(task_id=dependant.id, prerequisite_task_id=prerequisite.id))
        await db.commit()
        approval = await approve(db, prerequisite, scenario.actors[1])
        await start(db, dependant)
        assert await start_records(db, dependant.id) == [[(prerequisite.id, approval.id)]]
        assert (await db.scalar(select(TaskDependency.id).where(TaskDependency.task_id == dependant.id))) is not None


def test_the_dispatcher_follows_the_server_start_decision_and_strict_merges_still_hold():
    from app.cli import iteration_dispatch
    from app.cli.iteration_ci import Hold

    awaiting = {"id": 5, "kind": "task", "target_id": 41, "ready": True, "reason": None, "target_branch": None,
                "merge": None, "hold": None, "accepted_awaiting_merge": True}
    task = {"id": 42, "dependencies": [41]}
    context = {"dependencies": [{"task_id": 41, "status": "resolved"}]}
    assert set(iteration_dispatch._dependencies(lambda path: [awaiting], task, context)) == {41}
    # Under the merged-prerequisite policy a ready edge still needs its verified merge into the target.
    policy = {"repository": "example/project", "branch": "main", "unavailable": None, "provider": None}
    with pytest.raises(Hold, match="prerequisite_merge_not_observed"):
        iteration_dispatch._merge_decision([awaiting], policy, {})
