"""The guard against tests that let the scheduler plan from the real day."""

from datetime import date

import pytest

from app.services import work_metrics
from app.services.scheduler_service import SchedulerService
from app.utils.time import utc_now
from tests.support.delivery import seed_delivery_scenario
from tests.support.working_day import pin_working_day, refuse_planning_from_the_real_day


async def _schedule_seeded_work(db):
    scenario = await seed_delivery_scenario(db)
    return await SchedulerService(db).schedule_iteration(scenario.iterations[0])


def test_the_guard_covers_a_test_that_does_not_ask_for_it(request):
    assert "planning_day_guard" in request.fixturenames


@pytest.mark.real_working_day
async def test_planning_from_the_real_day_is_refused(db_session, monkeypatch):
    with pytest.raises(pytest.fail.Exception, match="plan from the real day"):
        with refuse_planning_from_the_real_day(monkeypatch):
            await _schedule_seeded_work(db_session)


@pytest.mark.real_working_day
async def test_planning_from_a_pinned_day_is_allowed(db_session, monkeypatch):
    with refuse_planning_from_the_real_day(monkeypatch):
        pin_working_day(monkeypatch, date(2026, 1, 20))
        before = utc_now()
        assert (await _schedule_seeded_work(db_session)).success
    assert work_metrics.working_today() == date(2026, 1, 20)
    # Only the working day is pinned: the clock that leases and sessions read keeps running.
    assert utc_now() >= before


@pytest.mark.real_working_day
async def test_a_replaced_working_day_counts_as_pinned(db_session, monkeypatch):
    with refuse_planning_from_the_real_day(monkeypatch):
        monkeypatch.setattr(work_metrics, "working_today", lambda *_: date(2026, 1, 12))
        assert (await _schedule_seeded_work(db_session)).success


@pytest.mark.real_working_day
async def test_the_recalculation_that_follows_actual_work_is_allowed(db_session, monkeypatch):
    with refuse_planning_from_the_real_day(monkeypatch):
        scenario = await seed_delivery_scenario(db_session)
        await SchedulerService(db_session).schedule_iteration(scenario.iterations[0], follow_date=utc_now().date())


@pytest.mark.real_working_day
def test_reading_the_real_clock_without_planning_is_allowed(monkeypatch):
    with refuse_planning_from_the_real_day(monkeypatch):
        before, today, after = utc_now().date(), work_metrics.working_today(), utc_now().date()
        assert before <= today <= after


@pytest.mark.real_working_day
async def test_a_marked_test_may_plan_from_the_real_day(db_session):
    assert await _schedule_seeded_work(db_session) is not None
