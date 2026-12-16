"""An unrelated profile edit preserves reviewed effort, never dispatch authority."""

import json
from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest
from sqlalchemy import func, select

from app.authority import Authority
from app.commands import PlanningConflict
from app.models.agent import AgentActor, AgentModelBinding, AgentRun, AgentTaskAssignment, TaskEvent
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.supplier_quota import SupplierQuotaLedgerEntry, SupplierQuotaWindowState
from app.models.task import Task, TaskDependency
from app.models.team_member import TeamMemberProfile
from app.schemas.agent import AgentRetainedEstimate
from app.schemas.iteration import QuotaReviewDecision
from app.schemas.team import TeamMemberProfileSkillCreate
from app.services import quota_review, retained_work
from app.services.agent_service import AgentConflictError, hash_api_key
from app.services.agent_work_service import AgentWorkService
from app.services.iteration_service import IterationService
from app.services.task_service import TaskService, TaskVersionConflictError
from app.services.team_service import TeamService
from tests.test_agent_definition_gaps import BRIEF
from tests.test_quota_planning import (
    MODELS,
    NOW,
    _account,
    _agent,
    _calendar,
    _iteration,
    _row,
    _work,
    clock,  # noqa: F401
    factory,  # noqa: F401
)


async def _release(db, task, worker, binding, pm):
    assignment = AgentTaskAssignment(task_id=task.id, task_version=task.version, actor_id=worker.id,
                                     team_member_id=task.assignee_id, state="cancelled")
    db.add(assignment)
    await db.flush()
    run = AgentRun(task_id=task.id, assignment_id=assignment.id, actor_id=worker.id,
                   model_binding_id=binding.id, model_binding_revision=binding.revision,
                   status="canceled", claim_generation=task.claim_generation, ended_at=NOW)
    db.add(run)
    await db.flush()
    run.execution_provenance = {
        "profile_id": worker.profile_id, "binding_id": binding.id, "binding_revision": binding.revision,
        "interruption_checkpoint": {
            "source": "sealed_worker_checkpoint", "output_state": "retained", "task_id": task.id,
            "assignment_id": assignment.id, "run_id": run.id, "actor_id": worker.id,
            "claim_generation": task.claim_generation,
        },
    }
    await TaskService(db).record_task_event(task.id, retained_work.RELEASE, {
        "task_id": task.id, "task_version": task.version, "cancelled_run_ids": [run.id],
        "cancelled_assignment_ids": [assignment.id], "released_actor_ids": [worker.id],
    }, actor_type="agent", actor_id=pm.id)
    return run


async def _review(db, pm, task, run_id, hours, *, kind="local_commit", version=None, key=None):
    body = AgentRetainedEstimate(expected_task_version=version or task.version, run_id=run_id, kind=kind,
                                 evidence_revision="d" * (64 if kind == "draft" else 40), remaining_hours=hours)
    return await AgentWorkService(db).estimate_retained_work(
        pm, task.id, body, idempotency_key=key or f"review-{task.id}",
        correlation_id=f"estimate-{task.id}", rationale="Allow for integration and review")


async def _setup(db, count):
    calendar = _calendar()
    current = _iteration("Current", date(2026, 12, 7), date(2026, 12, 31), calendar)
    earlier = _iteration("Earlier", date(2026, 11, 2), date(2026, 11, 27), calendar)
    project = Project(name="Shared")
    db.add(project)
    await db.flush()
    current.project_id = earlier.project_id = project.id
    account = await _account(db, used="29")
    profile, entry = await _agent(db, "worker", MODELS["opus"][0], account, "0.981633")
    worker = await db.scalar(select(AgentActor).where(AgentActor.profile_id == profile.id))
    binding = await db.scalar(select(AgentModelBinding).where(AgentModelBinding.actor_id == worker.id))
    member = _row(current, profile, "Worker")
    reviewer = TeamMemberProfile(display_name="Shared reviewer", profile_kind="agent", assignment_modes=["verification"])
    pm = AgentActor(name="planner", display_name="Planner", role="pm", api_key_hash=hash_api_key("planning-secret"),
                    scopes=json.dumps(["planning:write", "recovery:write", "tasks:read"]))
    db.add_all([pm, member, _row(current, reviewer, "Verification"), _row(earlier, reviewer, "Verification")])
    await db.flush()
    common = dict(project_id=project.id, start_date=current.start_date, end_date=current.start_date, brief=BRIEF,
                  brief_revision=1, tags=json.dumps(["agent", "cap:code"]))
    original = (3, 4, 3, 4, 5, 3, 5, 6, 3, 5, 5)
    remaining = (1.75, 3.5, 2.25, 3.5, 3.25, 1.25, 2.75, 2.25, 2.75, 2.25, 2.5)
    tasks = [_work(member, f"Retained {i}", h, status="active", claim_generation=1, **common)
             for i, h in enumerate(original[:count])]
    future = [_work(member, f"Planned {i}", h, **common) for i, h in enumerate((40, 6, 6, 4))]
    db.add_all([*tasks, *future])
    await db.flush()
    runs = [await _release(db, task, worker, binding, pm) for task in tasks]
    await db.commit()
    for task, run, hours in zip(tasks, runs, remaining[:count], strict=True):
        await _review(db, pm, task, run.id, hours, kind="draft" if task is tasks[0] else "local_commit")
    return SimpleNamespace(tasks=tasks, runs=runs, future=future, project=project, entry=entry, binding=binding,
                           earlier=earlier, current=current, reviewer=reviewer, worker=worker, pm=pm)


async def _revisions(db):
    return dict((await db.execute(select(Iteration.id, Iteration.revision))).all())


async def _summary(db, iteration_id, risk):
    summary = await IterationService(db).get_planning_readiness_summary(iteration_id)
    assert summary.checkpoints_done == 4, summary.checkpoints
    assert summary.quota_review and summary.quota_review.at_risk_task_ids == risk
    issue, = summary.supplier_quota_issues
    assert (issue.code, issue.planned_units, issue.available_units) == ("supplier_quota_drift", 82.4572, 71)
    assert summary.quota_utilization[0].unknown_effort_task_count == 0
    return summary.quota_review


async def test_profile_edits_preserve_the_forecast_but_expire_the_allowance(factory, monkeypatch):
    monkeypatch.setattr(quota_review, "utc_now", lambda: NOW)
    async with factory() as db:
        data = await _setup(db, 11)
        iteration_id = data.current.id
        old_revisions = await _revisions(db)
        assert set(old_revisions) == {iteration_id, data.earlier.id}
        before = {t.id: (t.version, t.effort_hours, t.assignee_id, t.start_date, t.end_date) for t in data.tasks}
        first, run = data.tasks[0], data.runs[0]
        task_id, run_id, pm_id = first.id, run.id, data.pm.id
        risk = [t.id for t in data.future[1:]]
        db.info["authority"] = Authority(principal_id=None, kind="human", local=True, local_admin=True)
        review = await _summary(db, iteration_id, risk)
        command = QuotaReviewDecision(task_id=task_id, task_version=first.version, digest=review.digest,
                                      decision="allow", reason="Deliver one unaffected handoff")
        service = quota_review.QuotaReviewService(db)
        await service.record(iteration_id, command)
        assert (await _summary(db, iteration_id, risk)).allowed_task_id == task_id
        for key in ("backend-python", "mcp-agent-api"):
            await TeamService(db).add_profile_skill(data.reviewer.id, TeamMemberProfileSkillCreate(
                skill_key=key, skill_name=key, level=3, expected_revisions=await _revisions(db)))
        assert await _revisions(db) == {iid: rev + 2 for iid, rev in old_revisions.items()}
        updated = await _summary(db, iteration_id, risk)
        assert updated.digest != review.digest and updated.allowed_task_id is None
        tasks = list((await db.scalars(select(Task).where(Task.id.in_(before)).execution_options(
            populate_existing=True))).all())
        assert {t.id: (t.version - 2, t.effort_hours, t.assignee_id, t.start_date, t.end_date) for t in tasks} == before
        visible = await retained_work.retained_work(db, tasks)
        assert len(visible) == 11 and {item.estimate_state for item in visible.values()} == {"current"}
        assert all(item.reviewed_by == pm_id and item.reviewed_at for item in visible.values())
        assert sum((await retained_work.planning_hours(db, tasks)).values()) == Decimal(28)
        assert await db.scalar(select(SupplierQuotaWindowState.used)) == Decimal(29)
        assert not await db.scalar(select(func.count()).select_from(SupplierQuotaLedgerEntry))
        with pytest.raises(PlanningConflict, match="Refresh"):
            await service.record(iteration_id, command)

    # A planner holding a task version from before the two profile edits must refresh.
    async with factory() as db:
        with pytest.raises(TaskVersionConflictError):
            await _review(db, await db.get(AgentActor, pm_id), await db.get(Task, task_id), run_id, 2,
                          version=command.task_version, key="stale-revision")
    async with factory() as db:
        assert await db.scalar(select(func.count()).select_from(TaskEvent).where(
            TaskEvent.event_type == retained_work.ESTIMATE)) == 11

@pytest.mark.parametrize("change", ["brief", "dependency", "assignee", "effort", "seal", "evidence", "model", "policy"])
async def test_only_unchanged_review_bases_can_supply_hours(factory, change):
    async with factory() as db:
        data = await _setup(db, 2)
        first, control = data.tasks
        if change == "brief":
            first.brief = {**first.brief, "scope": "A different integration"}
            first.brief_revision += 1
        elif change == "dependency":
            db.add(TaskDependency(task_id=first.id, depends_on_id=data.future[0].id))
        elif change == "assignee":
            first.assignee_id = None
        elif change == "effort":
            first.effort_hours += 1
        elif change == "seal":
            run = data.runs[0]
            info = run.execution_provenance
            run.execution_provenance = {**info, "interruption_checkpoint": {
                **info["interruption_checkpoint"], "commit_urls": ["https://example.test/other"]}}
        elif change == "evidence":
            # A different draft hash cannot borrow the previous decision.
            prior = (await retained_work.latest_events(db, [first.id], [retained_work.ESTIMATE]))[first.id]
            payload = {**json.loads(prior.payload), "evidence_revision": "a" * 64}
            await TaskService(db).record_task_event(first.id, retained_work.ESTIMATE, payload,
                                                     actor_type="agent", actor_id=data.pm.id)
        elif change == "model":
            data.entry.revision += 1
            data.entry.configured_model_alias = "alternate-runtime"
        elif change == "policy":
            data.project.require_different_review_publisher = True
        await db.commit()
        items = await retained_work.retained_work(db, data.tasks)
        stale = items[first.id]
        assert stale.estimate_state == "review_required" and stale.review_reason == "basis_changed"
        assert stale.previous_hours == 1.75 and stale.remaining_hours is None
        assert stale.reviewed_at and stale.reviewed_by == data.pm.id
        assert (await retained_work.planning_hours(db, data.tasks))[first.id] is None
        if change in {"model", "policy"}:
            assert items[control.id].estimate_state == "review_required"
        else:
            assert items[control.id].estimate_state == "current" and items[control.id].remaining_hours == 3.5


async def test_old_event_without_review_basis_requires_fresh_pm_action(factory):
    async with factory() as db:
        data = await _setup(db, 1)
        task, = data.tasks
        run, = data.runs
        prior = (await retained_work.latest_events(db, [task.id], [retained_work.ESTIMATE]))[task.id]
        body = json.loads(prior.payload)
        body.pop("estimate_basis")
        await TaskService(db).record_task_event(task.id, retained_work.ESTIMATE, body,
                                                actor_type="agent", actor_id=data.pm.id)
        await db.commit()
        previous = (await retained_work.retained_work(db, [task]))[task.id]
        assert previous.estimate_state == "review_required" and previous.review_reason == "missing_evidence"
        assert previous.remaining_hours is None
        await _review(db, data.pm, task, run.id, 1.75, kind="draft", key="fresh-evidence")
        current = (await retained_work.retained_work(db, [task]))[task.id]
        assert current.estimate_state == "current" and current.remaining_hours == 1.75


async def test_other_project_and_replacement_run_cannot_inherit_the_prior_review(factory):
    async with factory() as db:
        data = await _setup(db, 2)
        moved, replaced = data.tasks
        other = Project(name="Another project")
        db.add(other)
        await db.flush()
        moved.project_id = other.id
        moved.iteration_id = None
        moved.assignee_id = None
        replaced.claim_generation += 1
        replacement = await _release(db, replaced, data.worker, data.binding, data.pm)
        await db.commit()
        ids = moved.id, replaced.id
        items = await retained_work.retained_work(db, data.tasks)
        assert items[replaced.id].run_id == replacement.id
        for item in items.values():
            assert item.remaining_hours is item.previous_hours is item.reviewed_by is item.reviewed_at is None
            assert item.evidence_revision is None
        other_id = other.id
    async with factory() as db:
        db.info["authority"] = Authority(principal_id=None, kind="human", projects={other_id: "viewer"})
        assert await TaskService(db).get_by_id(ids[1]) is None
        assert await retained_work.latest_events(db, [ids[1]], [retained_work.ESTIMATE]) == {}


async def test_response_replay_and_stale_observation_cannot_replace_a_newer_review(factory):
    async with factory() as db:
        data = await _setup(db, 1)
        task, = data.tasks
        task_id, pm_id, run_id = task.id, data.pm.id, data.runs[0].id
        revision = task.version
        # Both planners have just seen this version. One reviews the newer commit first.
        winner = await _review(db, data.pm, task, run_id, 2, key="updated-commit")
        assert winner.task_version == revision + 1
    async with factory() as db:
        with pytest.raises(TaskVersionConflictError):
            await _review(db, await db.get(AgentActor, pm_id), await db.get(Task, task_id), run_id, 3,
                          key="outdated-commit", version=revision)
    async with factory() as db:
        with pytest.raises(AgentConflictError, match="idempotency_mismatch"):
            await _review(db, await db.get(AgentActor, pm_id), await db.get(Task, task_id), run_id, 3,
                          key="updated-commit", version=revision)
    async with factory() as db:
        replay = await _review(db, await db.get(AgentActor, pm_id), await db.get(Task, task_id), run_id, 1.75,
                                kind="draft", version=revision - 1)
        assert replay.task_version == revision and replay.kind == "draft"
    async with factory() as db:
        task = await db.get(Task, task_id)
        projection = (await retained_work.retained_work(db, [task]))[task_id]
        assert projection.kind == "local_commit" and projection.evidence_revision == winner.evidence_revision
        assert projection.remaining_hours == winner.remaining_hours == 2
        assert await db.scalar(select(func.count()).select_from(TaskEvent).where(
            TaskEvent.event_type == retained_work.ESTIMATE)) == 2
