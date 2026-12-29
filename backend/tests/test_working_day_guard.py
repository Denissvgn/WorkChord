"""Every test plans from a fixed working day, and no test takes a day from the real clock."""

from contextlib import suppress
from datetime import UTC, date, datetime
from pathlib import Path
from textwrap import dedent

import pytest

from app.commands import command_transaction
from app.models.task import Task
from app.services import work_metrics
from app.services.agent_work_service import AgentWorkService
from app.services.calendar_service import CalendarService
from app.services.scheduler_service import IncrementalScheduler, SchedulerService
from app.utils.time import utc_now
from tests.support.delivery import seed_delivery_scenario
from tests.support.working_day import DEFAULT_WORKING_DAY, pin_working_day, refuse_planning_from_the_real_day
from tests.support.working_day_sources import read_source, read_tests

REFUSED = "plan from the real day"


async def _schedule_seeded_work(db):
    scenario = await seed_delivery_scenario(db)
    return await SchedulerService(db).schedule_iteration(scenario.iterations[0])


async def _start_seeded_work(db):
    scenario = await seed_delivery_scenario(db)
    async with command_transaction(db, mode="apply"):
        active = await db.get(Task, scenario.tasks["active"])
        await AgentWorkService(db)._follow_actual_dates(active, started=True)
    return active


async def _reschedule_seeded_work(db):
    scenario = await seed_delivery_scenario(db)
    scheduler = IncrementalScheduler(SchedulerService(db))
    await scheduler._reschedule_subset(scenario.iterations[0], {scenario.tasks["planned"]})


PLANNERS = [_schedule_seeded_work, _start_seeded_work, _reschedule_seeded_work]


async def _plan_and_be_refused(db, monkeypatch, plan):
    with pytest.raises(pytest.fail.Exception, match=REFUSED):
        with refuse_planning_from_the_real_day(monkeypatch):
            # Past the seeded year the plan itself may fail; the refusal is what is asked for.
            with suppress(Exception):
                await plan(db)


def test_the_guard_covers_a_test_that_does_not_ask_for_it(request):
    assert "planning_day_guard" in request.fixturenames


async def test_a_test_that_sets_no_day_plans_from_the_default_one(db_session):
    before = utc_now()
    active = await _start_seeded_work(db_session)
    assert active.start_date == DEFAULT_WORKING_DAY == work_metrics.working_today()
    # Only the working day is fixed: the clock that leases and sessions read keeps running.
    assert utc_now() >= before


@pytest.mark.parametrize("day", [None, date(2027, 3, 1)])
async def test_a_default_calendar_is_created_for_the_year_of_the_working_day(db_session, monkeypatch, day):
    if day is not None:
        pin_working_day(monkeypatch, day)
    calendar = await CalendarService(db_session).get_or_create_default()
    assert calendar.year == (day or DEFAULT_WORKING_DAY).year


@pytest.mark.parametrize("clock, value", [
    ("working_today", lambda *_: date(2026, 1, 12)),
    ("utc_now", lambda: datetime(2026, 1, 12, 12, tzinfo=UTC)),
])
async def test_started_work_lands_on_the_day_of_a_clock_that_the_test_sets(db_session, monkeypatch, clock, value):
    monkeypatch.setattr(work_metrics, clock, value)
    assert (await _start_seeded_work(db_session)).start_date == date(2026, 1, 12)


@pytest.mark.real_working_day  # proves the refusal, which only a real clock can cause
@pytest.mark.parametrize("plan", PLANNERS)
async def test_planning_from_the_real_day_is_refused(db_session, monkeypatch, plan):
    await _plan_and_be_refused(db_session, monkeypatch, plan)


@pytest.mark.parametrize("plan", PLANNERS)
async def test_planning_after_the_fixed_day_is_undone_is_refused(db_session, monkeypatch, plan):
    monkeypatch.undo()
    await _plan_and_be_refused(db_session, monkeypatch, plan)


async def test_planning_after_the_real_clock_is_put_back_is_refused(db_session, monkeypatch):
    monkeypatch.undo()  # takes this test's own guard away, so that only the one below sees the run
    pin_working_day(monkeypatch, date(2026, 1, 20))
    # real clock: the refusal of a clock that was put back is what is tested
    monkeypatch.setattr(work_metrics, "utc_now", utc_now)
    await _plan_and_be_refused(db_session, monkeypatch, _schedule_seeded_work)


@pytest.mark.real_working_day  # shows that pinning a day is what lifts the refusal
async def test_planning_from_a_pinned_day_is_allowed(db_session, monkeypatch):
    with refuse_planning_from_the_real_day(monkeypatch):
        pin_working_day(monkeypatch, date(2026, 1, 20))
        assert (await _schedule_seeded_work(db_session)).success
    assert work_metrics.working_today() == date(2026, 1, 20)


@pytest.mark.real_working_day  # shows that a test's own working day lifts the refusal
async def test_a_replaced_working_day_counts_as_pinned(db_session, monkeypatch):
    with refuse_planning_from_the_real_day(monkeypatch):
        monkeypatch.setattr(work_metrics, "working_today", lambda *_: date(2026, 1, 12))
        assert (await _schedule_seeded_work(db_session)).success


@pytest.mark.real_working_day  # reads the real working day, which only a marked test gets
def test_reading_the_real_clock_without_planning_is_allowed(monkeypatch):
    with refuse_planning_from_the_real_day(monkeypatch):
        # real clock: a marked test reads the real working day
        before, today, after = utc_now().date(), work_metrics.working_today(), utc_now().date()
        assert before <= today <= after


@pytest.mark.real_working_day  # the marker is what is tested
async def test_a_marked_test_may_plan_from_the_real_day(db_session):
    assert await _schedule_seeded_work(db_session) is not None


def test_no_test_takes_a_day_from_the_real_clock():
    refused, _exempted = read_tests(Path(__file__).resolve().parent)
    assert not refused, "\n".join(str(finding) for finding in refused)


IMPORTS = """\
import time
from datetime import UTC, date, datetime, timedelta
from unittest.mock import patch

import pytest

from app.services import agent_work_service, work_metrics
from app.utils.time import utc_now
"""
FIRST = IMPORTS.count("\n") + 1


def _findings(body):
    return read_source(IMPORTS + dedent(body).lstrip("\n"), "tests/test_example.py")


@pytest.mark.parametrize("body, offset", [
    ("""
     def test_a(task):
         assert task.start_date >= utc_now().date()
     """, 1),
    ("""
     def test_a(monkeypatch):
         pin_working_day(monkeypatch, date.today())
     """, 1),
    ("""
     def test_a():
         return datetime.today(), datetime.now(UTC).year
     """, 1),
    ("""
     def test_a():
         return date.fromtimestamp(time.time())
     """, 1),
    ("""
     def test_a():
         now = utc_now()
         later = now + timedelta(days=3)
         return later.date()
     """, 3),
    ("""
     STARTED = datetime.now(UTC)

     def test_a():
         return STARTED.strftime("%Y-%m-%d")
     """, 3),
    ("""
     def test_a():
         return utc_now().isoformat()[:10]
     """, 1),
    ("""
     def test_a():
         return f"{utc_now():%Y}"
     """, 1),
    ("""
     def _window_end(days, calendar_year):
         return min(utc_now().date() + timedelta(days=days), date(calendar_year, 12, 31))
     """, 1),
    ("""
     def test_a(monkeypatch):
         monkeypatch.setattr(work_metrics, "utc_now", lambda: datetime.now(UTC))
     """, 1),
    ("""
     IMPORTED = datetime.now(UTC)

     def test_a(monkeypatch):
         monkeypatch.setattr(work_metrics, "utc_now", lambda: IMPORTED)
     """, 3),
    ("""
     def test_a(monkeypatch):
         now = utc_now() + timedelta(days=1)
         monkeypatch.setattr(agent_work_service, "utc_now", lambda: now)
     """, 2),
    ("""
     def test_a(monkeypatch):
         monkeypatch.setattr("app.services.work_metrics.utc_now", utc_now)
     """, 1),
    ("""
     def test_a():
         with patch("app.services.work_metrics.working_today", return_value=date.today()):
             pass
     """, 1),
    ("""
     def test_a():
         return work_metrics.working_today("UTC", utc_now())
     """, 1),
    ("""
     TODAY = work_metrics.working_today()
     """, 0),
    ("""
     @pytest.mark.parametrize("day", [work_metrics.working_today()])
     def test_a(day):
         pass
     """, 0),
    ("""
     def helper(day=work_metrics.working_today()):
         return day
     """, 0),
    ("""
     @pytest.fixture(scope="module")
     def day():
         return work_metrics.working_today()
     """, 2),
])
def test_a_day_from_the_real_clock_is_refused_with_its_file_and_line(body, offset):
    refused, exempted = _findings(body)
    assert {(finding.path, finding.line) for finding in refused} == {("tests/test_example.py", FIRST + offset)}
    assert str(refused[0]).startswith(f"tests/test_example.py:{FIRST + offset}: ")
    assert not exempted


@pytest.mark.parametrize("body", [
    """
    NOW = datetime(2026, 7, 22, 12, tzinfo=UTC)

    def test_a(monkeypatch):
        monkeypatch.setattr(work_metrics, "utc_now", lambda: NOW)
        return NOW.date(), work_metrics.working_today(), work_metrics.utc_now().year
    """,
    """
    def test_a(task):
        task.canceled_at = utc_now()
        stamp = utc_now().strftime("%H%M%S")
        return utc_now() + timedelta(seconds=30), stamp, task.start_date.year, time.time()
    """,
    """
    @pytest.fixture
    def day():
        return work_metrics.working_today()
    """,
])
def test_fixed_days_and_real_instants_are_allowed(body):
    assert _findings(body) == ([], [])


@pytest.mark.parametrize("body", [
    """
    def test_a():
        return utc_now().date()  # real clock: the product compares it with the present
    """,
    """
    def test_a():
        # real clock: the product compares it with the present
        return utc_now().date()
    """,
    """
    # real clock: the product compares it with the present
    @pytest.fixture
    def day():
        return utc_now().date()
    """,
])
def test_a_reason_on_the_line_or_the_helper_exempts_it(body):
    refused, exempted = _findings(body)
    assert not refused
    assert [finding.reason for finding in exempted] == ["the product compares it with the present"]


def test_an_exemption_without_a_reason_does_not_count():
    refused, exempted = _findings("""
        def test_a():
            return utc_now().date()  # real clock:
        """)
    assert [finding.line for finding in refused] == [FIRST + 1] and not exempted
