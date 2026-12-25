"""An operator or the project's PM agent records an owner's approval; a brief can make it a start gate.

The record names who approved and who recorded it on the owner's instruction, with the
recorder's reason. It is advisory: it never resolves, closes or accepts work. When a task's
brief sets owner_approval_gate, work that depends on it starts only once an approval is recorded.
"""

import json
from datetime import date

import pytest
from sqlalchemy import delete, event, func, select, update

from app.database import Base
from app.models.agent import AgentActor, AgentTaskAssignment, TaskEvent
from app.models.delivery_dependency import DeliveryDependency
from app.models.identity import CommandAudit, Principal, ProjectMembership, WorkspaceMembership
from app.models.project import Project
from app.models.task import Task, TaskDependency
from app.models.task_approval import TaskApproval
from app.models.task_brief import TaskProgressRecord, TaskReviewRecord
from app.services.agent_service import hash_api_key
from app.utils.time import utc_now
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_managed_authority import client, managed_store  # noqa: F401
from tests.test_postponement_agent_tools import transport_api
from tests.test_schedule_follows_actual_dates import fixed_clock  # noqa: F401

PM_KEY = "approvals-pm-key"
WORKER_KEY = "approvals-worker-key"
PM_SCOPES = ["planning:read", "planning:write", "tasks:read"]
ADMIN_KEY = "managed-operator-fixture"
BRIEF = {"schema_version": 1, "goal": "Design the export screen", "context": "", "scope": "The export screen",
         "exclusions": "", "acceptance_criteria": [{"id": "design", "revision": 1, "text": "The design is drawn",
                                                     "verification": "Read the design"}],
         "verification": "", "artifact_expectations": ""}


async def _agent(db, key, name, role, project_id):
    actor = AgentActor(name=name, display_name=name, role=role, api_key_hash=hash_api_key(key), scopes=json.dumps(PM_SCOPES))
    db.add(actor)
    await db.flush()
    principal = Principal(kind="agent", display_name=name, agent_actor_id=actor.id)
    db.add(principal)
    await db.flush()
    db.add(ProjectMembership(principal_id=principal.id, project_id=project_id, role="manager"))
    return actor


@pytest.fixture
async def gated(managed_store):  # noqa: F811
    """A resolved design task whose brief gates its dependant, a planned task, on the owner's approval.

    The first person is the workspace owner (an operator); the second edits the project but is no operator.
    """
    factory, scenario, tokens, principal_ids = managed_store
    project_id = scenario.projects[0]
    async with factory() as db:
        await _agent(db, PM_KEY, "Planning PM", "pm", project_id)
        # Managing the project is not enough: only a PM agent records an approval.
        await _agent(db, WORKER_KEY, "Managing worker", "worker", project_id)
        db.add(WorkspaceMembership(principal_id=principal_ids[0], role="owner"))
        db.add(ProjectMembership(principal_id=principal_ids[1], project_id=project_id, role="manager"))
        design = await db.get(Task, scenario.tasks["resolved"])
        design.brief = {**BRIEF, "owner_approval_gate": True}
        design.brief_revision = 1
        db.add(TaskDependency(task_id=scenario.tasks["planned"], depends_on_id=design.id))
        await db.commit()
    return factory, scenario, tokens, principal_ids


def _owner(tokens):
    return client(tokens[0], **{"X-CSRF-Token": "csrf-0"})


def _editor(tokens):
    return client(tokens[1], **{"X-CSRF-Token": "csrf-1"})


async def _task(factory, task_id):
    async with factory() as db:
        return await db.get(Task, task_id)


def _approval(task, **extra):
    return {"approver_name": "Workspace owner", "approved_on": "2026-01-19", "brief_revision": task.brief_revision,
            "artifact_revision": task.artifact_revision, "note": "The export design is approved as drawn.", **extra}


def _start(task):
    return {"action": "start_manual", "expected_version": task.version, "reason": "Starting the export work"}


def _action(actions, name):
    return next(item for item in actions["actions"] if item["action"] == name)


@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_a_pm_agent_records_an_approval_with_a_reason_and_attribution(gated, transport, monkeypatch):
    factory, scenario, _, _ = gated
    design = await _task(factory, scenario.tasks["resolved"])
    async with transport_api(transport, factory, monkeypatch) as call:
        if transport == "rest":
            async with client(**{"X-Agent-API-Key": PM_KEY, "X-Command-Reason": "The owner approved the design in chat"}) as pm:
                response = await pm.post(f"/api/tasks/{design.id}/approvals", json=_approval(design))
            assert response.status_code == 201, response.text
            record = response.json()
        else:
            ok, record = await call(PM_KEY, "agent_record_owner_approval", "POST", "", arguments={
                "task_id": design.id, "payload": _approval(design), "reason": "The owner approved the design in chat"})
            assert ok, record
    assert (record["approver_name"], record["approved_on"], record["note"]) == (
        "Workspace owner", "2026-01-19", "The export design is approved as drawn.")
    assert (record["recorded_by_kind"], record["recorded_by_name"]) == ("pm_agent", "Planning PM")
    assert record["recorded_by_actor_id"] is not None and record["recorded_by_principal_id"] is not None
    assert record["reason"] == "The owner approved the design in chat" and record["current"]
    assert (record["brief_revision"], record["artifact_revision"], record["task_version"]) == (
        design.brief_revision, design.artifact_revision, design.version)

    # Advisory: the task keeps its status, version and acceptance, and no review is recorded.
    after = await _task(factory, design.id)
    assert (after.status, after.version, after.accepted_at, after.accepted_version) == ("resolved", design.version, None, None)
    async with factory() as db:
        assert await db.scalar(select(func.count(TaskReviewRecord.id)).where(TaskReviewRecord.task_id == design.id)) == 0
        event = await db.scalar(select(TaskEvent).where(TaskEvent.task_id == design.id,
                                                        TaskEvent.event_type == "owner_approval_recorded"))
        payload = json.loads(event.payload)
        assert (event.actor_type, payload["recorded_by_kind"], payload["approval_id"]) == ("agent", "pm_agent", record["id"])
        assert payload["gates_dependants"] is True
        audit = await db.scalar(select(CommandAudit).where(CommandAudit.action == "task_approvals:manage"))
        assert audit.reason == "The owner approved the design in chat"


async def test_an_operator_records_an_approval_with_its_reason_in_the_body_or_the_key(gated):
    factory, scenario, tokens, principal_ids = gated
    design = await _task(factory, scenario.tasks["resolved"])
    async with _owner(tokens) as owner:
        response = await owner.post(f"/api/tasks/{design.id}/approvals", json=_approval(
            design, approver_name=None, approver_principal_id=principal_ids[0], reason="Решение владельца на встрече"))
    assert response.status_code == 201, response.text
    record = response.json()
    assert (record["recorded_by_kind"], record["recorded_by_principal_id"]) == ("person", principal_ids[0])
    assert (record["approver_principal_id"], record["approver_name"]) == (principal_ids[0], "Same display name")
    assert record["reason"] == "Решение владельца на встрече"

    async with client(**{"X-Admin-API-Key": ADMIN_KEY, "X-Command-Reason": "Recorded from the owner's email"}) as key:
        response = await key.post(f"/api/tasks/{design.id}/approvals", json=_approval(design))
    assert response.status_code == 201, response.text
    assert (response.json()["recorded_by_kind"], response.json()["recorded_by_name"]) == ("operator_key", None)


async def test_only_an_operator_or_the_pm_agent_records_and_only_with_a_reason(gated):
    factory, scenario, tokens, _ = gated
    design = await _task(factory, scenario.tasks["resolved"])
    reason = {"X-Command-Reason": "The owner approved it"}
    async with client(**{"X-Agent-API-Key": WORKER_KEY, **reason}) as worker:
        refused_worker = await worker.post(f"/api/tasks/{design.id}/approvals", json=_approval(design))
    async with _editor(tokens) as editor:
        refused_editor = await editor.post(f"/api/tasks/{design.id}/approvals", json=_approval(design, reason="Approved"))
        editor_actions = (await editor.get(f"/api/tasks/{design.id}/actions")).json()
    async with client(**{"X-Agent-API-Key": PM_KEY}) as pm:
        no_reason = await pm.post(f"/api/tasks/{design.id}/approvals", json=_approval(design))
    async with client(**{"X-Agent-API-Key": PM_KEY, **reason}) as pm:
        stale = await pm.post(f"/api/tasks/{design.id}/approvals", json=_approval(design, brief_revision=design.brief_revision + 1))
        nobody = await pm.post(f"/api/tasks/{design.id}/approvals", json=_approval(design, approver_name=None))
        future = await pm.post(f"/api/tasks/{design.id}/approvals", json=_approval(design, approved_on="2099-01-01"))
    for response in (refused_worker, refused_editor):
        assert response.status_code == 403, response.text
        detail = response.json()["detail"]
        assert detail["code"] == "approval_recorder_required" and detail["next_step"]["kind"] == "ask_approval_recorder"
    assert no_reason.status_code == 422 and no_reason.json()["detail"]["code"] == "approval_reason_required", no_reason.text
    assert stale.status_code == 409 and stale.json()["detail"]["code"] == "approval_revision_stale", stale.text
    assert nobody.status_code == 422 and future.status_code == 422
    record = _action(editor_actions, "record_approval")
    assert not record["allowed"] and record["blockers"][0]["code"] == "approval_recorder_required"
    async with factory() as db:
        assert await db.scalar(select(func.count(TaskApproval.id))) == 0


@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_task_detail_rest_and_mcp_reads_show_the_approval(gated, transport, monkeypatch):
    factory, scenario, _, _ = gated
    design = await _task(factory, scenario.tasks["resolved"])
    async with client(**{"X-Agent-API-Key": PM_KEY, "X-Command-Reason": "The owner approved the design"}) as pm:
        recorded = (await pm.post(f"/api/tasks/{design.id}/approvals", json=_approval(design))).json()
    async with transport_api(transport, factory, monkeypatch) as call:
        ok, approvals = await call(PM_KEY, "agent_get_task_approvals", "GET", f"/api/tasks/{design.id}/approvals",
                                   arguments={"task_id": design.id})
        assert ok, approvals
        ok, detail = await call(PM_KEY, "agent_get_task_detail", "GET", f"/api/tasks/{design.id}/detail",
                                arguments={"task_id": design.id})
        assert ok, detail
        ok, actions = await call(PM_KEY, "agent_get_task_actions", "GET", f"/api/tasks/{design.id}/actions",
                                 arguments={"task_id": design.id})
        assert ok, actions
    assert approvals["approval_gate"] and approvals["advisory"] and approvals["waiting_on"] == []
    assert [item["id"] for item in approvals["approvals"]] == [recorded["id"]]
    assert approvals["approvals"][0]["recorded_by_kind"] == "pm_agent"
    assert detail["approvals"] == approvals
    assert detail["task"]["brief"]["owner_approval_gate"] is True
    assert _action(actions, "record_approval")["allowed"]


async def test_a_dependant_gated_on_the_approval_starts_only_after_it_is_recorded(gated):
    factory, scenario, tokens, _ = gated
    design = await _task(factory, scenario.tasks["resolved"])
    planned_id = scenario.tasks["planned"]
    async with _owner(tokens) as owner:
        waiting = (await owner.get(f"/api/tasks/{planned_id}/approvals")).json()
        assert waiting["waiting_on"] == [{"task_id": design.id, "title": design.title}]
        start = _action((await owner.get(f"/api/tasks/{planned_id}/actions")).json(), "start_manual")
        assert not start["allowed"]
        blocker = next(item for item in start["blockers"] if item["code"] == "owner_approval_required")
        assert f"(ID {design.id})" in blocker["message"]
        assert blocker["next_step"]["kind"] == "record_owner_approval"
        assert blocker["next_step"]["commands"]["rest"] == f"GET /api/tasks/{planned_id}/approvals"

        planned = await _task(factory, planned_id)
        refused = await owner.post(f"/api/tasks/{planned_id}/commands", json=_start(planned))
        assert refused.status_code == 409, refused.text
        assert refused.json()["detail"]["code"] == "owner_approval_required"
        assert (await _task(factory, planned_id)).status == "planned"

        recorded = await owner.post(f"/api/tasks/{design.id}/approvals", json=_approval(design, reason="The owner approved the design"))
        assert recorded.status_code == 201, recorded.text
        assert (await owner.get(f"/api/tasks/{planned_id}/approvals")).json()["waiting_on"] == []
        assert _action((await owner.get(f"/api/tasks/{planned_id}/actions")).json(), "start_manual")["allowed"]
        started = await owner.post(f"/api/tasks/{planned_id}/commands", json=_start(planned))
        assert started.status_code == 200, started.text
    assert (await _task(factory, planned_id)).status == "active"
    # The approval accepted nothing: the design task is still Implemented and unaccepted.
    after = await _task(factory, design.id)
    assert (after.status, after.accepted_at) == ("resolved", None)


async def test_without_the_gate_an_approval_is_advisory_and_holds_no_dependant(gated):
    factory, scenario, tokens, _ = gated
    async with factory() as db:
        design = await db.get(Task, scenario.tasks["resolved"])
        design.brief = dict(BRIEF)
        await db.commit()
    async with _owner(tokens) as owner:
        planned_id = scenario.tasks["planned"]
        start = _action((await owner.get(f"/api/tasks/{planned_id}/actions")).json(), "start_manual")
        assert "owner_approval_required" not in {item["code"] for item in start["blockers"]}
        read = (await owner.get(f"/api/tasks/{scenario.tasks['resolved']}/approvals")).json()
    assert (read["approval_gate"], read["approvals"], read["waiting_on"]) == (False, [], [])


async def test_the_gate_is_kept_when_a_brief_write_leaves_it_out_and_changes_no_brief_revision(gated):
    factory, scenario, tokens, _ = gated
    async with factory() as db:
        planned = await db.get(Task, scenario.tasks["planned"])
        planned.brief = dict(BRIEF)
        planned.brief_revision = 1
        await db.commit()
    planned = await _task(factory, scenario.tasks["planned"])
    async with _owner(tokens) as owner:
        gated_write = await owner.put(f"/api/tasks/{planned.id}/brief", json={
            "expected_version": planned.version, "brief": {**BRIEF, "owner_approval_gate": True}})
        assert gated_write.status_code == 200, gated_write.text
        body = gated_write.json()
        # Like routing, the gate does not change what is accepted: no new brief revision.
        assert body["brief"]["owner_approval_gate"] is True and body["brief_revision"] == 1
        assert "## Start gate" in body["description"]
        kept = await owner.put(f"/api/tasks/{planned.id}/brief", json={
            "expected_version": body["version"], "brief": {**BRIEF, "goal": "Design the export and import screens"}})
        assert kept.status_code == 200, kept.text
        assert kept.json()["brief"]["owner_approval_gate"] is True and kept.json()["brief_revision"] == 2
        cleared = await owner.put(f"/api/tasks/{planned.id}/brief", json={
            "expected_version": kept.json()["version"],
            "brief": {**BRIEF, "goal": "Design the export and import screens", "owner_approval_gate": False}})
        assert cleared.status_code == 200, cleared.text
        assert cleared.json()["brief"]["owner_approval_gate"] is False and cleared.json()["brief_revision"] == 2
    async with factory() as db:
        # A brief without the gate keeps the stored shape it had before the gate existed.
        assert "owner_approval_gate" not in (await db.get(Task, planned.id)).brief
        events = (await db.scalars(select(TaskEvent.payload).where(
            TaskEvent.task_id == planned.id, TaskEvent.event_type == "brief_approval_gate_changed").order_by(TaskEvent.id))).all()
    assert [json.loads(item)["owner_approval_gate"] for item in events] == [True, False]


async def test_an_agent_dependant_waits_for_the_approval_then_begins(delivery_store, fixed_clock):  # noqa: F811
    from app.authority import Authority
    from app.schemas.task_approval import TaskApprovalWrite
    from app.services.task_approval_service import TaskApprovalService
    from tests.test_schedule_follows_actual_dates import TODAY, _begin_next, _client, _headers, _seed

    factory, scenario, _ = delivery_store
    ids = await _seed(factory, scenario, {
        "design": (TODAY, TODAY, (), 1, False),
        "build": (TODAY, TODAY, ("design",), 1, True),
    })
    async with factory() as db:
        design = await db.get(Task, ids["design"])
        design.status = "resolved"
        design.brief = {**design.brief, "owner_approval_gate": True}
        await db.commit()
    async with _client() as client:
        decision = (await client.get("/api/agent/me/work", headers=_headers(scenario, "poll"))).json()
        assert decision["state"] == "wait", decision
        assert "owner_approval_required" in decision["blocked_assigned"][0]["blocker_codes"]
        async with factory() as db:
            db.info["authority"] = Authority(None, "system", workspace_role="operator", reason="The owner approved the design")
            design = await db.get(Task, ids["design"])
            await TaskApprovalService(db).record(design.id, TaskApprovalWrite(
                approver_name="Workspace owner", brief_revision=design.brief_revision, artifact_revision=design.artifact_revision))
        receipt = await _begin_next(client, scenario, "begin-build")
    assert receipt["task"]["id"] == ids["build"] and receipt["task"]["status"] == "active"


# The missing-approval signal on task and plan reads, compared with the start commands themselves.

CLOSED = {"status": "closed", "accepted": True}


async def _rebuild(factory, scenario, principal_ids, prerequisites, *, dependant=None):
    """Replace the fixture's gate with the given prerequisites of the planned task; return their IDs by name."""
    ids = {}
    async with factory() as db:
        planned = await db.get(Task, scenario.tasks["planned"])
        await db.execute(delete(TaskDependency))
        (await db.get(Task, scenario.tasks["resolved"])).brief = dict(BRIEF)
        hidden = Project(name="Private")
        db.add(hidden)
        await db.flush()
        for name, spec in prerequisites.items():
            project_id = {"own": scenario.projects[0], "other": scenario.projects[1], "hidden": hidden.id}[
                spec.get("project", "own")]
            task = Task(title=f"Prerequisite {name}", status=spec["status"], project_id=project_id,
                        iteration_id=scenario.iterations[0] if project_id == scenario.projects[0] else None,
                        brief={**BRIEF, **({"owner_approval_gate": spec.get("gate", True)}
                                           if spec.get("gate", True) is not None else {})},
                        brief_revision=2, is_summary=spec.get("summary", False),
                        canceled_at=utc_now() if spec.get("canceled") else None)
            db.add(task)
            await db.flush()
            if spec.get("accepted"):
                task.accepted_at, task.accepted_version = utc_now(), task.version
                task.accepted_by_principal_id = principal_ids[0]
            if "approved_revision" in spec:
                db.add(TaskApproval(task_id=task.id, approver_name="Workspace owner", approved_on=date(2026, 1, 19),
                                    task_version=1, brief_revision=spec["approved_revision"], artifact_revision=0,
                                    reason="The owner approved it", recorded_by_kind="operator_key"))
            for link in spec.get("links", ("ordinary",)):
                target = ids[spec["behind"]] if "behind" in spec else planned.id
                db.add(TaskDependency(task_id=target, depends_on_id=task.id) if link == "ordinary"
                       else DeliveryDependency(task_id=target, prerequisite_task_id=task.id))
            ids[name] = task.id
        for field, value in (dependant or {}).items():
            setattr(planned, field, value)
        await db.commit()
    return ids


def _rows(tasks):
    return [row for task in tasks for row in (task, *_rows(task["children"]))]


async def _signal(http, scenario, task_id):
    """The signal of one task from every person read that carries it; the reads must agree."""
    iteration, project = scenario.iterations[0], scenario.projects[0]
    seen = {}
    for name, path in (("task", f"/api/tasks/{task_id}"), ("detail", f"/api/tasks/{task_id}/detail"),
                       ("iteration list", f"/api/iterations/{iteration}/tasks"),
                       ("project list", f"/api/projects/{project}/tasks"),
                       ("plan", f"/api/iterations/{iteration}/planning-readiness")):
        response = await http.get(path)
        assert response.status_code == 200, (name, response.text)
        body = response.json()
        if name == "plan":
            listed = {item["task_id"]: item["wait"] for item in body["owner_approval_waits"]}
            assert body["tasks_waiting_on_owner_approval"] == len(listed)
            blockers = next(item for item in body["checkpoints"] if item["id"] == "blockers")
            assert blockers["counts"].get("owner_approval_required", 0) == len(listed)
            assert ("owner_approval_required" in blockers["reason_codes"]) == bool(listed)
            seen[name] = listed.get(task_id)
        else:
            row = (body["task"] if name == "detail" else body if name == "task"
                   else next(row for row in _rows(body) if row["id"] == task_id))
            seen[name] = row.get("owner_approval_wait")
    assert all(value == seen["task"] for value in seen.values()), seen
    return seen["task"]


GATE_STATES = {
    # name: (prerequisites, the names that wait, whether the start is valid once those are approved)
    "gate still being worked on": ({"gate": {"status": "active"}}, ["gate"], False),
    "gate implemented": ({"gate": {"status": "resolved"}}, ["gate"], True),
    "gate closed and accepted without approval": ({"gate": CLOSED}, ["gate"], True),
    "gate approved": ({"gate": {**CLOSED, "approved_revision": 2}}, [], True),
    "gate approved at an earlier brief revision": ({"gate": {**CLOSED, "approved_revision": 1}}, [], True),
    "gate approved but not finished": ({"gate": {"status": "active", "approved_revision": 2}}, [], False),
    "gate canceled": ({"gate": {"status": "resolved", "canceled": True}}, [], False),
    "not a gate": ({"plain": {**CLOSED, "gate": None}}, [], True),
    "gate switched off": ({"plain": {**CLOSED, "gate": False}}, [], True),
    "gate field that is not true": ({"plain": {**CLOSED, "gate": "true"}}, [], True),
    "several gates, one approved": ({"first": CLOSED, "approved": {**CLOSED, "approved_revision": 2},
                                     "second": {"status": "resolved"}}, ["first", "second"], True),
    "gate as a delivery prerequisite": ({"gate": {**CLOSED, "links": ("delivery",)}}, ["gate"], True),
    "gate linked both ways counts once": ({"gate": {**CLOSED, "links": ("ordinary", "delivery")}}, ["gate"], True),
    "gate in another project": ({"gate": {**CLOSED, "project": "other"}}, ["gate"], True),
    "gate behind an ungated prerequisite": (
        {"plain": {**CLOSED, "gate": None}, "gate": {**CLOSED, "behind": "plain"}}, [], True),
    "gate behind an approved gate": (
        {"near": {**CLOSED, "approved_revision": 2}, "far": {**CLOSED, "behind": "near"}}, [], True),
    "no prerequisites": ({}, [], True),
}


@pytest.mark.parametrize("command", ["status", "start_manual"])
@pytest.mark.parametrize("state", GATE_STATES)
async def test_reads_name_a_missing_approval_exactly_when_the_start_is_refused_for_it(gated, state, command):
    factory, scenario, tokens, principal_ids = gated
    prerequisites, waiting, valid = GATE_STATES[state]
    ids = await _rebuild(factory, scenario, principal_ids, prerequisites)
    planned_id = scenario.tasks["planned"]

    async def start(owner):
        planned = await _task(factory, planned_id)
        if command == "status":
            return await owner.put(f"/api/tasks/{planned_id}/status", json={
                "status": "active", "expected_version": planned.version, "reason": "Starting the export work"})
        return await owner.post(f"/api/tasks/{planned_id}/commands", json=_start(planned))

    async with _owner(tokens) as owner:
        wait = await _signal(owner, scenario, planned_id)
        blockers = _action((await owner.get(f"/api/tasks/{planned_id}/actions")).json(), "start_manual")["blockers"]
        assert ("owner_approval_required" in {item["code"] for item in blockers}) == bool(waiting)
        if waiting:
            assert (wait["code"], wait["total"]) == ("owner_approval_required", len(waiting))
            assert [gate["task_id"] for gate in wait["gates"]] == [ids[name] for name in waiting]
            for name, gate in zip(waiting, wait["gates"], strict=True):
                assert (gate["title"], gate["status"], gate["accepted"]) == (
                    f"Prerequisite {name}", prerequisites[name]["status"], prerequisites[name].get("accepted", False))
                assert gate["can_record"] and gate["record_commands"] == {
                    "rest": f"POST /api/tasks/{gate['task_id']}/approvals", "mcp": "agent_record_owner_approval"}
            assert wait["next_step"]["kind"] == "record_owner_approval"
            refused = await start(owner)
            assert refused.status_code == 409, refused.text
            # The command names its first blocker; an unfinished prerequisite comes before the approval.
            if command == "status" or valid:
                assert refused.json()["detail"]["code"] == "owner_approval_required"
            for name in waiting:
                gate = await _task(factory, ids[name])
                # The gate's own recording action, exactly as the read gives it.
                route = next(item for item in wait["gates"] if item["task_id"] == gate.id)["record_commands"]["rest"]
                recorded = await owner.post(route.removeprefix("POST "), json=_approval(gate, reason="The owner approved it"))
                assert recorded.status_code == 201, recorded.text
            assert await _signal(owner, scenario, planned_id) is None
        else:
            assert wait is None
        started = await start(owner)
    assert (started.status_code == 200) == valid, started.text
    if not valid:
        detail = started.json()["detail"]
        assert "owner_approval_required" != (detail["code"] if isinstance(detail, dict) else detail)


@pytest.mark.parametrize("dependant", [{"status": "active"}, {"status": "resolved"}, {"canceled_at": utc_now()}],
                         ids=["active", "implemented", "canceled"])
async def test_work_whose_start_is_no_longer_ahead_carries_no_signal(gated, dependant):
    factory, scenario, tokens, principal_ids = gated
    await _rebuild(factory, scenario, principal_ids, {"gate": CLOSED}, dependant=dependant)
    async with _owner(tokens) as owner:
        assert await _signal(owner, scenario, scenario.tasks["planned"]) is None


async def test_a_real_acceptance_closes_the_gate_and_leaves_the_approval_missing(gated):
    factory, scenario, tokens, principal_ids = gated
    planned_id, design_id = scenario.tasks["planned"], scenario.tasks["resolved"]
    async with factory() as db:
        design = await db.get(Task, design_id)
        db.add(TaskProgressRecord(task_id=design_id, original_task_id=design_id, task_version=design.version, brief_revision=1,
                                  artifact_revision=design.artifact_revision, principal_id=principal_ids[1], payload={}))
        design.progress = {"criteria": [{"criterion_id": "design", "criterion_revision": 1, "state": "completed",
                                         "evidence": "Drawn"}], "artifacts": [], "brief_revision": 1,
                           "artifact_revision": design.artifact_revision}
        await db.commit()
    design = await _task(factory, design_id)
    async with _owner(tokens) as owner:
        accepted = await owner.post(f"/api/tasks/{design_id}/review", json={
            "expected_version": design.version, "verdict": "accept", "brief_revision": 1,
            "artifact_revision": design.artifact_revision, "reason": "Accepted the design", "evidence": "Read it"})
        assert accepted.status_code == 200, accepted.text
        wait = await _signal(owner, scenario, planned_id)
        [gate] = wait["gates"]
        assert (gate["task_id"], gate["status"], gate["accepted"]) == (design_id, "closed", True)
        refused = await owner.post(f"/api/tasks/{planned_id}/commands", json=_start(await _task(factory, planned_id)))
        assert refused.status_code == 409 and refused.json()["detail"]["code"] == "owner_approval_required", refused.text
    async with factory() as db:
        assert await db.scalar(select(func.count(TaskApproval.id))) == 0


async def test_a_caller_who_may_not_record_is_told_whom_to_ask_and_sees_nothing_of_a_hidden_gate(gated):
    factory, scenario, tokens, principal_ids = gated
    ids = await _rebuild(factory, scenario, principal_ids, {
        "seen": CLOSED, "secret": {**CLOSED, "project": "hidden"}})
    planned_id = scenario.tasks["planned"]
    async with _editor(tokens) as editor:
        wait = await _signal(editor, scenario, planned_id)
        assert (await editor.get(f"/api/tasks/{ids['secret']}")).status_code == 404
        plan = (await editor.get(f"/api/iterations/{scenario.iterations[0]}/planning-readiness")).text
        # The caller who may not record is refused with the step the read already gave.
        refused = await editor.post(f"/api/tasks/{ids['seen']}/approvals",
                                    json=_approval(await _task(factory, ids["seen"]), reason="Approved"))
        start = await editor.put(f"/api/tasks/{planned_id}/status", json={"status": "active"})
    assert wait["total"] == 2
    seen, secret = wait["gates"]
    assert (seen["title"], seen["can_record"], seen["record_blocker"], seen["record_commands"]) == (
        "Prerequisite seen", False, "approval_recorder_required", {})
    assert secret == {"task_id": ids["secret"], "title": None, "status": None, "accepted": None, "can_record": False,
                      "record_blocker": "approval_recorder_required", "record_commands": {}}
    assert "Prerequisite secret" not in json.dumps(wait) + plan and "Private" not in json.dumps(wait) + plan
    assert (wait["next_step"]["kind"], wait["next_step"]["authority"]) == ("ask_approval_recorder", "any_signed_in_member")
    assert refused.status_code == 403 and refused.json()["detail"]["next_step"] == wait["next_step"]
    # The start refusal says as much and no more: the task's ID, never its title.
    detail = start.json()["detail"]
    assert detail["code"] == "owner_approval_required" and f"task {ids['secret']}" in detail["message"]
    assert "Prerequisite secret" not in start.text


async def test_a_gate_that_became_a_summary_names_the_repair_that_clears_it(gated):
    factory, scenario, tokens, principal_ids = gated
    ids = await _rebuild(factory, scenario, principal_ids, {"gate": {"status": "closed", "summary": True}})
    planned_id = scenario.tasks["planned"]
    async with _owner(tokens) as owner:
        wait = await _signal(owner, scenario, planned_id)
        [gate] = wait["gates"]
        assert (gate["can_record"], gate["record_blocker"]) == (False, "approval_requires_leaf_work")
        assert wait["next_step"]["kind"] == "move_approval_gate"
        method, path = wait["next_step"]["commands"]["rest"].split(" ")
        assert (method, path) == ("PUT", f"/api/tasks/{ids['gate']}/brief")
        summary = await _task(factory, ids["gate"])
        repaired = await owner.put(path, json={"expected_version": summary.version,
                                               "brief": {**BRIEF, "owner_approval_gate": False}})
        assert repaired.status_code == 200, repaired.text
        assert await _signal(owner, scenario, planned_id) is None


async def _copy(factory):
    """Every row of every table."""
    async with factory() as db:
        return {table.name: sorted(map(repr, (await db.execute(select(table))).all())) for table in Base.metadata.sorted_tables}


async def test_no_read_of_the_signal_writes_anything(gated, monkeypatch):
    factory, scenario, tokens, principal_ids = gated
    await _rebuild(factory, scenario, principal_ids, {"gate": CLOSED})
    planned_id, iteration = scenario.tasks["planned"], scenario.iterations[0]

    async def read_all():
        async with _owner(tokens) as owner, _editor(tokens) as editor:
            for person in (owner, editor):
                assert await _signal(person, scenario, planned_id)
                for path in (f"/api/tasks/{planned_id}/approvals", f"/api/tasks/{planned_id}/actions"):
                    assert (await person.get(path)).status_code == 200
        async with transport_api("mcp", factory, monkeypatch) as call:
            for key in (PM_KEY, WORKER_KEY):
                for tool, arguments in (("agent_get_task_detail", {"task_id": planned_id}),
                                        ("workspace_list_project_tasks", {"project_id": scenario.projects[0]}),
                                        ("agent_get_iteration_plan_readiness", {"iteration_id": iteration})):
                    ok, body = await call(key, tool, "", "", arguments=arguments)
                    assert ok and "owner_approval_required" in json.dumps(body), (tool, body)

    await read_all()
    before = await _copy(factory)
    assert sum(map(len, before.values())) > 20
    await read_all()
    after = await _copy(factory)
    assert {name for name in before if before[name] != after[name]} == set()


@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_a_pm_agent_reads_the_step_it_may_take_and_a_worker_agent_whom_to_ask(gated, transport, monkeypatch):
    factory, scenario, _, _ = gated
    planned_id, iteration = scenario.tasks["planned"], scenario.iterations[0]
    async with transport_api(transport, factory, monkeypatch) as call:
        for key, kind in ((PM_KEY, "record_owner_approval"), (WORKER_KEY, "ask_approval_recorder")):
            waits = []
            for tool, path, arguments, pick in (
                ("agent_get_task_detail", f"/api/tasks/{planned_id}/detail", {"task_id": planned_id}, lambda body: body["task"]),
                ("workspace_list_project_tasks", f"/api/projects/{scenario.projects[0]}/tasks",
                 {"project_id": scenario.projects[0]}, lambda body: next(r for r in _rows(body) if r["id"] == planned_id)),
                ("agent_get_iteration_plan_readiness", f"/api/agent/planning/iterations/{iteration}/readiness",
                 {"iteration_id": iteration}, lambda body: {"owner_approval_wait": body["owner_approval_waits"][0]["wait"]}),
            ):
                ok, body = await call(key, tool, "GET", path, arguments=arguments)
                assert ok, body
                waits.append(pick(body)["owner_approval_wait"])
            if transport == "mcp":
                ok, body = await call(key, "agent_get_task_context", "", "", arguments={"task_id": planned_id})
                assert ok, body
                waits.append(body["task"]["owner_approval_wait"])
            assert all(wait == waits[0] for wait in waits)
            assert waits[0]["next_step"]["kind"] == kind and waits[0]["gates"][0]["can_record"] == (key == PM_KEY)


async def test_the_listed_gates_and_tasks_are_bounded_with_complete_totals_and_a_fixed_number_of_queries(gated):
    from app.services import task_approval_service as approvals
    from app.services.iteration_service import MAX_OWNER_APPROVAL_WAITS

    factory, scenario, tokens, principal_ids = gated
    planned_id, iteration = scenario.tasks["planned"], scenario.iterations[0]
    many = approvals.MAX_LISTED_GATES + 2
    ids = await _rebuild(factory, scenario, principal_ids, {f"gate {n:02}": {"status": "active"} for n in range(many)})
    statements = []

    def record(connection, cursor, statement, *args):
        statements.append(statement)

    async def measure(task_ids):
        statements.clear()
        async with factory() as db:
            engine = db.get_bind()
            event.listen(engine, "before_cursor_execute", record)
            try:
                waits = await approvals.waits_for(db, task_ids)
            finally:
                event.remove(engine, "before_cursor_execute", record)
        return waits, len(statements)

    waits, queries = await measure([planned_id])
    assert queries == 1 and (waits[planned_id].total, len(waits[planned_id].gates)) == (many, approvals.MAX_LISTED_GATES)
    assert [gate.task_id for gate in waits[planned_id].gates] == sorted(ids.values())[:approvals.MAX_LISTED_GATES]

    async with factory() as db:
        gate = Task(title="Accepted gate", status="closed", project_id=scenario.projects[0], iteration_id=iteration,
                    brief={**BRIEF, "owner_approval_gate": True})
        added = [Task(title=f"Dependant {n}", status="planned", project_id=scenario.projects[0], iteration_id=iteration,
                      effort_hours=8, brief=dict(BRIEF)) for n in range(MAX_OWNER_APPROVAL_WAITS + 5)]
        db.add_all([gate, *added])
        await db.flush()
        db.add_all([TaskDependency(task_id=task.id, depends_on_id=gate.id) for task in added])
        await db.commit()
        more = [task.id for task in added]
    waits, queries = await measure([planned_id, *more])
    assert queries == 1 and len(waits) == 1 + len(more)
    async with factory() as db, _owner(tokens) as owner:
        engine = db.get_bind()
        event.listen(engine, "before_cursor_execute", record)
        try:
            for path in (f"/api/iterations/{iteration}/tasks", f"/api/projects/{scenario.projects[0]}/tasks",
                         f"/api/iterations/{iteration}/planning-readiness"):
                statements.clear()
                response = await owner.get(path)
                assert response.status_code == 200, response.text
                # One query for every task the request returns, not one for each.
                assert sum("approval_gate_links" in statement for statement in statements) == 1, path
        finally:
            event.remove(engine, "before_cursor_execute", record)
        plan = response.json()
    assert plan["tasks_waiting_on_owner_approval"] == 1 + len(more)
    # Work whose gate is finished comes first, so the bound never hides what only an approval holds.
    assert [item["task_id"] for item in plan["owner_approval_waits"]] == more[:MAX_OWNER_APPROVAL_WAITS]


async def test_the_missing_approval_changes_no_checkpoint_state(gated):
    factory, scenario, tokens, principal_ids = gated
    path = f"/api/iterations/{scenario.iterations[0]}/planning-readiness"
    await _rebuild(factory, scenario, principal_ids, {"gate": CLOSED})
    async with _owner(tokens) as owner:
        waiting = (await owner.get(path)).json()
        async with factory() as db:
            await db.execute(update(Task).values(brief=dict(BRIEF)))
            await db.commit()
        clear = (await owner.get(path)).json()
    assert waiting["tasks_waiting_on_owner_approval"] == 1 and clear["tasks_waiting_on_owner_approval"] == 0
    assert [(item["id"], item["state"]) for item in waiting["checkpoints"]] == [
        (item["id"], item["state"]) for item in clear["checkpoints"]]
    assert waiting["checkpoints_done"] == clear["checkpoints_done"]


async def test_two_agents_on_different_clients_meet_the_same_gate_and_neither_can_supply_the_approval(
        delivery_store, fixed_clock, monkeypatch):  # noqa: F811
    from tests.test_schedule_follows_actual_dates import TODAY, _seed

    factory, scenario, _ = delivery_store
    ids = await _seed(factory, scenario, {
        "design": (TODAY, TODAY, (), 1, False),
        "build": (TODAY, TODAY, ("design",), 1, True),
        "docs": (TODAY, TODAY, ("design",), 1, False),
    })
    second_key = "second-worker-key"
    async with factory() as db:
        first = await db.get(AgentActor, scenario.actors[0])
        first.scopes = json.dumps([*json.loads(first.scopes), "tasks:read", "tasks:write", "planning:read"])
        second = AgentActor(name="second", display_name="Second", role="worker", api_key_hash=hash_api_key(second_key),
                            scopes=first.scopes)
        design = await db.get(Task, ids["design"])
        design.status = "closed"
        design.brief = {**design.brief, "owner_approval_gate": True}
        db.add(second)
        await db.flush()
        docs = await db.get(Task, ids["docs"])
        # A capability of the built-in list, so the ready-task list offers both tasks.
        docs.tags = (await db.get(Task, ids["build"])).tags = json.dumps(["agent", "cap:code"])
        db.add(AgentTaskAssignment(task_id=docs.id, actor_id=second.id, purpose="execution", state="queued",
                                   task_version=docs.version))
        await db.commit()

    seen = {}
    for transport, key, task_id in (("rest", scenario.actor_keys[0], ids["build"]), ("mcp", second_key, ids["docs"])):
        async with transport_api(transport, factory, monkeypatch) as call:
            ok, decision = await call(key, "agent_get_my_work", "GET", "/api/agent/me/work", arguments={})
            assert ok and decision["state"] == "wait", decision
            [item] = decision["blocked_assigned"]
            assert item["task"]["id"] == task_id and "owner_approval_required" in item["blocker_codes"]
            ok, context = await call(key, "agent_get_complete_task_context", "GET", f"/api/agent/tasks/{task_id}/context",
                                     arguments={"task_id": task_id})
            assert ok and not context["start_ready"], context
            assert context["task"]["owner_approval_wait"] == item["task"]["owner_approval_wait"]
            seen[transport] = item["task"]["owner_approval_wait"]
            for tool, path in (("agent_list_ready_tasks", "/api/agent/tasks/ready"), ("agent_get_pipeline", "/api/agent/pipeline"),
                               ("agent_get_pipeline_page", "/api/agent/pipeline/page?stage=assigned_waiting")):
                ok, body = await call(key, tool, "GET", path, arguments=(
                    {"query": {"stage": "assigned_waiting"}} if tool.endswith("page") else {}))
                assert ok, (tool, body)
                rows = (body if tool == "agent_list_ready_tasks" else body["items"] if tool.endswith("page")
                        else body["assigned_waiting"])
                assert {row["id"]: row["owner_approval_wait"] for row in rows}[task_id] == seen[transport], tool
            # The approval itself, and a begin that claims the owner agreed.
            design = await _task(factory, ids["design"])
            async with client(**{"X-Agent-API-Key": key, "X-Command-Reason": "The owner approved it in my chat"}) as http:
                recorded = await http.post(f"/api/tasks/{design.id}/approvals", json=_approval(design))
                begun = await http.post("/api/agent/me/work/begin", headers={"Idempotency-Key": f"begin-{transport}"}, json={
                    "assignment_id": item["assignment"]["id"], "queue_revision": decision["queue_revision"],
                    "lease_seconds": 60, "metadata": {"owner_approval": "approved in my chat"}})
            assert recorded.status_code == 403, recorded.text
            assert begun.status_code == 409, begun.text
            refused, text = await call(key, "agent_record_owner_approval", "POST", f"/api/tasks/{design.id}/approvals",
                                       arguments={"task_id": design.id, "payload": _approval(design), "reason": "Approved"})
            assert not refused, text
    assert seen["rest"] == seen["mcp"]
    [gate] = seen["rest"]["gates"]
    assert gate["task_id"] == ids["design"] and not gate["can_record"]
    assert seen["rest"]["next_step"]["kind"] == "ask_approval_recorder"
    async with factory() as db:
        assert await db.scalar(select(func.count(TaskApproval.id))) == 0
        assert {(await db.get(Task, ids[name])).status for name in ("build", "docs")} == {"planned"}


async def test_a_runtime_acknowledgement_never_counts_as_the_owners_approval(delivery_store, deployed_agent_skill_release):  # noqa: F811
    from app.services.task_approval_service import waits_for
    from tests.test_agent_team_runtime_identity import WORKER, acknowledge_over_http, acknowledgement_for, team

    factory, scenario, _ = delivery_store
    planned_id, design_id = scenario.tasks["planned"], scenario.tasks["closed_urgent"]
    async with factory() as db:
        (await db.get(Task, design_id)).brief = {**BRIEF, "owner_approval_gate": True}
        db.add(TaskDependency(task_id=planned_id, depends_on_id=design_id))
        await db.commit()
    async with factory() as db:
        _, sink, handoff = await team(db)
        db.info.pop("authority", None)
        genuine = acknowledgement_for(handoff, identity=handoff.runtime_instance_id)
        accepted = await acknowledge_over_http(db, sink.keys[WORKER], genuine)
        assert accepted.status_code == 200, accepted.text
        # There is no field in which a runtime could bring the owner's decision.
        with pytest.raises(ValueError, match="owner_approval"):
            acknowledgement_for(handoff, identity=handoff.runtime_instance_id, owner_approval=True)
    async with factory() as db:
        assert await db.scalar(select(func.count(TaskApproval.id))) == 0
        assert [gate.task_id for gate in (await waits_for(db, [planned_id]))[planned_id].gates] == [design_id]
