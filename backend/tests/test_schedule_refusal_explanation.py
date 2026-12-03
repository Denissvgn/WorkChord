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


async def test_missing_dates_refusal_names_the_blocker_instead_of_auto_schedule(delivery_store):
    factory, scenario, _ = delivery_store
    task_id = scenario.tasks["nested"]
    async with factory() as db:
        task = await TaskService(db).get_by_id(task_id)
        with pytest.raises(ValueError) as refused:
            await TaskService(db).change_status(task_id, "active", expected_version=task.version)
    message = str(refused.value)
    assert "Run Auto-Schedule" not in message
    assert "Auto-Schedule is currently refused" in message
    assert "Shared owner" in message and "2026-01-05" in message


async def test_missing_dates_refusal_still_recommends_auto_schedule_when_it_can_run(delivery_store):
    factory, scenario, _ = delivery_store
    await _share_half(factory, scenario)
    task_id = scenario.tasks["nested"]
    async with factory() as db:
        task = await TaskService(db).get_by_id(task_id)
        with pytest.raises(ValueError, match="Run Auto-Schedule"):
            await TaskService(db).change_status(task_id, "active", expected_version=task.version)
