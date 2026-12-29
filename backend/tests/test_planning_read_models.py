"""Independent synthetic counterexamples for read-model and inherited policy parity."""
from datetime import UTC, date, datetime

import pytest
from sqlalchemy import select

from app.commands import PlanningConflict, command_transaction
from app.models.calendar import Calendar
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.task import Task
from app.models.task_status_log import TaskStatusLog
from app.models.team_member import TeamMemberProfile, Vacation
from app.services import project_service, work_metrics
from app.services.capacity_service import CapacityService
from app.services.iteration_service import IterationService
from app.services.project_service import ProjectService
from app.services.scheduler_service import IncrementalScheduler, SchedulerService
from app.services.team_service import TeamService
from app.services.task_service import TaskService
from app.services.assignee_recommendation_service import AssigneeRecommendationService
from app.mcp_agent_tools import get_team_member_workload
from app.routers.team import get_member_workload
from tests.support.working_day import pin_working_day
from tests.test_profile_capacity import allocation, db_session
from tests.test_delivery_scenarios import delivery_store
from tests.test_task_postponement import _evidenced_task


async def test_workload_follows_review_and_reopen(delivery_store):
    from app.authority import Authority
    from app.schemas.task_brief import TaskReviewWrite
    from app.schemas.task_domain import TaskActionRequest
    from app.services.task_brief_service import TaskBriefService
    from app.services.task_domain_service import TaskDomainService

    factory, scenario, _ = delivery_store
    async with factory() as db:
        task, worker, reviewer_id = await _evidenced_task(db, scenario, resolve=True)
        db.info.pop("authority", None)
        member = await allocation(db, profile=TeamMemberProfile(display_name="Assigned owner"))
        member.iteration.project_id = scenario.projects[0]
        task.iteration_id, task.assignee_id = member.iteration_id, member.id
        task.nominal_day_hours, task.effort_hours = 6, 40
        await db.commit()
        db.info["authority"] = worker
        service = TeamService(db)
        before = await service.get_workload(member.id)
        assert (before.allocated_hours, before.workload_status) == (40, "red")
        db.info["authority"] = Authority(reviewer_id, "human", workspace_role="member", projects={scenario.projects[0]: "reviewer"})
        task = await TaskBriefService(db).review(task.id, TaskReviewWrite(expected_version=task.version,
            brief_revision=task.brief_revision, artifact_revision=task.artifact_revision, verdict="accept", reason="Verified"))
        closed = await service.get_workload(member.id)
        assert task.status == "closed" and (closed.allocated_hours, closed.workload_status) == (0, "green")
        db.info["authority"] = worker
        task = await TaskDomainService(db).command(task.id, TaskActionRequest(action="reopen", expected_version=task.version, reason="Follow up"))
        reopened = await service.get_workload(member.id)
        assert task.status == "active" and (reopened.allocated_hours, reopened.workload_status) == (40, "red")


async def test_current_workload_excludes_finished_work_and_preserves_delivery(db_session):
    member = await allocation(db_session, profile=TeamMemberProfile(display_name="Current owner"))
    finished = Task(title="Delivered", iteration_id=member.iteration_id, assignee_id=member.id,
        status="closed", effort_hours=60, nominal_day_hours=6,
        baseline_start_date=date(2026, 9, 28), baseline_end_date=date(2026, 10, 5),
        actual_start_date=date(2026, 9, 28), actual_end_date=date(2026, 9, 30))
    db_session.add(finished)
    await db_session.flush()
    db_session.add(TaskStatusLog(task_id=finished.id, from_status="resolved", to_status="closed"))
    await db_session.commit()
    service = TeamService(db_session)
    rest = (await get_member_workload(member.id, service)).model_dump(mode="json")
    mcp = await get_team_member_workload(db_session, member.id)
    assert rest == mcp
    assert (rest["allocated_hours"], rest["allocated_days"], rest["workload_percent"]) == (0, 0, 0)
    assert rest["free_hours"] == rest["capacity_hours"] == 29
    assert rest["workload_status"] == "green"
    projection = await CapacityService(db_session).projection(member.profile_id, date(2026, 9, 28), date(2026, 10, 5))
    assert all(day["committed_effort_hours"] == 0 for day in projection["days"])
    summary = await IterationService(db_session).get_summary(member.iteration_id)
    assert summary.completed_tasks == 1 and summary.total_effort_days == 10
    history = await TaskService(db_session).get_status_history(finished.id)
    assert [(entry.from_status, entry.to_status) for entry in history] == [("resolved", "closed")]
    assert (finished.baseline_end_date, finished.actual_start_date, finished.actual_end_date) == (
        date(2026, 10, 5), date(2026, 9, 28), date(2026, 9, 30))
    member.availability_percent = 0
    await db_session.commit()
    rest = (await get_member_workload(member.id, service)).model_dump(mode="json")
    assert rest == await get_team_member_workload(db_session, member.id)
    assert (rest["capacity_hours"], rest["free_hours"], rest["allocated_hours"], rest["workload_status"]) == (0, 0, 0, "green")
    target = Task(title="Unassigned", iteration_id=member.iteration_id, effort_hours=1, nominal_day_hours=6)
    db_session.add(target)
    await db_session.commit()
    recommendations = await AssigneeRecommendationService(db_session).recommend_for_task(target.id)
    recommendation = next(row for row in recommendations if row.team_member_id == member.id)
    assert "has available capacity" not in recommendation.rationale


async def test_current_workload_tracks_eligible_leaves_and_recommendations(db_session):
    from app.models.team_member import TeamMember
    member = await allocation(db_session, profile=TeamMemberProfile(display_name="Available owner"))
    busy = TeamMember(name="Busy", position="Developer", iteration_id=member.iteration_id,
        availability_percent=100, operational_utilization=20, professionalism_coefficient=1.25)
    db_session.add(busy)
    await db_session.flush()
    grouping = Task(title="Grouping", iteration_id=member.iteration_id, assignee_id=member.id,
        is_summary=True, effort_hours=90, nominal_day_hours=6)
    deferred = Task(title="Deferred grouping", iteration_id=member.iteration_id, is_summary=True,
        is_deferred=True, effort_hours=0, nominal_day_hours=6)
    db_session.add_all([grouping, deferred])
    await db_session.flush()
    planned = Task(title="Planned", iteration_id=member.iteration_id, parent_id=grouping.id,
        assignee_id=member.id, status="planned", effort_hours=4, nominal_day_hours=6)
    db_session.add_all([planned,
        Task(title="Active", iteration_id=member.iteration_id, assignee_id=member.id, status="active", effort_hours=5, nominal_day_hours=6),
        Task(title="Review", iteration_id=member.iteration_id, assignee_id=member.id, status="resolved", effort_hours=6, nominal_day_hours=6),
        Task(title="Done", iteration_id=member.iteration_id, assignee_id=member.id, status="closed", effort_hours=60, nominal_day_hours=6),
        Task(title="Paused", iteration_id=member.iteration_id, assignee_id=member.id, status="postponed", effort_hours=60, nominal_day_hours=6),
        Task(title="Canceled", iteration_id=member.iteration_id, assignee_id=member.id, canceled_at=datetime(2026, 9, 28, tzinfo=UTC), effort_hours=60, nominal_day_hours=6),
        Task(title="Deferred leaf", iteration_id=member.iteration_id, parent_id=deferred.id, assignee_id=member.id, effort_hours=60, nominal_day_hours=6),
        Task(title="Open overload", iteration_id=member.iteration_id, assignee_id=busy.id, effort_hours=60, nominal_day_hours=6),
    ])
    target = Task(title="New work", iteration_id=member.iteration_id, effort_hours=0, nominal_day_hours=6)
    db_session.add(target)
    await db_session.commit()
    service = TeamService(db_session)
    workload = await service.get_workload(member.id)
    assert (workload.allocated_hours, workload.workload_status) == (15, "green")
    assert (await service.get_workload(busy.id)).workload_status == "red"
    recommendations = await AssigneeRecommendationService(db_session).recommend_for_task(target.id)
    by_id = {row.team_member_id: row for row in recommendations}
    assert "Workload is red" not in by_id[member.id].workload_warnings
    assert "Workload is red" in by_id[busy.id].workload_warnings
    assert by_id[member.id].score > by_id[busy.id].score
    planned.status = "closed"
    await db_session.commit()
    assert (await service.get_workload(member.id)).allocated_hours == 11
    planned.status = "planned"
    await db_session.commit()
    assert (await service.get_workload(member.id)).allocated_hours == 15


async def test_iteration_readiness_uses_actual_person_hours(db_session):
    member = await allocation(db_session, profile=TeamMemberProfile(display_name="Availability owner"))
    db_session.add_all([
        Vacation(team_member_id=member.id, start_date=date(2026, 9, 28), end_date=date(2026, 9, 29)),
        Vacation(team_member_id=member.id, start_date=date(2026, 9, 29), end_date=date(2026, 9, 30)),
    ])
    await db_session.commit()
    service = IterationService(db_session)
    capacity = await TeamService(db_session).calculate_capacity(member.id)
    assert capacity.hours == 11
    readiness = await service.get_planning_readiness_summary(member.iteration_id)
    assert readiness.team_capacity_hours == capacity.hours
    summary = await service.get_summary(member.iteration_id)
    # A legacy day remains explicitly normalized using the declared person calendar.
    assert summary.team_capacity_days == pytest.approx(capacity.hours / 6, abs=.05)


async def test_readiness_overload_uses_current_effort_but_keeps_delivery_totals(db_session):
    member = await allocation(db_session, profile=TeamMemberProfile(display_name="Readiness owner"))
    task = Task(title="Delivered", iteration_id=member.iteration_id, assignee_id=member.id,
        status="closed", effort_hours=60, nominal_day_hours=6,
        start_date=date(2026, 9, 28), end_date=date(2026, 10, 2))
    db_session.add(task)
    await db_session.commit()
    service = IterationService(db_session)
    closed = await service.get_planning_readiness_summary(member.iteration_id)
    assert closed.risk_count == 0
    assert (closed.planned_hours, closed.assigned_hours) == (60, 60)
    assert next(item for item in closed.checkpoints if item.id == "review").state == "done"
    task.status = "resolved"
    await db_session.commit()
    current = await service.get_planning_readiness_summary(member.iteration_id)
    assert current.risk_count == 1
    assert next(item for item in current.checkpoints if item.id == "review").state == "warn"
    assert (task.start_date, task.end_date) == (date(2026, 9, 28), date(2026, 10, 2))


async def deferred_leaf(db):
    member = await allocation(db, profile=TeamMemberProfile(display_name="Scheduled owner"))
    parent = Task(title="Deferred grouping", iteration_id=member.iteration_id, is_summary=True,
        is_deferred=True, effort_hours=0, nominal_day_hours=6)
    db.add(parent)
    await db.flush()
    leaf = Task(title="Unflagged child", iteration_id=member.iteration_id, parent_id=parent.id,
        assignee_id=member.id, is_deferred=False, effort_hours=6, nominal_day_hours=6)
    db.add(leaf)
    await db.commit()
    return member.id, member.profile_id, member.iteration_id, leaf.id


async def test_schedule_preview_does_not_allocate_inherited_deferred_leaf(db_session, monkeypatch):
    pin_working_day(monkeypatch, date(2026, 9, 28))
    _, _, iteration_id, leaf_id = await deferred_leaf(db_session)
    before = (await db_session.get(Task, leaf_id)).version
    async with command_transaction(db_session, mode="preview"):
        result = await SchedulerService(db_session).schedule_iteration(iteration_id, commit=False)
        leaf = await db_session.get(Task, leaf_id)
        assert leaf.start_date is None and leaf.end_date is None
        assert leaf_id not in {decision.task_id for decision in result.decisions}
        assert leaf_id not in {item.task_id for item in result.unscheduled}
    assert (await db_session.get(Task, leaf_id)).version == before


async def test_capacity_projection_does_not_count_inherited_deferred_baseline(db_session):
    member_id, profile_id, _, leaf_id = await deferred_leaf(db_session)
    leaf = await db_session.get(Task, leaf_id)
    leaf.baseline_start_date = leaf.baseline_end_date = date(2026, 9, 28)
    await db_session.commit()
    projection = await CapacityService(db_session).projection(profile_id, date(2026, 9, 28), date(2026, 9, 28))
    assert projection["days"][0]["committed_effort_hours"] == 0
    workload = await TeamService(db_session).get_workload(member_id)
    assert workload.allocated_days == 0
    assert workload.allocated_hours == 0 and workload.free_hours == workload.capacity_hours


async def test_workload_and_readiness_report_hours_with_the_day_length(db_session):
    member = await allocation(db_session, profile=TeamMemberProfile(display_name="Hours owner"))
    db_session.add_all([
        Task(title="Assigned work", iteration_id=member.iteration_id, assignee_id=member.id, effort_hours=4, nominal_day_hours=6),
        Task(title="Unassigned work", iteration_id=member.iteration_id, effort_hours=3, nominal_day_hours=6),
    ])
    await db_session.commit()
    capacity = await TeamService(db_session).calculate_capacity(member.id)
    workload = await TeamService(db_session).get_workload(member.id)
    assert (workload.capacity_hours, workload.allocated_hours) == (capacity.hours, 4)
    assert workload.free_hours == pytest.approx(capacity.hours - 4)
    assert workload.capacity_days == pytest.approx(workload.capacity_hours / workload.nominal_day_hours)
    readiness = await IterationService(db_session).get_planning_readiness_summary(member.iteration_id)
    assert (readiness.planned_hours, readiness.assigned_hours) == (7, 4)


async def test_incremental_schedule_excludes_inherited_deferred_work(db_session):
    _, _, iteration_id, leaf_id = await deferred_leaf(db_session)
    result = await IncrementalScheduler(SchedulerService(db_session))._reschedule_subset(iteration_id, {leaf_id})
    assert result.rescheduled_count == 0 and not result.decisions
    assert (await db_session.get(Task, leaf_id)).start_date is None


async def test_yaml_schedule_orders_inherited_optional_after_required_work(db_session, monkeypatch):
    pin_working_day(monkeypatch, date(2026, 9, 28))
    member = await allocation(db_session, profile=TeamMemberProfile(display_name="Scheduled owner"))
    parent = Task(title="Optional grouping", iteration_id=member.iteration_id, is_summary=True, is_optional=True)
    db_session.add(parent)
    await db_session.flush()
    optional = Task(title="Optional leaf", iteration_id=member.iteration_id, parent_id=parent.id,
        assignee_id=member.id, priority=0, effort_hours=6, nominal_day_hours=6)
    required = Task(title="Required leaf", iteration_id=member.iteration_id, assignee_id=member.id,
        priority=100, effort_hours=6, nominal_day_hours=6)
    db_session.add_all([optional, required])
    await db_session.commit()
    async with command_transaction(db_session, mode="preview"):
        await SchedulerService(db_session).schedule_iteration(member.iteration_id, commit=False)
        assert required.start_date < optional.start_date


async def test_readiness_reports_shared_booking_risk_without_private_task_details(db_session):
    profile = TeamMemberProfile(display_name="Shared person")
    first = await allocation(db_session, profile=profile)
    await allocation(db_session, profile=profile)
    summary = await IterationService(db_session).get_planning_readiness_summary(first.iteration_id)
    assert summary.task_count == 0 and summary.risk_count > 0


async def test_capacity_refuses_incomplete_ancestry_but_ignores_unrelated_scope(db_session):
    member = await allocation(db_session, profile=TeamMemberProfile(display_name="Capacity owner"))
    unrelated = await allocation(db_session, profile=TeamMemberProfile(display_name="Other owner"))
    broken = Task(title="Broken unrelated ancestry", iteration_id=unrelated.iteration_id)
    db_session.add(broken)
    await db_session.flush()
    broken.parent_id = broken.id
    await db_session.commit()
    assert (await IterationService(db_session).get_planning_readiness_summary(member.iteration_id)).task_count == 0
    with pytest.raises(PlanningConflict, match="ancestry"):
        await IterationService(db_session).get_planning_readiness_summary(unrelated.iteration_id)


@pytest.mark.parametrize("zone, expected_days", [("Asia/Tokyo", -1), ("America/Los_Angeles", 0)])
def test_project_target_risk_uses_declared_working_date(monkeypatch, zone, expected_days):
    instant = datetime(2026, 1, 20, 23, 30, tzinfo=UTC)
    class ServerDate(date):
        @classmethod
        def today(cls):
            return cls(2026, 1, 20)
    monkeypatch.setattr(project_service, "date", ServerDate)
    monkeypatch.setattr(work_metrics, "utc_now", lambda: instant)
    project = Project(name="Zoned delivery", timezone=zone, target_date=date(2026, 1, 20),
        start_date=date(2026, 1, 10), status="active")
    risk = ProjectService(None)._calculate_target_date_risk(project, total_tasks=1, completed_tasks=0,
        completion_percent=0, blocked_tasks=0, overdue_tasks=0, remaining_effort_days=1,
        task_start_date=date(2026, 1, 10), task_end_date=date(2026, 1, 20))
    assert risk[3] == expected_days
