"""Quota drift follows the dates a schedule run proposes, and every read of one plan names the same tasks at risk."""

from collections import defaultdict
from contextlib import asynccontextmanager
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal

import httpx
import pytest
from fastapi import Request
from sqlalchemy import func, select

from app.authority import Authority
from app.commands import command_transaction
from app.database import Base, get_db
from app.main import app
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.supplier_quota import (
    SupplierAccount, SupplierCostAllocation, SupplierQuotaLedgerEntry, SupplierQuotaWindow,
    SupplierQuotaWindowState,
)
from app.models.task import Task, TaskDependency
from app.schemas.agent_planning import AgentPlanningCommandContext, AgentScheduleCommand
from app.schemas.iteration import QuotaReviewDecision
from app.schemas.supplier_quota import SupplierQuotaIssue
from app.services import quota_planning, quota_review, work_metrics
from app.services.agent_planning_service import AgentPlanningService
from app.services.agent_service import hash_api_key
from app.services.iteration_service import IterationService
from app.services.scheduler_service import MissingCalendarYear, SchedulerService
from tests.test_quota_planning import (
    MODELS, _agent, _calendar, _iteration, _row, _work, factory,  # noqa: F401
)
from tests.test_retained_estimate_revalidation import _setup as _retained_setup

# Monday 14 December 2026; the weekly window resets on Saturday 19 December at 08:33 UTC.
NOW = datetime(2026, 12, 14, 15, 55, 45, tzinfo=UTC)
RESET = datetime(2026, 12, 19, 8, 33, tzinfo=UTC)
MONDAY, NEXT_MONDAY = date(2026, 12, 14), date(2026, 12, 21)
DRIFT = "supplier_quota_drift"
OPUS, SONNET = MODELS["opus"][0], MODELS["sonnet"][0]


@pytest.fixture(autouse=True)
def fixed_clock(monkeypatch):
    for module in (quota_planning, work_metrics, quota_review):
        monkeypatch.setattr(module, "utc_now", lambda: NOW)


def _quota(issues):
    """The quota findings of any read in the one shape the readiness contract gives them."""
    rows = [issue if isinstance(issue, dict) else issue.model_dump() for issue in issues]
    return [SupplierQuotaIssue.model_validate(row).model_dump(mode="json")
            for row in rows if row["code"].startswith("supplier_quota")]


def _drift(issues):
    return [issue for issue in issues if issue["code"] == DRIFT]


def _at_risk(issue):
    return {row["title"]: row["start_date"] for row in issue["tasks_at_risk"]}


@asynccontextmanager
async def _http(factory):  # noqa: F811
    async def isolated_db(request: Request):
        async with factory() as db:
            async with command_transaction(db, mode="preview" if request.url.path.endswith("/preview") else "write"):
                yield db

    previous = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = isolated_db
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            yield client
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)


async def _json(call):
    response = await call
    assert response.status_code == 200, response.text
    return response.json()


async def _changes(factory, edits):  # noqa: F811
    """Sandbox edits, by task title, in the shape the preview and the batch update share."""
    async with factory() as db:
        tasks = {task.title: task for task in (await db.scalars(select(Task))).all()}
        return [{"task_id": tasks[title].id, "expected_version": tasks[title].version,
                 "update": {"expected_version": tasks[title].version, **values}} for title, values in edits.items()]


async def _preview(factory, iteration_id, edits=None):  # noqa: F811
    async with _http(factory) as client:
        body = await _json(client.post(f"/api/iterations/{iteration_id}/schedule/preview",
                                       json={"changes": await _changes(factory, edits or {})}))
    return body


async def _readiness(factory, iteration_id):  # noqa: F811
    async with _http(factory) as client:
        return _quota((await _json(client.get(
            f"/api/iterations/{iteration_id}/planning-readiness")))["supplier_quota_issues"])


async def _agent_command(factory, iteration_id, *, apply):  # noqa: F811
    context = AgentPlanningCommandContext(idempotency_key=f"drift-{apply}", rationale="Compare the reads",
                                          correlation_id="drift")
    async with factory() as db:
        planner = await db.scalar(select(AgentActor).where(AgentActor.role == "pm"))
        if planner is None:
            planner = AgentActor(name="drift-planner", display_name="Planner", role="pm",
                                 api_key_hash=hash_api_key("drift-planner"), scopes='["planning:write"]')
            db.add(planner)
            await db.commit()
        service = AgentPlanningService(db)
        preview = (await service.preview_schedule(iteration_id, planner, command=context)).result
        if not apply:
            return _quota(preview.get("capacity_issues", []))
        await db.refresh(planner)
        data = AgentScheduleCommand(expected_input_digest=preview["input_digest"], expected_task_versions={
            row["task_id"]: row["version"] for row in preview["task_states"]})
        return _quota((await service.apply_schedule(iteration_id, planner, data, command=context)).result.get(
            "capacity_issues", []))


async def _every_read(factory, iteration_id, edits=None):  # noqa: F811
    """The quota findings of each way to preview, save and read one plan with the same edits, in this order."""
    reads = {}
    body = await _preview(factory, iteration_id, edits)
    reads["schedule preview"] = _quota(body["schedule_result"]["capacity_issues"])
    if edits:
        async with _http(factory) as client:
            async with factory() as db:
                revision = (await db.get(Iteration, iteration_id)).revision
            saved = await _json(client.post(f"/api/iterations/{iteration_id}/tasks/batch-update", json={
                "tasks": await _changes(factory, edits), "expected_revision": revision}))
        reads["batch update"] = _quota(saved["schedule_result"]["capacity_issues"])
    reads["planner preview"] = await _agent_command(factory, iteration_id, apply=False)
    reads["planner apply"] = await _agent_command(factory, iteration_id, apply=True)
    async with factory() as db:
        revision = (await db.get(Iteration, iteration_id)).revision
    reads["readiness"] = await _readiness(factory, iteration_id)
    async with _http(factory) as client:
        call = client.post(f"/api/iterations/{iteration_id}/schedule", json={"expected_revision": revision})
        refusing = quota_planning.blocking(reads["readiness"])
        if refusing:
            # An over-commitment refuses a commitment: there is no answer of a saved plan to compare.
            refused = await call
            assert (refused.status_code, refused.json()["detail"]["code"]) == (409, refusing[0]["code"])
        else:
            reads["schedule apply"] = _quota((await _json(call))["capacity_issues"])
            reads["readiness"] = await _readiness(factory, iteration_id)
    return reads


async def _agreed(factory, iteration_id, edits=None):  # noqa: F811
    """The one answer that every read gives."""
    reads = await _every_read(factory, iteration_id, edits)
    different = {name: issues for name, issues in reads.items() if issues != reads["readiness"]}
    assert different == {}, reads["readiness"]
    return reads["readiness"]


async def _sum_until(factory, iteration_id, last, weight=1):  # noqa: F811
    """An independent sum: the saved open leaves that start on ``last`` or before."""
    async with factory() as db:
        hours = await db.scalar(select(func.sum(Task.effort_hours)).where(
            Task.iteration_id == iteration_id, Task.is_deferred.is_(False), Task.status == "planned",
            Task.start_date <= last))
    return float(hours or 0) * weight


async def _everything(factory):  # noqa: F811
    async with factory() as db:
        return {table.name: sorted(repr(tuple(row)) for row in (await db.execute(select(table))).all())
                for table in Base.metadata.sorted_tables}


async def _window(db, account, *, used, reset=RESET, key="weekly", applies_to=(), observed=NOW):
    window = SupplierQuotaWindow(account_id=account.id, key=key, applies_to=list(applies_to),
                                 quota_limit=Decimal(100), revision=1)
    db.add(window)
    await db.flush()
    db.add(SupplierQuotaWindowState(window_id=window.id, starts_at=reset - timedelta(days=7), resets_at=reset,
                                    used=Decimal(used), estimated=Decimal(0), reserved=Decimal(0),
                                    last_source="measured", last_observed_at=observed, revision=1))


async def _subscription(db, name, *, used, **window):
    account = SupplierAccount(key=name, name=name, provider="anthropic", harness="claude-code", kind="subscription",
                              quota_unit="percent", created_by="person", revision=1)
    db.add(account)
    await db.flush()
    await _window(db, account, used=used, **window)
    return account


async def _api(db, name, *, limit, used, cycle_day=None, starts=datetime(2026, 12, 1, tzinfo=UTC),
               resets=datetime(2027, 1, 1, tzinfo=UTC)):
    account = SupplierAccount(key=name, name=name, provider="openai", kind="api", quota_unit="cost", currency="USD",
                              billing_cycle_day=cycle_day, created_by="person", revision=1)
    db.add(account)
    await db.flush()
    window = SupplierQuotaWindow(account_id=account.id, key="month", applies_to=[], quota_limit=Decimal(limit),
                                 revision=1)
    db.add(window)
    await db.flush()
    db.add(SupplierQuotaWindowState(window_id=window.id, starts_at=starts, resets_at=resets, used=Decimal(used),
                                    estimated=Decimal(0), reserved=Decimal(0), last_source="person",
                                    last_observed_at=NOW, revision=1))
    return account


async def _plan(db, end=date(2026, 12, 31)):
    iteration = _iteration("Projected", date(2026, 12, 7), end, _calendar())
    project = Project(name="Projected work")
    db.add_all([iteration, project])
    await db.flush()
    iteration.project_id = project.id
    return iteration


async def _lane(db, iteration, name, account, *, key=OPUS, weight="1", hours_a_day=8.0):
    """A row of one agent that lays out ``hours_a_day`` hours of work on each working day."""
    profile, _ = await _agent(db, name, key, account, weight)
    row = _row(iteration, profile, name)
    row.operational_utilization = 100 - hours_a_day / 8 * 100
    db.add(row)
    await db.flush()
    return row


def _dated(row, title, hours, start, **fields):
    return _work(row, title, hours, start_date=start, end_date=start, project_id=row.iteration.project_id, **fields)


MOVED = [f"Moved {index}" for index in range(4)]
REPLACING = [f"Replacing {index}" for index in range(4)]


async def _december(factory):  # noqa: F811
    """67 points are left and 84 are planned before the reset. The figures are of an observed plan, the tasks are not."""
    async with factory() as db:
        account = await _subscription(db, "team-subscription", used="33")
        iteration = await _plan(db)
        iteration.revision = 197
        lanes = [await _lane(db, iteration, f"fast-{index}", account) for index in range(5)]
        slow = [await _lane(db, iteration, f"slow-{index}", account, hours_a_day=1.0) for index in range(4)]
        db.add_all([_dated(row, f"Kept {index}", hours, MONDAY, priority=1)
                    for index, (row, hours) in enumerate(zip(lanes, (16, 16, 16, 13, 3), strict=True))])
        await db.flush()
        # Each slow row does five hours in a week: one task before the reset and one after it.
        for index, row in enumerate(slow):
            db.add(_dated(row, MOVED[index], 5, MONDAY, priority=2))
        await db.flush()
        for index, (row, hours) in enumerate(zip(slow, (5, 5, 5, 4), strict=True)):
            db.add(_dated(row, REPLACING[index], hours, NEXT_MONDAY, priority=3))
        await db.commit()
        return iteration.id


async def test_moved_work_leaves_the_drift_and_backfill_takes_its_place(factory):  # noqa: F811
    iteration_id = await _december(factory)
    (before,) = await _readiness(factory, iteration_id)
    assert (before["planned_units"], before["available_units"], list(_at_risk(before))) == (84.0, 67.0, MOVED)
    assert (before["window_key"], before["instance_resets_at"]) == ("weekly", RESET.isoformat())
    # The saved plan is where the scheduler puts the work.
    unchanged = (await _preview(factory, iteration_id))["schedule_result"]["capacity_issues"]
    assert _quota(unchanged) == [before]

    after_reset = {title: {"min_start_date": "2026-12-20"} for title in MOVED}
    preview = await _preview(factory, iteration_id, after_reset)
    assert preview["input_revision"] == 197
    projected = {task["title"]: task["start_date"] for task in preview["tasks"]}
    assert {projected[title] for title in MOVED} == {NEXT_MONDAY.isoformat()}
    (replaced,) = _quota(preview["schedule_result"]["capacity_issues"])
    assert (replaced["planned_units"], replaced["available_units"]) == (83.0, 67.0)
    assert _at_risk(replaced) == {title: projected[title] for title in REPLACING}
    assert replaced["params"]["task_ids"] == [row["task_id"] for row in replaced["tasks_at_risk"]]
    assert all(f"#{row['task_id']}" in replaced["message"] for row in replaced["tasks_at_risk"])
    assert "83% of a weekly window planned" in replaced["message"]

    # With less backfill 61 points start before the reset and nothing is at risk.
    limited = {**after_reset, "Kept 4": {"min_start_date": "2026-12-20"}, **{title: {"is_deferred": True} for title in REPLACING}}
    cleared = await _preview(factory, iteration_id, limited)
    starts = {task["title"]: date.fromisoformat(task["start_date"]) for task in cleared["tasks"]}
    assert set(starts).isdisjoint(REPLACING)
    async with factory() as db:
        hours = dict((await db.execute(select(Task.title, Task.effort_hours))).tuples().all())
    assert sum(hours[title] for title, start in starts.items() if start < RESET.date()) == 61
    assert _quota(cleared["schedule_result"]["capacity_issues"]) == []

    # None of the previews changed the saved plan, and the work still at risk is the saved one.
    assert await _readiness(factory, iteration_id) == [before]


@pytest.mark.parametrize("case", ["replaced", "cleared"])
async def test_every_read_of_the_same_edits_names_the_same_tasks(factory, case):  # noqa: F811
    iteration_id = await _december(factory)
    edits = {title: {"min_start_date": "2026-12-20"} for title in MOVED}
    if case == "cleared":
        edits.update({"Kept 4": {"min_start_date": "2026-12-20"}, **{title: {"is_deferred": True} for title in REPLACING}})
    issues = await _agreed(factory, iteration_id, edits)
    planned = await _sum_until(factory, iteration_id, RESET.date() - timedelta(days=1))
    if case == "cleared":
        assert (issues, planned) == ([], 61)
        return
    (drift,) = issues
    assert drift["planned_units"] == planned == 83
    async with factory() as db:
        saved = dict((await db.execute(select(Task.title, Task.start_date))).tuples().all())
    assert _at_risk(drift) == {title: saved[title].isoformat() for title in REPLACING}


async def test_work_pulled_before_the_reset_raises_a_drift_the_saved_plan_does_not_have(factory):  # noqa: F811
    async with factory() as db:
        account = await _subscription(db, "team-subscription", used="90")
        iteration = await _plan(db)
        lane = await _lane(db, iteration, "opus", account)
        db.add_all([_dated(lane, "First", 8, NEXT_MONDAY, priority=1), _dated(lane, "Second", 8, NEXT_MONDAY, priority=2)])
        await db.commit()
        iteration_id = iteration.id
    assert await _readiness(factory, iteration_id) == []
    (drift,) = await _agreed(factory, iteration_id)
    assert (drift["planned_units"], drift["available_units"]) == (16.0, 10.0)
    assert _at_risk(drift) == {"Second": "2026-12-15"}


async def test_each_kind_of_task_counts_once_on_the_date_it_has(factory):  # noqa: F811
    async with factory() as db:
        account = await _subscription(db, "team-subscription", used="99.9")
        iteration = await _plan(db)
        other = _iteration("Elsewhere", date(2026, 12, 7), date(2026, 12, 31), iteration.calendar)
        db.add(other)
        lane = await _lane(db, iteration, "opus", account)
        elsewhere = await _lane(db, other, "elsewhere", account)
        waiting = _dated(lane, "Waits for undated work", 1, None)
        undated = _dated(lane, "No estimate", None, None)
        parent = _dated(lane, "Parent", 40, MONDAY)
        unplaced = _dated(lane, "Keeps its dates", 1, MONDAY)
        half_dated = _dated(lane, "Loses its half date", 1, MONDAY)
        half_dated.end_date = None
        blocker = _work(lane, "Never placed", None, project_id=iteration.project_id)
        db.add_all([
            _dated(lane, "Running", 1, date(2026, 12, 8), status="active"),
            _dated(lane, "Pinned", 1, MONDAY, min_start_date=date(2026, 12, 16)),
            _dated(lane, "Moves behind the reset", 1, MONDAY, min_start_date=NEXT_MONDAY),
            _dated(lane, "Finished", 1, MONDAY, status="resolved"),
            _dated(lane, "Accepted", 1, MONDAY, status="closed"),
            _dated(lane, "Postponed", 1, MONDAY, status="postponed"),
            _dated(lane, "Deferred", 1, MONDAY, is_deferred=True),
            _dated(elsewhere, "Other iteration", 1, MONDAY),
            waiting, undated, parent, unplaced, half_dated, blocker,
            _dated(lane, "Child", 1, MONDAY, parent=parent),
        ])
        await db.flush()
        db.add_all([TaskDependency(task_id=waiting.id, depends_on_id=undated.id),
                    *(TaskDependency(task_id=task.id, depends_on_id=blocker.id) for task in (unplaced, half_dated))])
        await db.commit()
        iteration_id = iteration.id
    issues = await _agreed(factory, iteration_id)
    (drift,) = _drift(issues)
    # Work without dates, finished, stopped or left out, the parent and the other iteration are not in it.
    assert _at_risk(drift) == {"Running": "2026-12-08", "Keeps its dates": "2026-12-14", "Child": "2026-12-15",
                               "Pinned": "2026-12-16"}
    assert drift["planned_units"] == 4.0


@pytest.mark.parametrize(("reset", "current"), [
    ("11:59", ["Day before"]),
    # A reset at noon opens the window that holds this day's starts.
    ("12:00", ["Day before"]),
    ("12:01", ["Day before", "Reset day"]),
])
async def test_a_start_on_the_day_of_the_reset_belongs_to_the_window_at_noon(factory, reset, current):  # noqa: F811
    moment = datetime.combine(date(2026, 12, 17), time.fromisoformat(reset), tzinfo=UTC)
    async with factory() as db:
        account = await _subscription(db, "team-subscription", used="93", reset=moment)
        iteration = await _plan(db)
        lane = await _lane(db, iteration, "opus", account)
        # Saved on other days: only the projected ones count.
        db.add_all([_dated(lane, title, 8, NEXT_MONDAY, min_start_date=start, max_end_date=start) for title, start in (
            ("Day before", date(2026, 12, 16)), ("Reset day", date(2026, 12, 17)), ("Day after", date(2026, 12, 18)))])
        await db.commit()
        iteration_id = iteration.id
    (drift,) = _drift(await _agreed(factory, iteration_id))
    assert list(_at_risk(drift)) == current
    assert (drift["planned_units"], drift["instance_resets_at"]) == (8.0 * len(current), moment.isoformat())


async def test_reviewed_remaining_effort_and_not_the_first_estimate_fills_the_window(factory):  # noqa: F811
    async with factory() as db:
        data = await _retained_setup(db, 2)
        iteration_id, rate = data.current.id, Decimal("0.981633")
        # The first estimates are 3 and 4 hours, the reviewed remainder is 1.75 and 3.5.
        state = await db.scalar(select(SupplierQuotaWindowState))
        state.starts_at, state.resets_at, state.last_observed_at = RESET - timedelta(days=7), RESET, NOW
        state.used = Decimal(92)
        for task in data.tasks:
            task.start_date = task.end_date = date(2026, 12, 11)
        backlog, later, first, second = data.future
        backlog.is_deferred = True
        for task in data.future:
            task.start_date = task.end_date = MONDAY
        later.min_start_date = NEXT_MONDAY
        first.effort_hours, first.priority = 2, 1
        second.effort_hours, second.priority = 1, 2
        titles = [second.title]
        await db.commit()
    (drift,) = _drift(await _agreed(factory, iteration_id))
    # Eight points hold the 5.25 reviewed hours and the next two; seven first-estimate hours would leave no room for them.
    assert _at_risk(drift) == {titles[0]: "2026-12-15"}
    assert drift["planned_units"] == pytest.approx(float((Decimal("5.25") + 3) * rate), abs=1e-4)


async def test_overlapping_limits_and_accounts_each_count_their_own_work_once(factory):  # noqa: F811
    midweek = datetime(2026, 12, 16, 18, tzinfo=UTC)
    async with factory() as db:
        shared = await _subscription(db, "shared", used="85")
        # A second limit of the same account holds one model and resets on its own day.
        await _window(db, shared, used="88", reset=midweek, key="weekly-opus", applies_to=[OPUS])
        separate = await _subscription(db, "separate", used="95")
        iteration = await _plan(db)
        opus = await _lane(db, iteration, "opus", shared)
        sonnet = await _lane(db, iteration, "sonnet", shared, key=SONNET, weight="0.5")
        alone = await _lane(db, iteration, "alone", separate)
        db.add_all([_dated(opus, f"Opus {index}", 8, NEXT_MONDAY, priority=index + 1) for index in range(3)])
        db.add_all([_dated(sonnet, "Sonnet", 8, NEXT_MONDAY), _dated(alone, "Alone", 8, NEXT_MONDAY)])
        await db.commit()
        iteration_id = iteration.id
    drifts = {(row["account_key"], row["window_key"]): row for row in _drift(await _agreed(factory, iteration_id))}
    assert {key: (row["planned_units"], row["available_units"], row["instance_resets_at"], list(_at_risk(row)))
            for key, row in drifts.items()} == {
        ("shared", "weekly"): (28.0, 15.0, RESET.isoformat(), ["Opus 1", "Opus 2"]),
        ("shared", "weekly-opus"): (24.0, 12.0, midweek.isoformat(), ["Opus 1", "Opus 2"]),
        ("separate", "weekly"): (8.0, 5.0, RESET.isoformat(), ["Alone"]),
    }


async def test_an_api_budget_has_its_billing_month_and_the_allocation_stays_an_overcommitment(factory):  # noqa: F811
    cycle = datetime(2026, 12, 23, tzinfo=UTC)
    async with factory() as db:
        capped = await _api(db, "capped", limit=1000, used=0)
        monthly = await _api(db, "monthly", limit=100, used=90, cycle_day=23, starts=datetime(2026, 11, 23, tzinfo=UTC),
                             resets=cycle)
        iteration = await _plan(db)
        lanes = {}
        for account, amount in ((capped, 20), (monthly, 100)):
            lanes[account.key] = await _lane(db, iteration, account.key, account, key=f"openai.{account.key}.high",
                                             weight="2")
            actor = await db.scalar(select(AgentActor).where(AgentActor.name == account.key))
            db.add(SupplierCostAllocation(account_id=account.id, actor_id=actor.id, amount=Decimal(amount),
                                          currency="USD", revision=1))
        db.add_all([
            _dated(lanes["capped"], "Over its allocation", 24, MONDAY),
            _dated(lanes["monthly"], "In the month", 4, NEXT_MONDAY, priority=1),
            _dated(lanes["monthly"], "Also in the month", 4, NEXT_MONDAY, priority=2, min_start_date=NEXT_MONDAY),
            _dated(lanes["monthly"], "In the next month", 4, MONDAY, priority=3, min_start_date=date(2026, 12, 23)),
        ])
        await db.commit()
        iteration_id = iteration.id
    issues = await _agreed(factory, iteration_id)
    own = [issue for issue in issues if issue["account_key"] == "capped"]
    # 48 dollars of work against an allocation of 20 and a month of 1000.
    assert [(issue["code"], issue["catalog_key"], issue["planned_units"]) for issue in own] == [
        ("supplier_quota_overcommitted", "openai.capped.high", 48.0)]
    (drift,) = _drift(issues)
    assert (drift["account_key"], drift["window_key"], drift["instance_resets_at"], drift["percent_base"]) == (
        "monthly", "month", cycle.isoformat(), None)
    assert (drift["planned_units"], drift["available_units"], list(_at_risk(drift))) == (
        16.0, 10.0, ["Also in the month"])


async def test_local_and_unmeasured_work_gets_no_window_and_a_choice_counts_on_its_account(factory):  # noqa: F811
    async with factory() as db:
        account = await _subscription(db, "team-subscription", used="95")
        unread = SupplierAccount(key="never-read", name="never-read", provider="anthropic", kind="subscription",
                                 quota_unit="percent", created_by="person", revision=1)
        local_model = AgentModelCatalogEntry(
            key="local.test.medium", provider="local", publisher_key="local", configured_model_alias="local-alias",
            reasoning_tier=1, effort="medium", context_tier="large", modality_tags=["text"], cost_tier="low",
            latency_tier="balanced", local_first=True)
        db.add_all([unread, local_model])
        await db.flush()
        db.add(SupplierQuotaWindow(account_id=unread.id, key="weekly", applies_to=[], quota_limit=Decimal(100),
                                   revision=1))
        iteration = await _plan(db)
        mixed = await _lane(db, iteration, "mixed", account)
        blind = await _lane(db, iteration, "blind", unread, key=SONNET)
        local = await _lane(db, iteration, "local", None, key="local.test.medium", weight=None)
        actor = await db.scalar(select(AgentActor).where(AgentActor.name == "mixed"))
        actor.quota_free_local = True
        paid = await db.scalar(select(AgentModelBinding).where(AgentModelBinding.actor_id == actor.id))
        free = AgentModelBinding(actor_id=actor.id, model_catalog_id=local_model.id)
        db.add(free)
        await db.flush()
        chosen = {name: dict(planned_actor_id=actor.id, planned_binding_id=binding.id,
                             planned_binding_revision=binding.revision) for name, binding in (("paid", paid), ("free", free))}
        db.add_all([
            _dated(mixed, "Free on the mixed agent", 8, NEXT_MONDAY, priority=1, **chosen["free"]),
            _dated(mixed, "Paid on the mixed agent", 8, NEXT_MONDAY, priority=2, **chosen["paid"]),
            _dated(local, "Local agent", 40, NEXT_MONDAY),
            _dated(blind, "No reading", 40, NEXT_MONDAY),
        ])
        await db.commit()
        iteration_id = iteration.id
    issues = await _agreed(factory, iteration_id)
    assert [(issue["code"], issue["account_key"], issue["reason"], issue["window_key"]) for issue in issues] == [
        ("supplier_quota_unknown", "never-read", "quota_not_measured", None),
        (DRIFT, "team-subscription", None, "weekly")]
    assert (issues[1]["planned_units"], list(_at_risk(issues[1]))) == (8.0, ["Paid on the mixed agent"])


@pytest.mark.parametrize(("observed", "reset", "state", "available"), [
    (NOW - timedelta(hours=25), RESET, "expired", 5.0),
    # Nobody read the window since this reset: the full window is an assumption and is named so.
    (NOW - timedelta(days=4), datetime(2026, 12, 12, 8, 33, tzinfo=UTC), "reset", 100.0),
])
async def test_a_drift_says_when_no_valid_reading_stands_behind_it(factory, observed, reset, state, available):  # noqa: F811
    async with factory() as db:
        account = await _subscription(db, "team-subscription", used="95", observed=observed, reset=reset)
        iteration = await _plan(db)
        lane = await _lane(db, iteration, "opus", account, weight="15")
        db.add(_dated(lane, "Large", 8, NEXT_MONDAY))
        await db.commit()
        iteration_id = iteration.id
    (drift,) = _drift(await _agreed(factory, iteration_id))
    assert (drift["available_units"], drift["observation"]["state"], drift["observation_stale"]) == (available, state, True)
    assert drift["observation"]["next_action"] == "report_reading"


async def test_a_run_that_fails_keeps_the_drift_of_the_dates_it_keeps(factory):  # noqa: F811
    async with factory() as db:
        account = await _subscription(db, "team-subscription", used="95")
        iteration = await _plan(db)
        lane = await _lane(db, iteration, "opus", account, weight="0.5")
        # A local agent's forecast reaches a year without a calendar.
        local = await _lane(db, iteration, "local", None, key="local.test.medium", weight=None)
        db.add_all([_dated(lane, "Saved before the reset", 12, MONDAY),
                    _dated(local, "Reaches the next year", 120, NEXT_MONDAY)])
        await db.commit()
        iteration_id = iteration.id
    before = await _readiness(factory, iteration_id)
    (drift,) = _drift(before)
    assert (drift["planned_units"], _at_risk(drift)) == (6.0, {"Saved before the reset": "2026-12-14"})
    body = await _preview(factory, iteration_id)
    assert body["schedule_result"]["success"] is False
    assert _quota(body["schedule_result"]["capacity_issues"]) == before
    async with factory() as db:
        with pytest.raises(MissingCalendarYear):
            await SchedulerService(db).schedule_iteration(iteration_id, commit_baseline=True)
        await db.rollback()
    assert await _readiness(factory, iteration_id) == before


async def test_a_new_commitment_reports_the_drift_of_its_new_dates(factory):  # noqa: F811
    iteration_id = await _december(factory)
    async with factory() as db:
        await SchedulerService(db).schedule_iteration(iteration_id, commit_baseline=True)
    edits = {title: {"min_start_date": "2026-12-20"} for title in MOVED}
    async with _http(factory) as client:
        async with factory() as db:
            revision = (await db.get(Iteration, iteration_id)).revision
        await _json(client.post(f"/api/iterations/{iteration_id}/tasks/batch-update", json={
            "tasks": await _changes(factory, edits), "expected_revision": revision}))
        # Put the saved dates back, so that the new commitment moves them itself.
        async with factory() as db:
            for task in (await db.scalars(select(Task).where(Task.title.in_([*MOVED, *REPLACING])))).all():
                task.start_date = task.end_date = MONDAY if task.title in MOVED else NEXT_MONDAY
            await db.commit()
            revision = (await db.get(Iteration, iteration_id)).revision
        (saved,) = await _readiness(factory, iteration_id)
        assert list(_at_risk(saved)) == MOVED
        answer = await _json(client.post(f"/api/iterations/{iteration_id}/schedule", json={
            "expected_revision": revision, "rebaseline_reason": "Moved behind the weekly reset"}))
    (drift,) = _quota(answer["capacity_issues"])
    assert (drift["planned_units"], list(_at_risk(drift))) == (83.0, REPLACING)
    assert await _readiness(factory, iteration_id) == [drift]
    async with factory() as db:
        committed = (await db.scalars(select(Task).where(Task.title.in_(MOVED)))).all()
        assert {(task.baseline_revision, task.baseline_start_date) for task in committed} == {(2, NEXT_MONDAY)}


@pytest.mark.parametrize("hours, code", [(4, None), (60, "supplier_quota_overcommitted")])
async def test_a_rebaseline_reason_commits_quota_work_again_and_removes_no_quota_finding(factory, hours, code):  # noqa: F811
    async with factory() as db:
        account = await _subscription(db, "team-subscription", used="33")
        iteration = await _plan(db)
        lane = await _lane(db, iteration, "opus", account, weight="5")
        db.add_all([_dated(lane, "Committed", hours, NEXT_MONDAY, priority=5, baseline_revision=1,
                           baseline_start_date=MONDAY, baseline_end_date=MONDAY),
                    _dated(lane, "New", 8, MONDAY, priority=1)])
        await db.commit()
        iteration_id = iteration.id
    async with _http(factory) as client:
        path, body = f"/api/iterations/{iteration_id}/schedule", {"rebaseline_reason": "Moved behind the new work"}
        plain = await _json(client.post(f"{path}/preview", json={}))
        preview = await _json(client.post(f"{path}/preview", json=body))
        apply = await client.post(path, json=body)
    assert preview == plain
    issues = preview["schedule_result"]["capacity_issues"]
    async with factory() as db:
        committed = await db.scalar(select(Task).where(Task.title == "Committed"))
    if code is None:
        assert issues == [] and apply.status_code == 200, apply.text
        assert (committed.baseline_revision, committed.baseline_start_date) == (2, MONDAY + timedelta(days=1))
    else:
        detail = apply.json()["detail"]
        assert (apply.status_code, detail["code"]) == (409, code)
        assert {issue["code"] for issue in detail["capacity_issues"]} == {code}
        assert detail["capacity_issues"] == [issue for issue in issues if issue["code"] == code]
        assert (committed.baseline_revision, committed.baseline_start_date) == (1, MONDAY)


async def test_a_caller_without_amounts_gets_the_projected_drift_masked(factory):  # noqa: F811
    async with factory() as db:
        account = await _api(db, "monthly", limit=100, used=90)
        iteration = await _plan(db)
        lane = await _lane(db, iteration, "astra", account, key="openai.astra.high", weight="2")
        actor = await db.scalar(select(AgentActor).where(AgentActor.name == "astra"))
        db.add(SupplierCostAllocation(account_id=account.id, actor_id=actor.id, amount=Decimal(100), currency="USD",
                                      revision=1))
        db.add_all([_dated(lane, "First", 4, MONDAY, priority=2), _dated(lane, "Second", 4, MONDAY, priority=1)])
        await db.commit()
        iteration_id, project_id = iteration.id, iteration.project_id
    callers = {
        "full": None,
        # Hours and percentages, never money.
        "person": Authority(None, "human", projects={project_id: "manager"}),
        # No supplier quota at all: not even when the reading was taken.
        "restricted": Authority(None, "agent", scopes=frozenset({"planning:write", "tasks:read"}), local=True),
    }
    seen = {}
    for name, authority in callers.items():
        async with factory() as db:
            if authority is not None:
                db.info["authority"] = authority
            async with command_transaction(db, mode="preview"):
                result = await SchedulerService(db).schedule_iteration(iteration_id, commit=False, check_publish=True)
                preview = _drift(_quota(result.capacity_issues))
                readiness = _drift(_quota((await IterationService(db).get_planning_readiness_summary(
                    iteration_id)).supplier_quota_issues))
        assert preview == readiness, name
        (seen[name],) = preview
    # "Second" goes first now, so "First" is at risk on its new date for every caller.
    assert {name: _at_risk(issue) for name, issue in seen.items()} == dict.fromkeys(callers, {"First": "2026-12-15"})
    money = {name: (issue["planned_units"], issue["available_units"], issue["tasks_at_risk"][0]["planned_units"])
             for name, issue in seen.items()}
    assert money == {"full": (16.0, 10.0, 8.0), "person": (None,) * 3, "restricted": (None,) * 3}
    assert "16" not in seen["person"]["message"].split(". ")[0]
    assert (seen["person"]["observation"]["state"], seen["restricted"]["observation"]["state"]) == ("current", "restricted")


async def test_repeated_previews_write_nothing_and_keep_the_operators_decision(factory):  # noqa: F811
    async with factory() as db:
        data = await _retained_setup(db, 2)
        iteration_id = data.current.id
        state = await db.scalar(select(SupplierQuotaWindowState))
        state.starts_at, state.resets_at, state.last_observed_at = RESET - timedelta(days=7), RESET, NOW
        state.used = Decimal(90)
        for task in [*data.tasks, *data.future]:
            task.start_date = task.end_date = MONDAY
        data.future[0].is_deferred = True
        account = await db.scalar(select(SupplierAccount))
        db.add(SupplierQuotaLedgerEntry(account_id=account.id, kind="observation", amount=Decimal(90),
                                        used_after=Decimal(90), source_ref="reading"))
        await db.commit()
        db.info["authority"] = Authority(principal_id=None, kind="human", local=True, local_admin=True)
        review = (await IterationService(db).get_planning_readiness_summary(iteration_id)).quota_review
        allowed = data.tasks[0]
        await quota_review.QuotaReviewService(db).record(iteration_id, QuotaReviewDecision(
            task_id=allowed.id, task_version=allowed.version, digest=review.digest, decision="allow",
            reason="Deliver one unaffected handoff"))
        allowed_id = allowed.id

    async def decision():
        async with factory() as db:
            return (await IterationService(db).get_planning_readiness_summary(iteration_id)).quota_review

    assert (await decision()).allowed_task_id == allowed_id
    before, standing = await _everything(factory), await decision()
    assert len(before["supplier_quota_ledger"]) == 1
    assert any(quota_review.REVIEW in row for row in before["task_events"])
    moved = {task: {"min_start_date": NEXT_MONDAY.isoformat()} for task in ("Planned 1", "Planned 2")}
    answers = defaultdict(list)
    for edits in ({}, moved, {}, moved):
        body = await _preview(factory, iteration_id, edits)
        assert body["schedule_result"]["success"] is True
        answers[len(edits)].append(_quota(body["schedule_result"]["capacity_issues"]))
        await _agent_command(factory, iteration_id, apply=False)
    # The previews did project other dates, and the same edits always give the same answer.
    assert all(first == second for first, second in answers.values()) and answers[0][0] != answers[2][0]
    assert await _everything(factory) == before
    assert await decision() == standing
