"""A schedule preview reports the allocation refusal the apply would give."""

from datetime import date, datetime, timezone

import httpx
import pytest
from fastapi import Request
from sqlalchemy import select

from app.commands import command_transaction
from app.database import get_db
from app.main import app
from app.models.task import Task
from tests.test_scheduler_dependencies import make_plan


@pytest.fixture(autouse=True)
def fixed_working_date(monkeypatch):
    from app.services import work_metrics

    monkeypatch.setattr(work_metrics, "utc_now", lambda: datetime(2026, 1, 5, 12, tzinfo=timezone.utc))


async def preview_and_apply(db_session_factory, iteration_id):
    async def isolated_db(request: Request):
        async with db_session_factory() as db:
            mode = "preview" if request.url.path.endswith("/preview") else "write"
            async with command_transaction(db, mode=mode):
                yield db

    previous = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = isolated_db
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            preview = await client.post(f"/api/iterations/{iteration_id}/schedule/preview", json={"changes": []})
            assert preview.status_code == 200, preview.text
            body = preview.json()
            apply = await client.post(f"/api/iterations/{iteration_id}/schedule", json={
                "expected_revision": body["input_revision"], "expected_planning_revision": body["input_planning_revision"]})
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)
    return body, apply


def outside_issues(body):
    return [issue for issue in body["schedule_result"]["capacity_issues"] if issue["code"] == "schedule_outside_allocation"]


async def test_preview_names_the_tasks_the_apply_refuses(db_session_factory):
    async with db_session_factory() as db:
        # Five one-day tasks on one row need Jan 5-9; the iteration ends on Jan 7.
        iteration, _, tasks = await make_plan(db, 1, [0] * 5, [], end=date(2026, 1, 7))
        iteration_id, task_ids = iteration.id, [task.id for task in tasks]

    body, apply = await preview_and_apply(db_session_factory, iteration_id)

    assert apply.status_code == 409, apply.text
    refusal = apply.json()["detail"]
    assert refusal["code"] == "schedule_outside_allocation"
    (issue,) = outside_issues(body)
    assert issue["message"] == refusal["message"]
    placed = {task["id"]: task for task in body["tasks"]}
    late = sorted(task_id for task_id in task_ids if placed[task_id]["end_date"] > "2026-01-07")
    assert len(late) == 2 and issue["task_ids"] == late == refusal["capacity_issues"][0]["task_ids"]
    # Neither call committed dates.
    async with db_session_factory() as db:
        rows = (await db.scalars(select(Task).where(Task.id.in_(task_ids)))).all()
        assert all(row.start_date is None and row.end_date is None for row in rows)


async def test_preview_of_a_plan_that_fits_reports_nothing_and_the_apply_succeeds(db_session_factory):
    async with db_session_factory() as db:
        iteration, _, _ = await make_plan(db, 1, [0] * 5, [], end=date(2026, 1, 9))
        iteration_id = iteration.id

    body, apply = await preview_and_apply(db_session_factory, iteration_id)

    assert outside_issues(body) == []
    assert apply.status_code == 200, apply.text
    assert apply.json()["success"] is True
