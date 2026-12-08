"""A refused review accept keeps the specific cause and the next step that fits it."""

import json

import httpx
import pytest

from app.main import app
from app.mcp_server import _structured_tool_error
from app.models.delivery_dependency import DeliveryDependency
from app.models.task import Task
from app.refusal_next_steps import NEXT_STEPS, ReviewRefused, next_step_for
from app.services.accepted_prerequisites import PrerequisitesNotClosed
from app.services.task_brief_service import TaskBriefService
from app.services.task_domain_service import TaskDomainService
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_schedule_follows_actual_dates import fixed_clock  # noqa: F401
from tests.test_start_on_accepted_prerequisite import work

BRIEF = {"goal": "Deliver export", "acceptance_criteria": [{"id": "export", "revision": 1}]}
CODES = ("review_requires_resolved_leaf", "delivery_prerequisites_not_accepted", "brief_evidence_stale",
         "criterion_evidence_missing", "prerequisites_not_closed")


async def resolved_with_brief(db, scenario, title, *, progress=None, depends_on=()):
    task = await work(db, scenario, title, depends_on=depends_on)
    task.status, task.brief, task.brief_revision, task.progress = "resolved", BRIEF, 1, progress
    await db.commit()
    return task


async def accept_refusal(db, task, **options):
    with pytest.raises(ReviewRefused) as refused:
        await TaskBriefService(db).require_review(task, accepting=True, **options)
    return refused.value


async def test_work_that_is_not_resolved_leaf_work_is_refused_with_its_own_code(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        task = await work(db, scenario, "Report export")
        for accepting in (True, False):
            with pytest.raises(ReviewRefused) as refused:
                await TaskBriefService(db).require_review(task, accepting=accepting)
            assert refused.value.code == "review_requires_resolved_leaf"
            assert str(refused.value) == "Review requires resolved, uncanceled leaf work"
            assert refused.value.detail()["next_step"]["kind"] == "resolve_work_first"


async def test_unaccepted_delivery_prerequisites_are_refused_with_their_own_code(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        delivered = await work(db, scenario, "Schema migration")
        delivered.status = "resolved"
        task = await resolved_with_brief(db, scenario, "Report export")
        db.add(DeliveryDependency(task_id=task.id, prerequisite_task_id=delivered.id))
        await db.commit()
        refused = await accept_refusal(db, task)
        assert refused.code == "delivery_prerequisites_not_accepted"
        assert str(refused) == "Delivery prerequisites must be accepted before this work can be accepted"
        step = refused.detail()["next_step"]
        assert step["kind"] == "accept_delivery_prerequisites"
        assert step["commands"]["rest"] == f"GET /api/tasks/{task.id}/delivery-dependencies"


async def test_evidence_recorded_for_an_earlier_brief_is_refused_as_stale(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        for progress in (None, {"brief_revision": 0, "criteria": []}):
            task = await resolved_with_brief(db, scenario, "Report export", progress=progress)
            refused = await accept_refusal(db, task, merge_gate=False)
            assert refused.code == "brief_evidence_stale"
            assert str(refused) == "Current brief evidence is required before acceptance"
            assert refused.detail()["next_step"]["kind"] == "record_current_evidence"


async def test_a_criterion_without_completed_evidence_is_refused_as_missing(delivery_store):
    factory, scenario, _ = delivery_store
    current = {"brief_revision": 1, "criteria": [{"criterion_id": "export", "criterion_revision": 1, "state": "completed", "evidence": ""}]}
    async with factory() as db:
        for criteria in ([], current["criteria"], [{**current["criteria"][0], "criterion_revision": 0, "evidence": "Ran it"}]):
            task = await resolved_with_brief(db, scenario, "Report export", progress={**current, "criteria": criteria})
            refused = await accept_refusal(db, task, merge_gate=False)
            assert refused.code == "criterion_evidence_missing"
            assert str(refused) == "Every current criterion requires completed progress and evidence"
            assert refused.detail()["next_step"]["kind"] == "record_criterion_evidence"


async def test_open_prerequisites_keep_their_own_code_and_no_refusal_reports_missing_evidence_unless_it_is(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        prerequisite = await work(db, scenario, "Shared parser")
        prerequisite.status = "resolved"
        task = await resolved_with_brief(db, scenario, "Report export", depends_on=[prerequisite.id])
        with pytest.raises(PrerequisitesNotClosed) as open_prerequisites:
            await TaskBriefService(db).require_review(task, accepting=True)
        assert open_prerequisites.value.code == "prerequisites_not_closed"

        # The task's own availability reports each cause under its own code, never one generic one.
        causes = {}
        for title, progress in (("Stale", None), ("Missing", {"brief_revision": 1, "criteria": []})):
            probe = await resolved_with_brief(db, scenario, title, progress=progress)
            actions = await TaskDomainService(db).allowed_actions(probe.id)
            accept = next(item for item in actions.actions if item.action == "accept_review")
            causes[title] = [(blocker.code, blocker.next_step.kind if blocker.next_step else None) for blocker in accept.blockers]
        assert causes == {"Stale": [("brief_evidence_stale", "record_current_evidence")],
                          "Missing": [("criterion_evidence_missing", "record_criterion_evidence")]}


async def test_the_http_refusal_names_the_code_and_next_step_while_the_message_stays(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        task = await resolved_with_brief(db, scenario, "Report export")
        task_id = task.id
        body = {"expected_version": task.version, "brief_revision": task.brief_revision,
                "artifact_revision": task.artifact_revision, "verdict": "accept", "reason": "Checked", "evidence": "Ran it"}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(f"/api/tasks/{task_id}/review", json=body)
    assert response.status_code == 422, response.text
    detail = response.json()["detail"]
    assert detail["code"] == "brief_evidence_stale"
    assert detail["message"] == "Current brief evidence is required before acceptance"
    assert detail["next_step"]["kind"] == "record_current_evidence"
    assert detail["next_step"]["commands"]["rest"] == f"POST /api/tasks/{task_id}/progress"
    # The MCP tool error is the same envelope.
    error = ReviewRefused(detail["code"], detail["message"], task_id=task_id)
    assert json.loads(_structured_tool_error(error)) == detail


@pytest.mark.parametrize("code", CODES + ("task_replaced",))
def test_every_cause_has_its_own_next_step(code):
    assert code in NEXT_STEPS
    assert next_step_for(code)["kind"]
    assert ReviewRefused(code, "Refused.").detail()["next_step"] == next_step_for(code)


def test_each_cause_has_a_different_next_step():
    kinds = [next_step_for(code)["kind"] for code in CODES + ("task_replaced",)]
    assert len(set(kinds)) == len(kinds)
