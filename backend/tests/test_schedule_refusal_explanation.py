"""A refused Auto-Schedule or refused start names the profile, days and iterations in conflict."""

import httpx
import pytest

from app.main import app
from app.models.team_member import TeamMember
from app.services.task_service import TaskService
from tests.test_delivery_scenarios import delivery_store  # noqa: F401 - fixture


async def _share_half(factory, scenario):
    """Allocate the shared owner at 50% in both iterations, which fits their capacity."""
    async with factory() as db:
        for member_id in scenario.capacity_rows:
            (await db.get(TeamMember, member_id)).availability_percent = 50
        await db.commit()


async def test_schedule_refusal_lists_profile_dates_and_sharing_iterations(delivery_store):
    factory, scenario, _ = delivery_store
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(f"/api/iterations/{scenario.iterations[0]}/schedule")
    assert response.status_code == 409, response.text
    detail = response.json()["detail"]
    assert detail["code"] == "shared_capacity_overallocated"
    [issue] = [item for item in detail["capacity_issues"] if item["code"] == "shared_capacity_overallocated"]
    assert issue["profile_id"] == scenario.profile
    assert issue["profile_name"] == "Shared owner"
    assert issue["date_ranges"][0]["start_date"] == "2026-01-05"
    assert issue["dates"][0] == "2026-01-05"
    assert {row["iteration_id"] for row in issue["iterations"]} == set(scenario.iterations)
    assert [row["is_current"] for row in issue["iterations"]].count(True) == 1


async def test_schedule_refuses_an_unrecognized_capacity_issue_even_with_a_rebaseline_reason(delivery_store, monkeypatch):
    from app.services.capacity_service import CapacityService

    schedule_issues = CapacityService.schedule_issues

    async def issues_with_unknown_code(self, iteration, members, **kwargs):
        await schedule_issues(self, iteration, members, **kwargs)
        return [{"code": code, "message": "Capacity needs attention."} for code in (
            "supplier_quota_drift", "supplier_quota_unknown", "committed_capacity_preexisting",
            "committed_capacity_exceeded", "future_capacity_issue",
        )]

    monkeypatch.setattr(CapacityService, "schedule_issues", issues_with_unknown_code)
    _, scenario, _ = delivery_store
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(f"/api/iterations/{scenario.iterations[0]}/schedule",
                                     json={"rebaseline_reason": "Customer moved the launch"})

    assert response.status_code == 409, response.text
    detail = response.json()["detail"]
    assert detail["code"] == "future_capacity_issue"
    assert [issue["code"] for issue in detail["capacity_issues"]] == ["future_capacity_issue"]


async def test_missing_dates_refusal_names_the_blocker_instead_of_auto_schedule(delivery_store):
    factory, scenario, _ = delivery_store
    task_id = scenario.tasks["nested"]
    async with factory() as db:
        task = await TaskService(db).get_by_id(task_id)
        with pytest.raises(ValueError) as refused:
            await TaskService(db).change_status(task_id, "active", expected_version=task.version)
    message = str(refused.value)
    assert "Applying the schedule on Plan is refused now: Shared owner" in message and "2026-01-05" in message
    assert "rebaseline reason" not in message


async def test_missing_dates_refusal_leads_to_plan_when_the_schedule_can_be_applied(delivery_store):
    factory, scenario, _ = delivery_store
    await _share_half(factory, scenario)
    task_id = scenario.tasks["nested"]
    async with factory() as db:
        task = await TaskService(db).get_by_id(task_id)
        with pytest.raises(ValueError, match="Calculate the schedule of the task's iteration") as refused:
            await TaskService(db).change_status(task_id, "active", expected_version=task.version)
    assert "refused now" not in str(refused.value)


async def test_bulk_status_change_uses_the_same_blocker_aware_refusal(delivery_store):
    factory, scenario, _ = delivery_store
    payload = {"task_ids": [scenario.tasks["nested"]], "action": "change_status", "payload": {"status": "active"}}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/tasks/bulk-operations", json=payload)
    assert response.status_code == 200, response.text
    error = response.json()["results"][0]["error"]
    assert "Applying the schedule on Plan is refused now: Shared owner" in error


async def test_bulk_blockers_are_computed_once_per_iteration(delivery_store, monkeypatch):
    from app.models.task import Task, TaskStatus
    from app.services import task_status_service
    from app.services.task_bulk_operation_service import TaskBulkOperationService
    factory, scenario, _ = delivery_store
    calls = []

    async def blockers(db, iteration_id):
        calls.append(iteration_id)
        return task_status_service.ScheduleState(True, [{"code": "iteration_closed", "message": "x"}])

    monkeypatch.setattr(task_status_service, "auto_schedule_blockers", blockers)
    async with factory() as db:
        service = TaskBulkOperationService(db)
        task = await TaskService(db).get_by_id(scenario.tasks["nested"])
        for _ in range(3):
            assert "iteration is closed" in await service._status_transition_error(task, TaskStatus.ACTIVE, "en")
    assert calls == [task.iteration_id]


def test_russian_refusal_is_fully_russian():
    from app.services.language_service import closed_iteration_schedule_message, schedule_next_step_message
    text = closed_iteration_schedule_message("ru") + schedule_next_step_message(
        "ru", refused=True, may_edit=True, may_schedule=True, blockers=[
        {"code": "iteration_closed", "message": "the iteration is closed."},
        {"code": "calendar_outside_year", "message": "Select an annual calendar for every year of this iteration."},
        {"code": "shared_capacity_overallocated", "profile_id": 1, "profile_name": "Сэм",
         "date_ranges": [{"start_date": "2026-01-05", "end_date": "2026-01-09"}], "iterations": [{"name": "А"}]},
        ])
    assert "итерация закрыта" in text and "с 2026-01-05 по 2026-01-09" in text
    assert not any(word in text for word in ("iteration", "Select", " to "))


async def test_unexplainable_blockers_keep_the_plain_missing_dates_refusal(delivery_store, monkeypatch):
    from app.commands import PlanningConflict
    from app.services.capacity_service import CapacityService

    async def refused(self, iteration, members):
        raise PlanningConflict("profile_unavailable", "Profile not found or inaccessible.")

    monkeypatch.setattr(CapacityService, "schedule_issues", refused)
    factory, scenario, _ = delivery_store
    task_id = scenario.tasks["nested"]
    async with factory() as db:
        task = await TaskService(db).get_by_id(task_id)
        with pytest.raises(ValueError, match="Calculate the schedule of the task's iteration") as refused:
            await TaskService(db).change_status(task_id, "active", expected_version=task.version)
    assert "refused now" not in str(refused.value)


async def test_unreadable_project_iterations_are_counted_never_named(delivery_store):
    from app.authority import Authority
    from app.services.iteration_service import IterationService
    from app.services.capacity_service import CapacityService
    from app.services.team_service import TeamService
    factory, scenario, _ = delivery_store
    async with factory() as db:
        readable = scenario.projects[0]
        iteration = await IterationService(db).get_by_id(scenario.iterations[0])
        members = await TeamService(db).get_by_iteration(iteration.id)
        db.info["authority"] = Authority(principal_id=1, kind="human", workspace_role="member", projects={readable: "manager"})
        issues = await CapacityService(db).schedule_issues(iteration, members)
    [issue] = [item for item in issues if item["code"] == "shared_capacity_overallocated"]
    assert [row["iteration_id"] for row in issue["iterations"]] == [scenario.iterations[0]]
    assert issue["hidden_iteration_count"] == 1
    assert "Harbor" not in str(issue)
