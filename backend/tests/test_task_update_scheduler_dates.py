"""A task update that names a scheduler-owned date is refused, never silently dropped."""

import httpx
import pytest

from app.commands import PlanningConflict
from app.main import app
from app.models.task import Task
from app.refusal_next_steps import next_step_for
from app.schemas.agent import AgentTaskPatch
from app.schemas.task import TaskBatchUpdateItem, TaskUpdate
from tests.test_delivery_scenarios import delivery_store


@pytest.mark.parametrize("field", ["start_date", "end_date"])
@pytest.mark.parametrize("build", [
    lambda field: TaskUpdate.model_validate({field: "2027-01-05"}),
    lambda field: AgentTaskPatch.model_validate({"expected_version": 1, field: "2027-01-05"}),
    lambda field: TaskBatchUpdateItem.model_validate({"task_id": 1, "update": {field: "2027-01-05"}}),
], ids=["task_update", "agent_task_patch", "batch_item"])
def test_every_update_schema_refuses_a_scheduler_date_with_the_schedule_route(build, field):
    with pytest.raises(PlanningConflict) as refused:
        build(field)
    detail = refused.value.detail()
    assert detail["code"] == "dates_set_by_scheduler"
    assert detail["next_step"] == next_step_for("dates_set_by_scheduler")
    assert detail["next_step"]["kind"] == "use_schedule_route"
    assert detail["next_step"]["commands"]["rest"] == "POST /api/iterations/{iteration_id}/schedule"


def test_updates_without_dates_still_validate():
    assert TaskUpdate.model_validate({"title": "Renamed"}).title == "Renamed"
    assert TaskUpdate.model_validate({}).model_dump(exclude_unset=True) == {}
    assert AgentTaskPatch.model_validate({"expected_version": 2, "priority": 3}).priority == 3


async def test_put_task_refuses_dates_and_leaves_the_task_unchanged(delivery_store):
    factory, scenario, _ = delivery_store
    task_id = scenario.tasks["planned"]
    async with factory() as db:
        before = await db.get(Task, task_id)
        version, title, start, end = before.version, before.title, before.start_date, before.end_date
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        refused = await client.put(f"/api/tasks/{task_id}", json={
            "title": "Dated edit", "start_date": "2027-01-05", "end_date": "2027-01-09", "expected_version": version})
        assert refused.status_code == 409, refused.text
        detail = refused.json()["detail"]
        assert detail["code"] == "dates_set_by_scheduler"
        assert detail["next_step"]["kind"] == "use_schedule_route"
        async with factory() as db:
            task = await db.get(Task, task_id)
            assert (task.version, task.title, task.start_date, task.end_date) == (version, title, start, end)

        accepted = await client.put(f"/api/tasks/{task_id}", json={"title": "Undated edit", "expected_version": version})
        assert accepted.status_code == 200, accepted.text
        assert accepted.json()["title"] == "Undated edit"
