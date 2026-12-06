"""Agent rows plan by supplier quota and a target per model; people, hybrid and other rows plan by days."""

import json
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import httpx
import pytest
import pytest_asyncio
from fastapi import Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.commands import PlanningConflict, command_transaction
from app.database import Base, get_db
from app.main import app
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry
from app.models.calendar import Calendar
from app.models.iteration import Iteration
from app.models.supplier_quota import (
    IterationModelTarget,
    SupplierAccount,
    SupplierModelSetting,
    SupplierQuotaWindow,
    SupplierQuotaWindowState,
)
from app.models.task import Task
from app.models.team_member import TeamMember, TeamMemberProfile
from app.services import quota_planning, work_metrics
from app.services.agent_service import hash_api_key
from app.services.capacity_service import CapacityService
from app.services.iteration_service import IterationService
from app.services.language_service import supplier_quota_issue_text
from app.services.plan_checkpoints import plan_checkpoints
from app.services.scheduler_service import SchedulerService
from app.services.team_service import TeamService

# Worked example A2: planned on Monday 2026-12-07 at 12:00 UTC with the weekly window 46% used.
NOW = datetime(2026, 12, 7, 12, tzinfo=UTC)
RESETS = datetime(2026, 12, 10, 18, tzinfo=UTC)
WORKER_SCOPES = json.dumps(["tasks:read", "work:execute"])
MODELS = {"opus": ("anthropic.claude-opus-test.high", "2.0", "60"),
          "sonnet": ("anthropic.claude-sonnet-test.high", "1.0", "30"),
          "haiku": ("anthropic.claude-haiku-test.medium", "0.1", "10")}


@pytest.fixture(autouse=True)
def clock(monkeypatch):
    monkeypatch.setattr(quota_planning, "utc_now", lambda: NOW)
    monkeypatch.setattr(work_metrics, "utc_now", lambda: NOW)


@pytest_asyncio.fixture(params=[pytest.param("sqlite", marks=pytest.mark.sqlite),
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.allow_network])])
async def factory(request, sqlite_engine):
    engine = sqlite_engine
    if request.param == "postgresql":
        engine = create_async_engine(request.getfixturevalue("postgres_database").url)
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
    yield async_sessionmaker(engine, expire_on_commit=False)
    if engine is not sqlite_engine:
        await engine.dispose()


def _calendar() -> Calendar:
    return Calendar(name="Working week", year=2026, nominal_day_hours=8, holidays=[], short_days=[],
                    weekend_days=[5, 6])


def _iteration(name: str, start: date, end: date, calendar: Calendar) -> Iteration:
    return Iteration(name=name, start_date=start, end_date=end, calendar=calendar)


def _row(iteration: Iteration, profile: TeamMemberProfile, name: str, percent: int = 100) -> TeamMember:
    return TeamMember(name=name, position="Agent", iteration=iteration, profile=profile, availability_percent=percent,
                      operational_utilization=20, professionalism_coefficient=1)


def _work(member: TeamMember, title: str, hours: float, **fields) -> Task:
    values = dict(title=title, status="planned", priority=3, effort_hours=hours, nominal_day_hours=8,
                  iteration=member.iteration, assignee=member)
    values.update(fields)
    return Task(**values)


async def _account(db, *, used: str | None = "46") -> SupplierAccount:
    account = SupplierAccount(key="anthropic-claude-code-subscription", name="Claude subscription",
                              provider="anthropic", harness="claude-code", kind="subscription",
                              quota_unit="percent", created_by="auto", revision=1)
    db.add(account)
    await db.flush()
    window = SupplierQuotaWindow(account_id=account.id, key="weekly", applies_to=[], quota_limit=Decimal(100),
                                 revision=1)
    db.add(window)
    await db.flush()
    if used is not None:
        db.add(SupplierQuotaWindowState(window_id=window.id, starts_at=RESETS - timedelta(days=7), resets_at=RESETS,
                                        used=Decimal(used), estimated=Decimal(0), reserved=Decimal(0),
                                        last_source="measured", last_observed_at=NOW, revision=1))
    await db.flush()
    return account


async def _agent(db, name: str, catalog_key: str, account: SupplierAccount | None,
                 weight: str | None) -> tuple[TeamMemberProfile, AgentModelCatalogEntry]:
    """An agent profile whose dispatchable actor draws on ``account`` with ``catalog_key`` as its default model."""
    entry = await db.scalar(select(AgentModelCatalogEntry).where(AgentModelCatalogEntry.key == catalog_key))
    if entry is None:
        entry = AgentModelCatalogEntry(key=catalog_key, provider="anthropic", publisher_key="anthropic",
                                       configured_model_alias=f"{name}-alias", reasoning_tier=2, effort="high",
                                       context_tier="large", modality_tags=["text"], cost_tier="medium",
                                       latency_tier="balanced")
        db.add(entry)
    profile = TeamMemberProfile(display_name=f"{name} profile", profile_kind="agent")
    actor = AgentActor(name=name, display_name=name.title(), role="worker",
                       api_key_hash=hash_api_key(f"{name}-secret-key"), scopes=WORKER_SCOPES, profile=profile,
                       supplier_account_id=account.id if account is not None else None)
    db.add_all([profile, actor])
    await db.flush()
    db.add(AgentModelBinding(actor_id=actor.id, model_catalog_id=entry.id, is_default=True))
    if account is not None and weight is not None:
        existing = await db.scalar(select(SupplierModelSetting).where(
            SupplierModelSetting.account_id == account.id, SupplierModelSetting.catalog_entry_id == entry.id))
        if existing is None:
            db.add(SupplierModelSetting(account_id=account.id, catalog_entry_id=entry.id,
                                        weight_per_hour=Decimal(weight), weight_source="person",
                                        person_weight=Decimal(weight), sample_count=0, revision=1))
    await db.flush()
    return profile, entry


async def _a2(db, *, opus_hours=(40,), targets=True, opus_percent=100):
    """Worked example A2: Opus 40 h, Sonnet 30 h and Haiku 20 h on a 10-working-day iteration."""
    account = await _account(db)
    iteration = _iteration("A2", date(2026, 12, 7), date(2026, 12, 18), _calendar())
    db.add(iteration)
    rows, entries = {}, {}
    for model, (key, weight, target) in MODELS.items():
        profile, entry = await _agent(db, model, key, account, weight)
        rows[model] = _row(iteration, profile, f"{model.title()} agent", opus_percent if model == "opus" else 100)
        entries[model] = entry
        db.add(rows[model])
        await db.flush()
        if targets:
            db.add(IterationModelTarget(iteration_id=iteration.id, account_id=account.id, catalog_entry_id=entry.id,
                                        target_utilization_percent=Decimal(target), revision=1))
    hours = {"opus": list(opus_hours), "sonnet": [30], "haiku": [20]}
    for model, values in hours.items():
        for index, value in enumerate(values):
            db.add(_work(rows[model], f"{model} work {index}", value))
    await db.commit()
    return iteration, account, rows, entries


async def _issues(db, iteration_id):
    iteration = await IterationService(db).get_by_id(iteration_id, refresh=True)
    members = list(await TeamService(db).get_by_iteration(iteration_id))
    service = CapacityService(db)
    issues = await service.schedule_issues(iteration, members)
    return issues, service.quota_plan


def _by_model(plan):
    return {item["catalog_key"].split(".")[1].split("-")[1]: item for item in plan.utilization}


async def test_worked_example_a2_plans_each_model_against_its_share_of_the_projected_quota(factory):
    async with factory() as db:
        iteration, account, rows, _ = await _a2(db)
        issues, plan = await _issues(db, iteration.id)

    assert [issue for issue in issues if issue["code"].startswith("supplier_quota")] == []
    assert plan.member_ids == {row.id for row in rows.values()}
    usage = _by_model(plan)
    # 54 left now + the instance from 12-10 18:00 + 30 h of the one from 12-17 18:00 (30/168 × 100).
    projected = Decimal("54") + Decimal("100") + Decimal("100") * 30 / 168
    opus = usage["opus"]
    assert opus["projected_units"] == pytest.approx(projected, abs=Decimal("0.00001"))
    assert (opus["target_percent"], opus["target_source"], opus["utilization_percent"]) == (
        Decimal("60.000000"), "iteration", Decimal("80.000000"))
    assert opus["allotment_units"] == pytest.approx(Decimal("103.114286"), abs=Decimal("0.00001"))
    assert opus["capacity_hours"] == pytest.approx(Decimal("51.557143"), abs=Decimal("0.00001"))
    # The 80% default target utilization caps the fill: 0.8 × 51.6 h = 41.2 h, so 40 h fits (77.6% of the allotment).
    assert opus["available_hours"] == pytest.approx(Decimal("41.245714"), abs=Decimal("0.00001"))
    assert (opus["planned_hours"], opus["planned_units"]) == (Decimal("40.000000"), Decimal("80.000000"))
    assert opus["planned_percent"] == pytest.approx(Decimal("77.58"), abs=Decimal("0.01"))
    sonnet, haiku = usage["sonnet"], usage["haiku"]
    assert sonnet["capacity_hours"] == pytest.approx(Decimal("51.557143"), abs=Decimal("0.00001"))
    assert (sonnet["planned_units"], sonnet["planned_percent"].quantize(Decimal("0.1"))) == (
        Decimal("30.000000"), Decimal("58.2"))
    assert haiku["capacity_hours"] == pytest.approx(Decimal("171.857143"), abs=Decimal("0.0001"))
    assert (haiku["planned_units"], haiku["planned_percent"].quantize(Decimal("0.1"))) == (
        Decimal("2.000000"), Decimal("11.6"))
    # Two rows at 6.4 h/day for 10 days lay out 64 h: the quota (41.2 h) is the tighter limit for Opus.
    assert (opus["pace_hours"], opus["limited_by"]) == (Decimal("64.000000"), "quota")
    assert (haiku["limited_by"], opus["binding_window"], opus["status"]) == ("pace", "weekly", "available")


async def test_planning_beyond_the_target_names_supplier_model_and_quantities(factory):
    async with factory() as db:
        iteration, account, rows, _ = await _a2(db, opus_hours=(40, 5))
        issues, plan = await _issues(db, iteration.id)
        (issue,) = [item for item in issues if item["code"] == "supplier_quota_overcommitted"]
        assert (issue["account_key"], issue["account_name"], issue["catalog_key"]) == (
            account.key, "Claude subscription", MODELS["opus"][0])
        assert (issue["planned_hours"], issue["available_hours"]) == (45.0, pytest.approx(41.2457, abs=1e-4))
        assert (issue["planned_units"], issue["available_units"]) == (90.0, pytest.approx(82.4914, abs=1e-4))
        assert issue["quota_unit"] == "percent" and "Claude subscription" in issue["message"]
        assert "45 h planned" in issue["message"]
        assert "Claude subscription" in supplier_quota_issue_text(issue, "ru")
        # An over-commitment refuses a schedule commitment, like any shared-capacity conflict.
        with pytest.raises(PlanningConflict) as refused:
            await SchedulerService(db).schedule_iteration(iteration.id, commit_baseline=True)
        assert refused.value.code == "supplier_quota_overcommitted"


async def test_quota_rows_ignore_availability_and_the_shared_profile_day_rule(factory):
    """Within the target the plan commits although another open iteration books the same profile on the same days."""
    async with factory() as db:
        iteration, account, rows, _ = await _a2(db, opus_percent=0)
        other = _iteration("Overlapping", date(2026, 12, 7), date(2026, 12, 18), iteration.calendar)
        opus_profile = await db.get(TeamMemberProfile, rows["opus"].profile_id)
        db.add(_row(other, opus_profile, "Opus agent elsewhere", 100))
        await db.commit()

        result = await SchedulerService(db).schedule_iteration(iteration.id, commit_baseline=True)
        assert result.success
        assert {issue["code"] for issue in result.capacity_issues} == set()
        # The 0% row is laid out at its pace (8 h × 0.8 = 6.4 h/day): 40 h take 7 working days.
        tasks = {task.title: task for task in (await db.scalars(select(Task).where(
            Task.iteration_id == iteration.id))).all()}
        opus = tasks["opus work 0"]
        assert (opus.start_date, opus.end_date) == (date(2026, 12, 7), date(2026, 12, 15))
        assert opus.baseline_start_date == date(2026, 12, 7)
        assert {item.catalog_key for item in result.quota_utilization} == {key for key, _, _ in MODELS.values()}


async def test_two_iterations_that_together_exceed_the_supplier_quota_are_both_told(factory):
    async with factory() as db:
        account = await _account(db)
        calendar = _calendar()
        first = _iteration("First", date(2026, 12, 7), date(2026, 12, 10), calendar)
        second = _iteration("Second", date(2026, 12, 7), date(2026, 12, 10), calendar)
        first_profile, _ = await _agent(db, "opus-a", MODELS["opus"][0], account, "2.0")
        second_profile, _ = await _agent(db, "opus-b", MODELS["opus"][0], account, "2.0")
        first_row, second_row = _row(first, first_profile, "Opus A"), _row(second, second_profile, "Opus B")
        # Each plans 15 h × 2 %/h = 30%, within its own 80% of what is left (23 h); together 60% > 54% left.
        db.add_all([first_row, second_row, _work(first_row, "First work", 15), _work(second_row, "Second work", 15)])
        await db.commit()

        for own, other in ((first, second), (second, first)):
            issues, plan = await _issues(db, own.id)
            assert [item["code"] for item in issues] == ["supplier_quota_shared_overcommit"]
            (issue,) = issues
            assert (issue["account_key"], issue["window_key"], issue["current_instance"]) == (
                account.key, "weekly", True)
            assert (issue["planned_units"], issue["available_units"]) == (60.0, 54.0)
            assert {(row["name"], row["is_current"]) for row in issue["iterations"]} == {
                (own.name, True), (other.name, False)}
            assert "First" in issue["message"] and "Second" in issue["message"]
            assert plan.utilization[0]["planned_hours"] == Decimal("15.000000")

        # Within the quota together, neither is told.
        second_task = await db.scalar(select(Task).where(Task.title == "Second work"))
        second_task.effort_hours = 10
        await db.commit()
        assert (await _issues(db, first.id))[0] == []


async def test_drift_names_the_tasks_at_risk_when_less_is_left_than_planned(factory):
    async with factory() as db:
        account = await _account(db, used="90")
        iteration = _iteration("Drifting", date(2026, 12, 7), date(2026, 12, 18), _calendar())
        profile, _ = await _agent(db, "opus", MODELS["opus"][0], account, "2.0")
        row = _row(iteration, profile, "Opus agent")
        db.add(row)
        await db.flush()
        db.add_all([
            _work(row, "First", 2, start_date=date(2026, 12, 7), end_date=date(2026, 12, 7)),
            _work(row, "Second", 4, start_date=date(2026, 12, 8), end_date=date(2026, 12, 8)),
            _work(row, "After the reset", 1, start_date=date(2026, 12, 11), end_date=date(2026, 12, 14)),
        ])
        await db.commit()
        issues, _ = await _issues(db, iteration.id)
        (drift,) = [issue for issue in issues if issue["code"] == "supplier_quota_drift"]
        # 10% is left until Thursday 18:00; the first task needs 4%, the second 8% more.
        assert (drift["available_units"], drift["planned_units"]) == (10.0, 12.0)
        assert [task["title"] for task in drift["tasks_at_risk"]] == ["Second"]

        # Drift is advisory: the schedule still commits, and readiness reports it on the Capacity checkpoint.
        await SchedulerService(db).schedule_iteration(iteration.id, commit_baseline=True)
        summary = await IterationService(db).get_planning_readiness_summary(iteration.id)
        assert [issue["code"] for issue in summary.supplier_quota_issues] == ["supplier_quota_drift"]
        assert summary.quota_utilization[0].catalog_key == MODELS["opus"][0]
        team = next(item for item in summary.checkpoints if item.id == "team")
        assert "supplier_quota_drift" in team.reason_codes


async def test_unknown_quota_is_reported_without_refusing_the_plan(factory):
    async with factory() as db:
        account = await _account(db, used=None)
        iteration = _iteration("Unmeasured", date(2026, 12, 7), date(2026, 12, 18), _calendar())
        profile, _ = await _agent(db, "opus", MODELS["opus"][0], account, "2.0")
        row = _row(iteration, profile, "Opus agent")
        db.add_all([row, _work(row, "Work", 8)])
        await db.commit()
        issues, plan = await _issues(db, iteration.id)
        assert [(issue["code"], issue["reason"]) for issue in issues] == [
            ("supplier_quota_unknown", "quota_not_measured")]
        assert (plan.utilization[0]["status"], plan.utilization[0]["limited_by"]) == ("unknown", None)
        result = await SchedulerService(db).schedule_iteration(iteration.id, commit_baseline=True)
        assert result.success


async def test_people_hybrid_and_agent_rows_without_quota_plan_by_days(factory):
    async with factory() as db:
        account = await _account(db)
        calendar = _calendar()
        iteration = _iteration("Days", date(2026, 12, 7), date(2026, 12, 18), calendar)
        other = _iteration("Overlapping", date(2026, 12, 7), date(2026, 12, 18), calendar)
        person = TeamMemberProfile(display_name="Person", profile_kind="human")
        hybrid = TeamMemberProfile(display_name="Hybrid", profile_kind="hybrid")
        unlinked, _ = await _agent(db, "unlinked", MODELS["opus"][0], None, None)
        learning, _ = await _agent(db, "learning", "anthropic.claude-learning.high", account, None)
        rows = [_row(iteration, profile, profile.display_name) for profile in (person, hybrid, unlinked, learning)]
        db.add_all([*rows, *(_row(other, profile, f"{profile.display_name} elsewhere")
                             for profile in (person, hybrid, unlinked, learning))])
        await db.flush()
        db.add_all([_work(row, f"Work {index}", 8) for index, row in enumerate(rows)])
        await db.commit()
        issues, plan = await _issues(db, iteration.id)
        assert plan.member_ids == set() and plan.utilization == []
        # Two 100% rows of one profile on the same days: the day rule still applies to every one of them.
        overallocated = {issue["profile_id"] for issue in issues if issue["code"] == "shared_capacity_overallocated"}
        assert overallocated == {row.profile_id for row in rows}
        result = await SchedulerService(db).schedule_iteration(iteration.id)
        assert result.quota_utilization == []
        assert "quota_utilization" not in result.model_dump(mode="json")


async def test_preview_and_apply_agree_and_targets_are_read_and_set_by_route(factory):
    async with factory() as db:
        iteration, account, rows, entries = await _a2(db, targets=False)
        iteration_id = iteration.id

    async def isolated_db(request: Request):
        async with factory() as db:
            async with command_transaction(db, mode="preview" if request.url.path.endswith("/preview") else "write"):
                yield db

    previous = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = isolated_db
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            listing = (await client.get(f"/api/iterations/{iteration_id}/model-targets")).json()
            opus = next(item for item in listing["targets"] if item["catalog_key"] == MODELS["opus"][0])
            # Without a target the model's whole projected quota is its share, filled to 80%.
            assert (opus["target_utilization_percent"], opus["in_use"]) == (None, True)
            assert opus["utilization"]["target_source"] == "default"
            assert Decimal(opus["utilization"]["available_hours"]) == pytest.approx(
                Decimal("68.742857"), abs=Decimal("0.00001"))

            changed = await client.put(f"/api/iterations/{iteration_id}/model-targets/{MODELS['opus'][0]}",
                                       json={"target_utilization_percent": "60"})
            assert changed.status_code == 200, changed.text
            (target,) = changed.json()["targets"]
            assert (Decimal(target["target_utilization_percent"]), target["revision"]) == (Decimal(60), 1)
            assert Decimal(target["utilization"]["available_hours"]) == pytest.approx(
                Decimal("41.245714"), abs=Decimal("0.00001"))
            stale = await client.put(f"/api/iterations/{iteration_id}/model-targets/{MODELS['opus'][0]}",
                                     json={"target_utilization_percent": "50", "expected_revision": 2})
            assert stale.status_code == 409 and stale.json()["detail"]["code"] == "model_target_revision_conflict"
            invalid = await client.put(f"/api/iterations/{iteration_id}/model-targets/{MODELS['opus'][0]}",
                                       json={"target_utilization_percent": "120"})
            assert invalid.status_code == 422
            one = (await client.get(f"/api/iterations/{iteration_id}/model-targets/{MODELS['opus'][0]}")).json()
            assert [item["catalog_key"] for item in one["targets"]] == [MODELS["opus"][0]]
            missing = await client.get(f"/api/iterations/{iteration_id}/model-targets/unknown.model")
            assert missing.status_code == 404

            preview = await client.post(f"/api/iterations/{iteration_id}/schedule/preview", json={"changes": []})
            assert preview.status_code == 200, preview.text
            applied = await client.post(f"/api/iterations/{iteration_id}/schedule",
                                        json={"expected_revision": preview.json()["input_revision"]})
            assert applied.status_code == 200, applied.text
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)
    previewed, scheduled = preview.json()["schedule_result"], applied.json()
    assert previewed["quota_utilization"] == scheduled["quota_utilization"]
    assert previewed["capacity_issues"] == scheduled["capacity_issues"]
    planned = {task["id"]: (task["start_date"], task["end_date"]) for task in preview.json()["tasks"]}
    async with factory() as db:
        saved = {task.id: (task.start_date.isoformat(), task.end_date.isoformat()) for task in (await db.scalars(
            select(Task).where(Task.iteration_id == iteration_id))).all()}
    assert {task_id: planned[task_id] for task_id in saved} == saved


@pytest.mark.parametrize(("available", "held"), [(None, False), (12.5, False), (0, True)])
def test_dispatch_holds_a_quota_row_on_its_supplier_quota_not_on_shared_days(available, held):
    from app.cli.iteration_ci_jobs import Hold
    from app.cli.iteration_dispatch import _capacity

    day = "2026-12-07"
    projection = {
        "profile_id": 5, "timezone": "UTC", "calendar_uncertain": False, "missing_calendar_years": [],
        "has_uncovered_commitments": False,
        "allocations": [{"member_id": 9, "iteration_id": 3, "availability_percent": 0, "operational_utilization": 20,
                         "professionalism_coefficient": 1}],
        # Two iterations book the profile in full on the same day: a day row would be held.
        "days": [{"date": day, "available_hours": 8, "productive_hours": 6.4, "committed_effort_hours": 12.8,
                  "overallocated_hours": 8, "has_unknown_commitment": False}],
        "capacity_basis": "supplier_quota",
        "supplier_quota": {"account_key": "anthropic-claude-code-subscription", "catalog_key": MODELS["opus"][0],
                           "status": "available" if available is not None else "learning",
                           "available_hours": available},
    }

    def read(path):
        if path == "/team-members/9/capacity-adjustments":
            return []
        assert path.startswith("/team-member-profiles/5/capacity")
        return projection

    task = {"assignee": {"id": 9}, "iteration_id": 3}
    if held:
        with pytest.raises(Hold, match="supplier_quota_exhausted"):
            _capacity(read, task, 5, NOW, date(2026, 12, 7))
        return
    result = _capacity(read, task, 5, NOW, date(2026, 12, 7))
    assert (result["capacity_basis"], result["available_hours"]) == ("supplier_quota", available)
    projection["capacity_basis"] = "day"
    with pytest.raises(Hold, match="shared_capacity_overallocated"):
        _capacity(read, task, 5, NOW, date(2026, 12, 7))


def test_quota_findings_are_reported_on_capacity_without_hiding_the_schedule():
    items = plan_checkpoints(team_member_count=2, team_members_no_capacity=0, task_count=3, tasks_without_assignee=0,
                             tasks_without_effort=0, has_schedule=True, risk_count=1,
                             supplier_quota_counts={"supplier_quota_drift": 1})
    team, schedule = items[1], items[4]
    assert (team["state"], team["reason_codes"], team["counts"]) == (
        "warn", ["supplier_quota_drift"], {"supplier_quota_drift": 1})
    assert schedule["state"] == "done"
