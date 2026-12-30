"""A PM that sends only the calls the PM role guidance names gets past the two refusals it describes.

Each step below is a route, field or code the guidance spells out; nothing reads server code or the
database to find the next step, except the one place the guidance tells a person to change an allocation.
"""

from datetime import date
from pathlib import Path

import httpx

from app.main import app
from app.models.task import Task, TaskDependency
from app.services.delivery_dependency_service import DeliveryDependencyService
from app.services.task_service import TaskService
from app.schemas.task import TaskCreate
from app.utils.time import utc_now
from tests.test_delivery_scenarios import delivery_store  # noqa: F401 - fixture

PM_GUIDES = Path(__file__).resolve().parents[2] / "agent-skills" / "workchord-pm" / "references"


def _client():
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")


async def _closed_prerequisite_chain(factory, scenario):
    """A closed prerequisite whose acceptance does not match its version, and a task two links behind it."""
    async with factory() as db:
        tasks = TaskService(db)
        project = scenario.projects[0]
        prerequisite = await tasks.create(None, TaskCreate(title="Deliver component", project_id=project))
        middle = await tasks.create(None, TaskCreate(title="Integrate component", project_id=project))
        last = await tasks.create(None, TaskCreate(title="Release component", project_id=project))
        for task in (prerequisite, middle, last):
            task.start_date, task.end_date = date(2026, 2, 2), date(2026, 2, 3)
        db.add(TaskDependency(task_id=last.id, depends_on_id=middle.id))
        prerequisite.status, prerequisite.accepted_at, prerequisite.accepted_version = "closed", utc_now(), prerequisite.version
        await db.commit()
        await DeliveryDependencyService(db).add(middle.id, "task", prerequisite.id, middle.version, "main")
        return prerequisite.id, middle.id, last.id


async def test_a_pm_reopens_the_closed_prerequisite_whose_acceptance_is_stale(delivery_store):
    factory, scenario, _ = delivery_store
    prerequisite, middle, last = await _closed_prerequisite_chain(factory, scenario)
    async with _client() as api:
        # Find the root before acting: the refusal names only the nearest task, the actions read names the root.
        actions = (await api.get(f"/api/tasks/{last}/actions")).json()
        blocker = next(item for action in actions["actions"] if action["action"] == "start_manual"
                       for item in action["blockers"] if item["code"] == "dependencies_incomplete")
        assert blocker["root_blocker"]["task_id"] == middle
        assert blocker["root_blocker"]["code"] == "prerequisite_acceptance_required"

        # Read the delivery dependencies of the root: the edge is held and carries its command.
        (edge,) = (await api.get(f"/api/tasks/{middle}/delivery-dependencies")).json()
        assert edge["ready"] is False and edge["reason"] == "prerequisite_acceptance_required"
        command = edge["hold"]["command"]
        assert command["rest"] == f"POST /api/tasks/{prerequisite}/commands"
        assert command["mcp"] == "agent_apply_task_command"

        # The status route cannot move a closed task.
        refused = await api.put(f"/api/tasks/{prerequisite}/status", json={
            "status": "active", "expected_version": command["payload"]["expected_version"], "reason": "Reopen"})
        assert refused.status_code >= 400

        # Follow hold.command exactly.
        method, path = command["rest"].split(" ", 1)
        reopened = await api.request(method, path, json=command["payload"])
        assert reopened.status_code == 200, reopened.text
        assert reopened.json()["status"] == "active"

        # The edge stays held until the work is accepted again; it no longer offers a command.
        (after,) = (await api.get(f"/api/tasks/{middle}/delivery-dependencies")).json()
        assert after["ready"] is False and after["reason"] == "prerequisite_acceptance_required"
        assert "command" not in (after["hold"] or {})
    async with factory() as db:
        task = await db.get(Task, prerequisite)
        assert task.accepted_version is None


async def test_a_pm_reads_the_shared_capacity_refusal_for_an_undated_task_and_clears_it(delivery_store, monkeypatch):
    # Run the calculation on the first day of the seeded iterations, as the fixture does for tasks.
    monkeypatch.setattr("app.services.work_metrics.working_today", lambda *_: date(2026, 1, 5))
    factory, scenario, _ = delivery_store
    task_id, iteration = scenario.tasks["nested"], scenario.iterations[0]
    async with _client() as api:
        # The start is refused for missing dates and names what keeps the schedule from being applied.
        task = (await api.get(f"/api/tasks/{task_id}")).json()
        assert not task["start_date"]
        refused = await api.put(f"/api/tasks/{task_id}/status", json={
            "status": "active", "expected_version": task["version"], "reason": "Start"})
        assert refused.status_code >= 400
        assert "Applying the schedule on Plan is refused now" in str(refused.json())

        # Auto-Schedule answers 409 with every capacity issue, naming the profile, days and iterations.
        schedule = await api.post(f"/api/iterations/{iteration}/schedule")
        assert schedule.status_code == 409
        detail = schedule.json()["detail"]
        assert detail["code"] == "shared_capacity_overallocated"
        issue = next(item for item in detail["capacity_issues"] if item["code"] == "shared_capacity_overallocated")
        assert {"profile_id", "profile_name", "dates", "date_ranges", "iterations"} <= set(issue)
        assert {row["iteration_id"] for row in issue["iterations"]} == set(scenario.iterations)

        # Reduce the allocation in one of the iterations it names, then run Auto-Schedule again.
        reduced = await api.put(f"/api/team-members/{scenario.capacity_rows[1]}", json={"availability_percent": 0})
        assert reduced.status_code == 200, reduced.text
        async with factory() as db:
            # The seeded work already fills the first days; leave room so only the shared allocation was in the way.
            for key in ("planned", "active", "resolved", "closed_urgent", "closed_low"):
                row = await db.get(Task, scenario.tasks[key])
                row.effort_days, row.effort_hours = 0.1, 0.8
            await db.commit()
        again = await api.post(f"/api/iterations/{iteration}/schedule")
        assert again.status_code == 200, again.text
        dated = (await api.get(f"/api/tasks/{task_id}")).json()
        assert dated["start_date"] and dated["end_date"]
        started = await api.put(f"/api/tasks/{task_id}/status", json={
            "status": "active", "expected_version": dated["version"], "reason": "Start"})
        assert started.status_code == 200, started.text


async def test_the_guidance_states_the_walked_steps_in_the_roles_that_own_them():
    scheduling = (PM_GUIDES / "assignment-scheduling-and-delivery-control.md").read_text(encoding="utf-8")
    recovery = (PM_GUIDES / "verification-rework-and-recovery.md").read_text(encoding="utf-8")
    capacity = (PM_GUIDES / "team-capacity-and-calendar.md").read_text(encoding="utf-8")
    for step in ("root_blocker", "dependencies_incomplete", "shared_capacity_overallocated", "capacity_issues",
                 "date_ranges", "hidden_iteration_count", "POST /api/iterations/{iteration_id}/tasks/batch-update",
                 "POST /api/iterations/{iteration_id}/schedule", "start_manual"):
        assert step in scheduling, step
    for step in ("hold.command", "POST /api/tasks/{task_id}/commands", "agent_apply_task_command", "work:execute",
                 "PUT /api/tasks/{task_id}/status", "POST /api/tasks/{task_id}/external-links/github",
                 "agent_run_github_catch_up", "completed, successful CI run"):
        assert step in recovery, step
    assert "shared_capacity_overallocated" in capacity
