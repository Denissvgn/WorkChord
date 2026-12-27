"""Agent rows plan by supplier quota and a target per model; people, hybrid and other rows plan by days."""

import json
import re
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import httpx
import pytest
import pytest_asyncio
from fastapi import Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.commands import PlanningConflict, command_transaction
from app.database import get_db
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
from app.authority import Authority
from app.models.project import Project
from app.models.system_settings import SystemSetting
from app.models.supplier_quota import SupplierCostAllocation
from app.models.task import Task
from app.models.team_member import TeamMember, TeamMemberCapacityAdjustment, TeamMemberProfile, Vacation
from app.services import quota_planning, work_metrics
from app.services.agent_service import hash_api_key
from app.services.capacity_service import CapacityService
from app.services.iteration_service import IterationService
from app.services.language_service import supplier_quota_issue_params, supplier_quota_issue_text
from app.services.plan_checkpoints import plan_checkpoints
from app.services.scheduler_service import SchedulerService
from app.services.task_service import TaskService
from app.services.team_service import TeamService
from tests.support.authority import as_authority, http_authority_override  # noqa: F401

# Worked example A2: planned on Monday 2026-12-07 at 12:00 UTC with the weekly window 46% used.
NOW = datetime(2026, 12, 7, 12, tzinfo=UTC)
RESETS = datetime(2026, 12, 10, 18, tzinfo=UTC)
WORKER_SCOPES = json.dumps(["tasks:read", "work:execute"])
MODELS = {"opus": ("anthropic.claude-opus-test.high", "2.0", "60"),
          "sonnet": ("anthropic.claude-sonnet-test.high", "1.0", "30"),
          "haiku": ("anthropic.claude-haiku-test.medium", "0.1", "10")}


def test_plan_quota_advisory_codes_match_server():
    fixture = Path(__file__).with_name("fixtures") / "plan-quota-advisory-codes.json"
    fixture_codes = set(json.loads(fixture.read_text(encoding="utf-8")))
    server_codes = quota_planning.ADVISORY_ISSUE_CODES

    assert server_codes == fixture_codes, (
        f"{fixture.name} differs from the server advisory codes. "
        f"Only on the server: {sorted(server_codes - fixture_codes)}. "
        f"Only in the fixture: {sorted(fixture_codes - server_codes)}."
    )


@pytest.fixture(autouse=True)
def clock(monkeypatch):
    monkeypatch.setattr(quota_planning, "utc_now", lambda: NOW)
    monkeypatch.setattr(work_metrics, "utc_now", lambda: NOW)


@pytest_asyncio.fixture(params=[pytest.param("sqlite", marks=pytest.mark.sqlite),
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.allow_network])])
async def factory(request, sqlite_engine):
    engine = sqlite_engine
    if request.param == "postgresql":
        engine = create_async_engine(request.getfixturevalue("postgres_schema_database").url)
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
        # Each quota percentage names its base: one weekly window of the subscription.
        assert issue["percent_base"] == "weekly_window"
        assert "45 h planned (90% of a weekly window)" in issue["message"]
        assert "41.25 h available (82.49% of a weekly window)" in issue["message"]
        assert (issue["message_key"], issue["params"]["model"], issue["params"]["planned_units"]) == (
            "supplier_quota_overcommitted", MODELS["opus"][0], 90.0)
        russian = supplier_quota_issue_text(issue, "ru")
        assert "Claude subscription" in russian and "90% недельного окна" in russian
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
        # Neither rule refuses the plan. Its first dates start more work before the reset than is left, as readiness says.
        assert [issue["code"] for issue in result.capacity_issues] == ["supplier_quota_drift"]
        (drift,) = (await IterationService(db).get_planning_readiness_summary(iteration.id)).supplier_quota_issues
        assert (drift.code, drift.planned_units, drift.available_units) == ("supplier_quota_drift", 112.0, 54.0)
        # The 0% row is laid out at its pace (8 h × 0.8 = 6.4 h/day): 40 h take 7 working days.
        tasks = {task.title: task for task in (await db.scalars(select(Task).where(
            Task.iteration_id == iteration.id))).all()}
        opus = tasks["opus work 0"]
        assert (opus.start_date, opus.end_date) == (date(2026, 12, 7), date(2026, 12, 15))
        assert opus.baseline_start_date == date(2026, 12, 7)
        assert {item.catalog_key for item in result.quota_utilization} == {key for key, _, _ in MODELS.values()}


async def test_agents_on_one_account_each_hold_their_own_days(factory):
    """The shared limit is the account's; occupied days are each row's and are read for each row alone."""
    async with factory() as db:
        iteration, account, rows, _ = await _a2(db, opus_percent=0)
        result = await SchedulerService(db).schedule_iteration(iteration.id)
        loaded = await IterationService(db).get_by_id(iteration.id, refresh=True)
        members = list(await TeamService(db).get_by_iteration(iteration.id))
        tree = await TaskService(db).get_by_iteration(iteration.id)
        saved = await SchedulerService(db).saved_row_days(loaded, members, tree)

    # 40, 30 and 20 hours at 6.4 hours a day. All three rows start on the same Monday; no day is merged or shared.
    expected = {rows["opus"].id: (1, 7, 0), rows["sonnet"].id: (1, 5, 0), rows["haiku"].id: (1, 4, 0)}
    for figures in (result.row_days, saved):
        assert {row.member_id: (row.task_count, row.occupied_days, row.tasks_without_days)
                for row in figures} == expected
    assert sorted(item.planned_hours for item in result.quota_utilization) == [20, 30, 40]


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
        assert [issue.code for issue in summary.supplier_quota_issues] == ["supplier_quota_drift"]
        assert summary.quota_utilization[0].catalog_key == MODELS["opus"][0]
        team = next(item for item in summary.checkpoints if item.id == "team")
        assert "supplier_quota_drift" in team.reason_codes


async def test_old_subscription_median_cannot_silently_clear_a_planning_warning(factory):
    async with factory() as db:
        account = await _account(db)
        iteration = _iteration("Legacy samples", date(2026, 12, 7), date(2026, 12, 18), _calendar())
        profile, entry = await _agent(db, "opus", MODELS["opus"][0], account, None)
        row = _row(iteration, profile, "Worker")
        stale = SupplierModelSetting(account_id=account.id, catalog_entry_id=entry.id, revision=1,
                                     weight_source="measured", weight_per_hour=Decimal("0.981633"),
                                     measured_weight=Decimal("0.981633"), sample_count=7)
        db.add_all([row, _work(row, "Retained", 8), stale])
        await db.commit()
        issues, plan = await _issues(db, iteration.id)
        assert [(item["code"], item["reason"]) for item in issues] == [("supplier_quota_unknown", "weight_learning")]
        assert plan.utilization[0]["planned_units"] is None and not plan.review_weights
        assert stale.weight_per_hour == Decimal("0.981633") and stale.sample_count == 7
        summary = await IterationService(db).get_planning_readiness_summary(iteration.id)
        assert summary.quota_review is None and summary.checkpoints_done < 6
        assert "supplier_quota_unknown" in next(c for c in summary.checkpoints if c.id == "team").reason_codes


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


async def _in_project(db, iteration: Iteration, name: str) -> Project:
    project = Project(name=name)
    db.add(project)
    await db.flush()
    iteration.project_id = project.id
    for task in (await db.scalars(select(Task).where(Task.iteration_id == iteration.id))).all():
        task.project_id = project.id
    await db.flush()
    return project


async def _put(factory, iteration_id, catalog_key, body, authority=None):
    """PUT a model target; ``authority`` is who the HTTP layer resolves the request to.

    A test that passes ``authority`` needs the ``http_authority_override`` fixture.
    """
    async def isolated_db(request: Request):
        async with factory() as db:
            async with command_transaction(db, mode="write"):
                yield db

    previous = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = isolated_db
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            sender = client if authority is None else as_authority(client, authority)
            return await sender.put(f"/api/iterations/{iteration_id}/model-targets/{catalog_key}", json=body)
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)


@pytest.mark.usefixtures("http_authority_override")
async def test_setting_a_target_needs_planning_write_on_the_project(factory):
    async with factory() as db:
        iteration, account, rows, entries = await _a2(db, targets=False)
        project = await _in_project(db, iteration, "Delivery")
        await db.commit()
        iteration_id, project_id = iteration.id, project.id
    key, body = MODELS["opus"][0], {"target_utilization_percent": "60"}
    refused = [
        Authority(None, "human", projects={project_id: "viewer"}),
        Authority(None, "human", projects={project_id: "editor"}),
        Authority(None, "agent", projects={project_id: "manager"}, scopes=frozenset({"planning:read"})),
    ]
    for authority in refused:
        response = await _put(factory, iteration_id, key, body, authority)
        assert response.status_code == 403, (authority, response.text)
    allowed = [
        Authority(None, "human", projects={project_id: "manager"}),
        Authority(None, "agent", projects={project_id: "manager"},
                  scopes=frozenset({"planning:read", "planning:write"})),
    ]
    for revision, authority in enumerate(allowed, start=1):
        body = {"target_utilization_percent": str(50 + revision)}
        response = await _put(factory, iteration_id, key, body, authority)
        assert response.status_code == 200, (authority, response.text)
        assert response.json()["targets"][0]["revision"] == revision


async def test_target_revisions_only_count_up_and_the_account_must_serve_the_model(factory):
    async with factory() as db:
        iteration, account, rows, entries = await _a2(db, targets=False)
        other = SupplierAccount(key="openai-api-team", name="OpenAI API", provider="openai", kind="api",
                                quota_unit="cost", currency="USD", created_by="person", revision=1)
        db.add(other)
        await db.commit()
        iteration_id, other_id = iteration.id, other.id
    key = MODELS["opus"][0]
    first = await _put(factory, iteration_id, key, {"target_utilization_percent": "60"})
    cleared = await _put(factory, iteration_id, key, {"target_utilization_percent": None, "expected_revision": 1})
    assert cleared.status_code == 200, cleared.text
    (target,) = cleared.json()["targets"]
    assert (target["target_utilization_percent"], target["revision"]) == (None, 2)
    assert target["utilization"]["target_source"] == "default"
    # A stale revision from before the clear cannot match the target set again.
    stale = await _put(factory, iteration_id, key, {"target_utilization_percent": "40", "expected_revision": 1})
    assert stale.status_code == 409 and stale.json()["detail"]["code"] == "model_target_revision_conflict"
    again = await _put(factory, iteration_id, key, {"target_utilization_percent": "40", "expected_revision": 2})
    assert again.json()["targets"][0]["revision"] == 3 and first.json()["targets"][0]["revision"] == 1
    foreign = await _put(factory, iteration_id, key, {"target_utilization_percent": "40", "account_id": other_id})
    assert foreign.status_code == 409
    assert foreign.json()["detail"]["code"] == "supplier_account_not_serving_model"


async def test_a_closed_iteration_takes_no_target(factory):
    async with factory() as db:
        iteration, *_ = await _a2(db, targets=False)
        iteration.closed_on = date(2026, 12, 7)
        await db.commit()
        iteration_id = iteration.id
    response = await _put(factory, iteration_id, MODELS["opus"][0], {"target_utilization_percent": "60"})
    assert response.status_code == 409 and response.json()["detail"]["code"] == "iteration_closed"


async def test_shared_overcommit_counts_iterations_the_reader_cannot_read_without_naming_them(factory):
    async with factory() as db:
        account = await _account(db)
        calendar = _calendar()
        own = _iteration("Readable", date(2026, 12, 7), date(2026, 12, 10), calendar)
        hidden = _iteration("Private", date(2026, 12, 7), date(2026, 12, 10), calendar)
        db.add_all([own, hidden])
        await db.flush()
        readable = await _in_project(db, own, "Readable project")
        await _in_project(db, hidden, "Private project")
        own_profile, _ = await _agent(db, "opus-a", MODELS["opus"][0], account, "2.0")
        hidden_profile, _ = await _agent(db, "opus-b", MODELS["opus"][0], account, "2.0")
        own_row, hidden_row = _row(own, own_profile, "Opus A"), _row(hidden, hidden_profile, "Opus B")
        db.add_all([own_row, hidden_row, _work(own_row, "Own work", 15), _work(hidden_row, "Private work", 15)])
        await db.commit()
        db.info["authority"] = Authority(None, "human", projects={readable.id: "viewer"})
        try:
            issues, _ = await _issues(db, own.id)
        finally:
            db.info.pop("authority", None)
        (issue,) = [item for item in issues if item["code"] == "supplier_quota_shared_overcommit"]
        assert [row["name"] for row in issue["iterations"]] == ["Readable"]
        assert issue["hidden_iteration_count"] == 1
        assert "Private" not in issue["message"] and "1 more" in issue["message"]


async def test_planning_readers_see_hours_and_percentages_never_money(factory):
    async with factory() as db:
        account = SupplierAccount(key="openai-api-team", name="OpenAI API", provider="openai", kind="api",
                                  quota_unit="cost", currency="USD", created_by="person", revision=1)
        db.add(account)
        await db.flush()
        window = SupplierQuotaWindow(account_id=account.id, key="month", applies_to=[], quota_limit=Decimal(500),
                                     revision=1)
        db.add(window)
        await db.flush()
        db.add(SupplierQuotaWindowState(
            window_id=window.id, starts_at=datetime(2026, 12, 1, tzinfo=UTC), resets_at=datetime(2027, 1, 1, tzinfo=UTC),
            used=Decimal(200), estimated=Decimal(0), reserved=Decimal(0), last_source="person", last_observed_at=NOW,
            revision=1))
        iteration = _iteration("API", date(2026, 12, 7), date(2026, 12, 18), _calendar())
        db.add(iteration)
        await db.flush()
        project = await _in_project(db, iteration, "API project")
        profile, _ = await _agent(db, "astra", "openai.gpt-test.high", account, "8")
        actor = await db.scalar(select(AgentActor).where(AgentActor.name == "astra"))
        db.add(SupplierCostAllocation(account_id=account.id, actor_id=actor.id, amount=Decimal(300), currency="USD",
                                      revision=1))
        row = _row(iteration, profile, "Astra agent")
        db.add_all([row, _work(row, "Large work", 100)])
        await db.commit()

        issues, plan = await _issues(db, iteration.id)
        (full,) = plan.utilization
        assert full["projected_units"] is not None and full["weight_per_hour"] == Decimal("8.000000")
        db.info["authority"] = Authority(None, "human", projects={project.id: "viewer"})
        try:
            issues, plan = await _issues(db, iteration.id)
        finally:
            db.info.pop("authority", None)
        (usage,) = plan.utilization
        assert usage["available_hours"] == full["available_hours"] and usage["planned_hours"] == Decimal("100.000000")
        assert all(usage[field] is None for field in (
            "projected_units", "allotment_units", "available_units", "planned_units", "weight_per_hour"))
        overcommitted = [item for item in issues if item["code"] == "supplier_quota_overcommitted"]
        # The model over its target, and the iteration over what the month has left.
        assert {item["catalog_key"] for item in overcommitted} == {"openai.gpt-test.high", None}
        assert all((item["planned_units"], item["available_units"]) == (None, None) for item in overcommitted)
        (issue,) = [item for item in overcommitted if item["catalog_key"] is not None]
        assert issue["planned_hours"] == 100.0 and "800" not in issue["message"]
        assert issue["percent_base"] is None and "%" not in issue["message"]
        # With the money hidden, the iteration's finding still states its quantity against a named base.
        (account_wide,) = [item for item in overcommitted if item["catalog_key"] is None]
        assert account_wide["message_key"] == "supplier_quota_overcommitted_account"
        percent = account_wide["planned_percent"]
        assert percent > 100 and f"{percent:.2f}".rstrip("0").rstrip(".") + "% of what the window has" in (
            account_wide["message"])
        assert "—" not in account_wide["message"]


async def test_a_missing_calendar_year_with_quota_rows_is_reported_without_failing(factory):
    async with factory() as db:
        account = await _account(db)
        iteration = _iteration("Into next year", date(2026, 12, 21), date(2027, 1, 8), _calendar())
        profile, _ = await _agent(db, "opus", MODELS["opus"][0], account, "2.0")
        row = _row(iteration, profile, "Opus agent")
        db.add_all([row, _work(row, "Work", 8)])
        await db.commit()
        result = await SchedulerService(db).schedule_iteration(iteration.id)
        assert not result.success
        assert "calendar_outside_year" in {issue["code"] for issue in result.capacity_issues}
        (usage,) = result.quota_utilization
        assert usage.status == "available" and usage.pace_hours > 0
        with pytest.raises(PlanningConflict) as refused:
            await SchedulerService(db).schedule_iteration(iteration.id, commit_baseline=True)
        assert refused.value.code == "calendar_outside_year"


async def test_pace_follows_dated_adjustments_and_absences_as_the_layout_does(factory):
    async with factory() as db:
        iteration, account, rows, _ = await _a2(db)
        opus = rows["opus"]
        db.add_all([
            Vacation(team_member_id=opus.id, start_date=date(2026, 12, 17), end_date=date(2026, 12, 18)),
            TeamMemberCapacityAdjustment(team_member_id=opus.id, start_date=date(2026, 12, 14),
                                         end_date=date(2026, 12, 16), availability_percent=50,
                                         base_availability_percent=100, reason="Shared with review",
                                         group_token="pace-test"),
        ])
        await db.commit()
        _, plan = await _issues(db, iteration.id)
        usage = _by_model(plan)["opus"]
        # 10 days × 6.4 h, less two absent days and three days at half pace.
        assert usage["pace_hours"] == Decimal("41.600000") and usage["limited_by"] == "quota"
        await SchedulerService(db).schedule_iteration(iteration.id)
        task = await db.scalar(select(Task).where(Task.title == "opus work 0"))
        # 5 × 6.4 + 3 × 3.2 = 41.6 h ≥ 40 h: the layout ends on the last half-pace day.
        assert (task.start_date, task.end_date) == (date(2026, 12, 7), date(2026, 12, 16))


async def _readiness(factory, iteration_id):
    async def isolated_db(request: Request):
        async with factory() as db:
            yield db

    previous = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = isolated_db
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get(f"/api/iterations/{iteration_id}/planning-readiness")
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)
    assert response.status_code == 200, response.text
    return response.json()["supplier_quota_issues"]


async def test_quota_findings_come_from_the_route_in_the_readers_language_with_their_base(factory):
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
        ])
        await db.commit()
        iteration_id = iteration.id
        second = await db.scalar(select(Task.id).where(Task.title == "Second"))

    (english,) = await _readiness(factory, iteration_id)
    assert (english["code"], english["message_key"], english["percent_base"]) == (
        "supplier_quota_drift", "supplier_quota_drift", "weekly_window")
    assert english["params"] == {
        "supplier": "Claude subscription", "quota_unit": "percent", "percent_base": "weekly_window",
        "window": "weekly", "resets_at": RESETS.isoformat(), "planned_units": 12.0, "available_units": 10.0,
        "task_ids": [second]}
    assert english["message"] == (
        "Supplier Claude subscription has less left in its weekly window than the work planned before it resets "
        "on 2026-12-10 18:00 UTC (12% of a weekly window planned, 10% of a weekly window available). "
        f"Tasks at risk: #{second}.")

    async with factory() as db:
        db.add(SystemSetting(key="app.ui_language", category="app", value_json="ru", is_secret=False))
        await db.commit()
    (russian,) = await _readiness(factory, iteration_id)
    assert (russian["message_key"], russian["params"]) == (english["message_key"], english["params"])
    assert russian["message"] == (
        "У поставщика Claude subscription в недельном окне осталось меньше, чем запланировано до сброса "
        "2026-12-10 18:00 UTC (запланировано 12% недельного окна, доступно 10% недельного окна). "
        f"Под риском задачи: #{second}.")


@pytest.mark.parametrize("issue", [
    {"code": "supplier_quota_overcommitted", "account_name": "Claude", "catalog_key": "opus", "quota_unit": "percent",
     "percent_base": "weekly_window", "planned_hours": 45.0, "available_hours": 41.25, "planned_units": 90.0,
     "available_units": 82.5},
    {"code": "supplier_quota_overcommitted", "account_name": "Claude", "catalog_key": None, "quota_unit": "percent",
     "percent_base": "weekly_window", "window_key": "weekly", "instance_resets_at": RESETS.isoformat(),
     "planned_units": 60.0, "available_units": 54.0, "planned_percent": 111.11},
    {"code": "supplier_quota_shared_overcommit", "account_name": "Claude", "quota_unit": "percent",
     "percent_base": "weekly_window", "window_key": "weekly", "instance_resets_at": RESETS.isoformat(),
     "planned_units": 60.0, "available_units": 54.0, "planned_percent": 111.11,
     "iterations": [{"name": "First"}, {"name": "Second"}], "hidden_iteration_count": 1},
    {"code": "supplier_quota_drift", "account_name": "Claude", "quota_unit": "percent",
     "percent_base": "weekly_window", "window_key": "weekly", "instance_resets_at": RESETS.isoformat(),
     "planned_units": 12.0, "available_units": 10.0, "tasks_at_risk": [{"task_id": 7}]},
])
def test_every_quota_percentage_names_its_base_in_both_languages(issue):
    english, russian = supplier_quota_issue_text(issue, "en"), supplier_quota_issue_text(issue, "ru")
    amounts = [value for value in (issue.get("planned_units"), issue.get("available_units")) if value is not None]
    for value in amounts:
        number = f"{value:.2f}".rstrip("0").rstrip(".")
        assert f"{number}% of a weekly window" in english
        assert f"{number}% недельного окна" in russian
    # Every percent sign in the text belongs to a stated base.
    assert english.count("%") == english.count("% of a weekly window") == len(amounts)
    assert russian.count("%") == russian.count("% недельного окна") == len(amounts)
    # The Russian text is Russian apart from the names and keys it quotes.
    words = set(re.findall(r"[A-Za-z]+", russian)) - {"Claude", "opus", "weekly", "First", "Second", "UTC"}
    assert words == set()


def test_planning_readers_get_the_planned_share_of_the_window_in_both_languages():
    issue = {"code": "supplier_quota_shared_overcommit", "account_name": "OpenAI API", "quota_unit": "cost",
             "percent_base": None, "currency": "USD", "window_key": "month",
             "instance_resets_at": "2027-01-01T00:00:00+00:00", "planned_units": None, "available_units": None,
             "planned_percent": 133.333, "iterations": [{"name": "API"}, {"name": "Other"}]}
    assert supplier_quota_issue_text(issue, "en").endswith(
        "in its month window until 2027-01-01 00:00 UTC: 133.33% of what the window has is planned.")
    assert supplier_quota_issue_text(issue, "ru").endswith(
        "в месячном окне до 2027-01-01 00:00 UTC: запланировано 133.33% доступного в окне.")
    # A reader who may see money gets it in the account's currency.
    shown = {**issue, "planned_units": 400.0, "available_units": 300.0}
    assert "400 USD planned, 300 USD available" in supplier_quota_issue_text(shown, "en")


_MONTH_WINDOW = {"quota_unit": "cost", "percent_base": None, "currency": "USD", "window_key": "month", "account_name": "OpenAI API",
                 "instance_resets_at": "2027-01-01T00:00:00+00:00", "planned_units": None, "available_units": None,
                 "planned_percent": 133.333}


@pytest.mark.parametrize("issue", [
    {"code": "supplier_quota_overcommitted", **_MONTH_WINDOW},
    {"code": "supplier_quota_shared_overcommit", **_MONTH_WINDOW, "iterations": [{"name": "API"}, {"name": "Other"}]},
    {"code": "supplier_quota_drift", **_MONTH_WINDOW, "tasks_at_risk": [{"task_id": 7}]},
])
def test_a_month_window_is_worded_in_each_language_and_the_raw_key_stays_in_the_params(issue):
    english, russian = supplier_quota_issue_text(issue, "en"), supplier_quota_issue_text(issue, "ru")
    assert "month window" in english
    assert "в месячном окне" in russian and "month" not in russian
    assert supplier_quota_issue_params(issue)[1]["window"] == "month"


def test_an_unknown_quota_window_key_is_shown_as_the_key_itself():
    issue = {"code": "supplier_quota_drift", **_MONTH_WINDOW, "window_key": "weekly:opus", "tasks_at_risk": [{"task_id": 7}]}
    assert "in its weekly:opus window" in supplier_quota_issue_text(issue, "en")
    assert "в окне «weekly:opus»" in supplier_quota_issue_text(issue, "ru")
    assert supplier_quota_issue_params(issue)[1]["window"] == "weekly:opus"


async def test_exact_choice_accounts_once_across_shared_rows_and_nondefault_models(factory):
    async with factory() as db:
        iteration, account, rows, entries = await _a2(db)
        row = rows["opus"]
        first = await db.scalar(select(AgentActor).where(AgentActor.profile_id == row.profile_id))
        sibling = AgentActor(name="sibling", display_name="Sibling", role="worker", profile_id=row.profile_id,
                             api_key_hash=hash_api_key("sibling-key"), scopes=WORKER_SCOPES,
                             supplier_account_id=account.id, quota_free_local=True)
        db.add(sibling)
        await db.flush()
        nondefault = AgentModelBinding(actor_id=sibling.id, model_catalog_id=entries["sonnet"].id)
        default = AgentModelBinding(actor_id=sibling.id, model_catalog_id=entries["opus"].id, is_default=True)
        db.add_all([nondefault, default])
        await db.flush()
        task = await db.scalar(select(Task).where(Task.assignee_id == row.id))
        task.planned_actor_id = sibling.id
        task.planned_binding_id = nondefault.id
        task.planned_binding_revision = nondefault.revision
        db.add(_work(row, "Same capacity, distinct task", 5, planned_actor_id=sibling.id,
                     planned_binding_id=default.id, planned_binding_revision=default.revision))
        await db.commit()
        _, plan = await _issues(db, iteration.id)
        models = _by_model(plan)
        assert models["sonnet"]["planned_hours"] == 70
        assert models["opus"]["planned_hours"] == 5
        assert models["sonnet"]["team_member_ids"] == sorted([row.id, rows["sonnet"].id])
        assert sum(item["planned_hours"] for item in models.values()) == 95

        # A stale or wrong ownership pair cannot silently become the sibling's default.
        task.planned_actor_id = first.id
        await db.commit()
        _, pending = await _issues(db, iteration.id)
        assert _by_model(pending)["sonnet"]["planned_hours"] == 30
        assert _by_model(pending)["opus"]["planned_hours"] == 5
        assert row.id not in pending.member_ids


async def test_weekly_drift_disposition_is_one_task_and_one_observation(factory, monkeypatch):
    from app.authority import AuthorityError
    from app.schemas.iteration import QuotaReviewDecision
    from app.services import quota_review

    monkeypatch.setattr(quota_review, "utc_now", lambda: NOW)
    async with factory() as db:
        account = await _account(db, used="90")
        iteration = _iteration("Drift review", date(2026, 12, 7), date(2026, 12, 18), _calendar())
        profile, _ = await _agent(db, "opus", MODELS["opus"][0], account, "2.0")
        row = _row(iteration, profile, "Opus agent")
        first = _work(row, "First", 2, start_date=date(2026, 12, 7), end_date=date(2026, 12, 7))
        second = _work(row, "Second", 4, start_date=date(2026, 12, 8), end_date=date(2026, 12, 8))
        from tests.test_agent_definition_gaps import BRIEF
        for task in (first, second):
            task.brief = BRIEF
            task.tags = json.dumps(["agent", "cap:code"])
            task.effort_days = task.effort_hours / 8
        db.add_all([row, first, second])
        await db.commit()
        iid = iteration.id
        db.info["authority"] = Authority(principal_id=None, kind="human", local=True, local_admin=True)
        async def read():
            return await IterationService(db).get_planning_readiness_summary(iid)
        summary = await read()
        assert summary.checkpoints_done == 4, summary.checkpoints
        review = summary.quota_review
        assert review and review.at_risk_task_ids == [second.id] and review.allowed_task_id is None
        different = summary.model_copy(deep=True)
        different.quota_utilization[0].utilization_percent -= 1
        assert quota_review.review_snapshot(different, NOW).digest != quota_review.review_snapshot(summary, NOW).digest
        different.quota_utilization[0].unknown_effort_task_count = 1
        assert quota_review.review_snapshot(different, NOW) is None
        command = QuotaReviewDecision(task_id=first.id, task_version=first.version,
                                      digest=review.digest, decision="allow", reason="Protect the later window")
        at_risk = command.model_copy(update={"task_id": second.id, "task_version": second.version})
        service = quota_review.QuotaReviewService(db)
        with pytest.raises(PlanningConflict):
            await service.record(iid, at_risk)
        db.info["authority"] = Authority(principal_id=None, kind="agent", actor_role="pm", local=True)
        with pytest.raises(AuthorityError):
            await service.record(iid, command)
        db.info["authority"] = Authority(principal_id=None, kind="human", local=True, local_admin=True)
        await service.record(iid, command)
        current = await read()
        assert current.checkpoints_done == 4 and current.quota_review.allowed_task_id == command.task_id
        assert current.quota_review.allowed_task_version == command.task_version
        masked = current.model_copy(deep=True)
        row = masked.quota_utilization[0]
        weights = {(row.account_id, row.catalog_entry_id): row.weight_per_hour}
        row.weight_per_hour = None
        assert await quota_review.current_review(db, masked, weights) == current.quota_review
        assert row.weight_per_hour is None
        assert quota_review.review_snapshot(current, NOW + timedelta(hours=25)) is None
        assert quota_review.review_snapshot(current.model_copy(update={"risk_count": 2}), NOW) is None
        with pytest.raises(PlanningConflict):
            await service.record(iid, command)
        hold = command.model_copy(update={"decision": "hold", "digest": current.quota_review.digest})
        withdrawn = await service.record(iid, hold)
        assert (await read()).quota_review.allowed_task_id is None
        assert withdrawn.digest != command.digest
        await service.record(iid, command.model_copy(update={"digest": withdrawn.digest}))
        before = (await read()).quota_review
        assert before.allowed_task_id == command.task_id
        second = await db.get(Task, at_risk.task_id)
        second.version += 1
        await db.commit()
        changed_scope = (await read()).quota_review
        assert changed_scope.allowed_task_id is None and changed_scope.digest != before.digest
        await service.record(iid, command.model_copy(update={"digest": changed_scope.digest}))
        before = (await read()).quota_review
        assert before.allowed_task_id == command.task_id
        db.info.pop("authority")
        state = await db.scalar(select(SupplierQuotaWindowState))
        state.revision += 1
        await db.commit()
        changed = (await read()).quota_review
        assert changed and changed.digest != before.digest and changed.allowed_task_id is None
        db.info["authority"] = Authority(principal_id=None, kind="human", local=True, local_admin=True)
        active = await db.get(Task, command.task_id)
        active.status = "active"
        active.version += 1
        await db.commit()
        changed = (await read()).quota_review
        with pytest.raises(PlanningConflict, match="idle"):
            await service.record(iid, command.model_copy(update={"digest": changed.digest, "task_version": active.version}))
