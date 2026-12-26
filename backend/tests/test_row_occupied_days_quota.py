"""Occupied days of rows at 0 %, in every combination of capacity, by hours and by supplier quota."""

import itertools
from datetime import date, timedelta

import pytest
from sqlalchemy import delete, select

from app.models.agent import AgentActor, AgentModelBinding
from app.models.supplier_quota import SupplierAccount, SupplierModelSetting
from app.models.task import Task
from app.models.team_member import TeamMemberCapacityAdjustment, TeamMemberProfile
from app.services.quota_planning import QuotaPlanner
from tests.support.authority import as_authority, http_authority_override  # noqa: F401
from tests.test_agent_dispatchability import _membership, _topology
from tests.test_quota_planning import (  # noqa: F401
    _account, _agent, _calendar, _in_project, _iteration, _row, _work, clock, factory)
from tests.test_row_occupied_days import (
    by_row, counted_statements, figures_of_a_calculation, plan_api, projected, saved)

# Monday to Friday, 7 to 11 December 2026. The quota tests' clock stands on the Monday.
WEEK = [date(2026, 12, 7) + timedelta(days=index) for index in range(5)]


def _adjustment(member, first, last, percent):
    return TeamMemberCapacityAdjustment(
        team_member_id=member.id, start_date=first, end_date=last, availability_percent=percent,
        base_availability_percent=member.availability_percent, reason="Dated", group_token=f"{member.id}-{first}")


def _plan(db, name):
    iteration = _iteration(name, WEEK[0], date(2026, 12, 18), _calendar())
    db.add(iteration)
    return iteration


async def _agent_row(db, iteration, account, name, percent=0, *, kind="agent", weight="0.01"):
    """A row of an agent, with what a task needs to choose the agent's model."""
    profile, _ = await _agent(db, name, f"anthropic.{name}.high", account, weight)
    profile.profile_kind = kind
    actor = await db.scalar(select(AgentActor).where(AgentActor.profile_id == profile.id))
    binding = await db.scalar(select(AgentModelBinding).where(AgentModelBinding.actor_id == actor.id))
    member = _row(iteration, profile, name, percent)
    db.add(member)
    await db.flush()
    choice = {"planned_actor_id": actor.id, "planned_binding_id": binding.id,
              "planned_binding_revision": binding.revision}
    return member, actor, choice


# The adjustments of a row on the week, as first day, last day and percentage.
ADJUSTMENTS = {"none": [], "zero on some": [(1, 2, 0)], "above zero on some": [(1, 2, 60)],
               "above zero on all": [(0, 4, 60)]}


@pytest.mark.parametrize("hours", [4, None], ids=["estimated", "without estimate"])
@pytest.mark.parametrize("adjustment", list(ADJUSTMENTS))
async def test_planned_work_holds_the_days_of_its_dates_on_which_its_row_can_work(factory, adjustment, hours):
    async with factory() as db:
        account = await _account(db, used="1")
        iteration = _plan(db, "Combinations")
        rows = {}
        for index, (own, share, quota) in enumerate(itertools.product((0, 50, 100), (0, 20, 100), (False, True))):
            if quota:
                member, _, _ = await _agent_row(db, iteration, account, f"row{index}", own)
            else:
                member = _row(iteration, TeamMemberProfile(display_name=f"row{index}"), f"row{index}", own)
                db.add(member)
                await db.flush()
            member.operational_utilization = share
            for first, last, percent in ADJUSTMENTS[adjustment]:
                db.add(_adjustment(member, WEEK[first], WEEK[last], percent))
            db.add(_work(member, f"Work {index}", hours, start_date=WEEK[0], end_date=WEEK[-1]))
            rows[member.id] = own, share, quota
        await db.commit()
        async with plan_api(db) as api:
            figures = await figures_of_a_calculation(api, iteration.id)
        dates = {member_id: (start, end) for member_id, start, end in await db.execute(
            select(Task.assignee_id, Task.start_date, Task.end_date))}

    expected, placeable = {}, set()
    for member_id, (own, share, quota) in rows.items():
        # An adjusted percentage, else 100 % for a row that plans by quota, else the row's own percentage.
        percent = dict.fromkeys(WEEK, 100 if quota else own)
        for first, last, value in ADJUSTMENTS[adjustment]:
            percent.update(dict.fromkeys(WEEK[first:last + 1], value))
        start, end = dates[member_id]
        days = sum(start <= day <= end and percent[day] > 0 and share < 100 for day in WEEK)
        expected[member_id] = (1, days, 0 if days else 1)
        if share < 100 and any(percent.values()):
            placeable.add(member_id)
    # With an estimate the scheduler places the task wherever the row can work; every other task keeps the week.
    moved = {member_id for member_id, span in dates.items() if span != (WEEK[0], WEEK[-1])}
    assert moved == (placeable if hours else set())
    assert figures == [expected] * 3


async def test_a_row_at_zero_percent_holds_planned_days_when_it_plans_by_quota_or_is_lent_a_date(factory):
    async with factory() as db:
        account = await _account(db, used="1")
        no_longer_used = SupplierAccount(key="disabled-account", name="Disabled", provider="anthropic",
                                         harness="claude-code", kind="subscription", quota_unit="percent",
                                         created_by="auto", revision=1, state="disabled")
        db.add(no_longer_used)
        iteration = _plan(db, "Rows at zero")
        expected = {}

        async def add(name, hours, figures, *, kind="agent", weight="0.01", supplier=None, chosen=False,
                      lent=False):
            member, actor, choice = await _agent_row(db, iteration, supplier or account, name, kind=kind,
                                                     weight=weight)
            db.add(_work(member, name, hours, start_date=WEEK[0], end_date=WEEK[-1], **(choice if chosen else {})))
            if lent:
                db.add(_adjustment(member, WEEK[2], WEEK[2], 100))
            expected[member.id] = figures
            return member, actor, choice

        # By quota: 16 hours at 6.4 a day take three days, whatever the row's own percentage says.
        await add("default", 16, (1, 3, 0))
        await add("chosen", 16, (1, 3, 0), chosen=True)
        await add("hybrid_chosen", 16, (1, 3, 0), kind="hybrid", chosen=True)
        member, _, _ = await add("adjusted", 16, (1, 3, 0))
        db.add(_adjustment(member, WEEK[1], WEEK[1], 0))
        # Not by quota: the planned task keeps its dates, and holds a day only where one is lent.
        for lent, figures, hours in ((False, (1, 0, 1), 16), (True, (1, 1, 0), None)):
            suffix = "_lent" if lent else ""
            await add("hybrid" + suffix, hours, figures, kind="hybrid", lent=lent)
            await add("no_rate" + suffix, hours, figures, weight=None, lent=lent)
            await add("disabled" + suffix, hours, figures, supplier=no_longer_used, lent=lent)
            _, actor, _ = await add("opted_out" + suffix, hours, figures, lent=lent)
            actor.supplier_account_opt_out = True
            # One open task with a stale choice takes the whole row out of the quota plan.
            member, _, choice = await add("stale" + suffix, hours, (2, figures[1], 0 if lent else 2), lent=lent)
            stale = {**choice, "planned_binding_revision": choice["planned_binding_revision"] + 1}
            db.add(_work(member, "stale choice", hours, start_date=WEEK[0], end_date=WEEK[-1], **stale))
        await db.commit()
        async with plan_api(db) as api:
            figures = await figures_of_a_calculation(api, iteration.id)

    assert figures == [expected] * 3


@pytest.mark.usefixtures("http_authority_override")
async def test_preview_and_chart_agree_for_a_reader_in_another_team(factory):
    async with factory() as db:
        account = await _account(db, used="1")
        iteration = _plan(db, "Teams")
        member, worker, _ = await _agent_row(db, iteration, account, "worker")
        await _agent(db, "reader", "anthropic.reader.high", account, "0.01")
        reader = await db.scalar(select(AgentActor).where(AgentActor.name == "reader"))
        home, other = _topology("home"), _topology("other")
        db.add_all([home, other, _membership(home, worker), _membership(other, reader)])
        db.add(_work(member, "Work", None, start_date=WEEK[0], end_date=WEEK[-1]))
        await db.commit()

        async with plan_api(db) as api:
            person = as_authority(api, "human", local=True)
            agent = as_authority(api, "agent", actor_id=reader.id, local=True,
                                 scopes={"tasks:read", "tasks:write", "planning:read", "planning:write"})
            read_by = {}
            for name, who in (("person", person), ("other team", agent)):
                preview = await projected(who, iteration.id)
                chart = await saved(who, iteration.id)
                read_by[name] = by_row(preview["schedule_result"]["row_days"]), by_row(chart["row_days"])

    # For the agent of the other team the row's agent cannot take the work, so the row does not plan by quota.
    assert read_by == {"person": ({member.id: (1, 5, 0)},) * 2, "other team": ({member.id: (1, 0, 1)},) * 2}


async def test_a_removed_rate_takes_the_days_out_of_the_saved_plan(factory):
    async with factory() as db:
        account = await _account(db, used="1")
        iteration = _plan(db, "Rate")
        member, _, _ = await _agent_row(db, iteration, account, "worker")
        db.add(_work(member, "Kept", None, start_date=WEEK[0], end_date=WEEK[-1]))
        await db.commit()
        async with plan_api(db) as api:
            assert await figures_of_a_calculation(api, iteration.id) == [{member.id: (1, 5, 0)}] * 3
            await db.execute(delete(SupplierModelSetting))
            await db.commit()
            preview = await projected(api, iteration.id)
            chart = await saved(api, iteration.id)

    assert by_row(preview["schedule_result"]["row_days"]) == {member.id: (1, 0, 1)}
    assert by_row(chart["row_days"]) == {member.id: (1, 0, 1)}


@pytest.mark.parametrize("chosen", [False, True], ids=["default models", "chosen models"])
async def test_the_chart_asks_the_database_as_often_for_ten_rows_at_zero_percent_as_for_one(factory, chosen):
    async with factory() as db:
        account = await _account(db, used="1")
        plans = {}
        for count in (1, 10):
            iteration = _plan(db, f"{count} rows")
            rows = [await _agent_row(db, iteration, account, f"of{count}_{index}") for index in range(count)]
            # The same ten tasks in both plans, so that only the number of rows differs.
            for index in range(10):
                member, _, choice = rows[index % count]
                db.add(_work(member, f"Work {index}", 8, **(choice if chosen else {})))
            await db.flush()
            await _in_project(db, iteration, f"Project of {count}")
            plans[count] = iteration.id
        await db.commit()

        asked = {}
        async with plan_api(db) as api:
            await saved(api, plans[1])
            for count, iteration_id in plans.items():
                with counted_statements(db) as statements:
                    chart = await saved(api, iteration_id)
                assert len(chart["row_days"]) == count
                asked[count] = len(statements)

    assert asked[1] == asked[10]


async def test_the_chart_asks_who_plans_by_quota_once_and_for_the_rows_at_zero_percent_alone(factory, monkeypatch):
    asked, asking = [], getattr(QuotaPlanner, "quota_rows", None)

    async def observed(self, iteration, members):
        asked.append(sorted(member.id for member in members))
        return await asking(self, iteration, members)

    monkeypatch.setattr(QuotaPlanner, "quota_rows", observed, raising=False)
    async with factory() as db:
        account = await _account(db, used="1")
        iteration = _plan(db, "Asked")
        rows = [(await _agent_row(db, iteration, account, f"row{index}", percent))[0]
                for index, percent in enumerate((0, 100, 0))]
        await db.commit()
        async with plan_api(db) as api:
            await saved(api, iteration.id)
            assert asked == [[rows[0].id, rows[2].id]]
            rows[0].availability_percent = rows[2].availability_percent = 50
            await db.commit()
            asked.clear()
            await saved(api, iteration.id)
            assert asked == []


async def test_no_row_of_a_closed_iteration_plans_by_quota(factory):
    async with factory() as db:
        account = await _account(db, used="1")
        iteration = _plan(db, "Closed")
        member, _, _ = await _agent_row(db, iteration, account, "worker")
        db.add(_work(member, "Kept", None, start_date=WEEK[0], end_date=WEEK[-1]))
        await db.commit()
        async with plan_api(db) as api:
            open_chart = await saved(api, iteration.id)
            iteration.closed_on = WEEK[-1]
            await db.commit()
            closed_chart = await saved(api, iteration.id)

    assert by_row(open_chart["row_days"]) == {member.id: (1, 5, 0)}
    assert by_row(closed_chart["row_days"]) == {member.id: (1, 0, 1)}
