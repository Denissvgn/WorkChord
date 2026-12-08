"""An operator or the project's PM agent records an owner's approval; a brief can make it a start gate.

The record names who approved and who recorded it on the owner's instruction, with the
recorder's reason. It is advisory: it never resolves, closes or accepts work. When a task's
brief sets owner_approval_gate, work that depends on it starts only once an approval is recorded.
"""

import json

import pytest
from sqlalchemy import func, select

from app.models.agent import AgentActor, TaskEvent
from app.models.identity import CommandAudit, Principal, ProjectMembership, WorkspaceMembership
from app.models.task import Task, TaskDependency
from app.models.task_approval import TaskApproval
from app.models.task_brief import TaskReviewRecord
from app.services.agent_service import hash_api_key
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
