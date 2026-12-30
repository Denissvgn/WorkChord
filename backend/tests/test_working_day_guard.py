"""Every test plans from a fixed working day, and no test takes a day from the real clock."""

from contextlib import suppress
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from textwrap import dedent

import pytest

from app.cli import iteration_coordinator, iteration_dispatch
from app.commands import command_transaction
from app.models.task import Task
from app.services import agent_work_service, work_metrics
from app.services.agent_work_service import AgentWorkService
from app.services.calendar_service import CalendarService
from app.services.scheduler_service import IncrementalScheduler, SchedulerService
from app.utils.time import utc_now
from tests.support.delivery import seed_delivery_scenario
from tests.support.working_day import (DEFAULT_WORKING_DAY, _reads_the_real_time, pin_working_day,
                                       refuse_dispatch_by_the_real_time, refuse_planning_from_the_real_day)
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


async def test_a_service_clock_moved_ahead_of_the_running_one_leaves_work_on_the_working_day(db_session, monkeypatch):
    monkeypatch.setattr(agent_work_service, "utc_now", lambda: utc_now() + timedelta(hours=7))
    assert (await _start_seeded_work(db_session)).start_date == DEFAULT_WORKING_DAY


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


SERVED = {"baseline_provenance": "legacy_unknown"}  # as in every task that the application sends


async def _pick_by_the_coordinator(clock, task):
    with suppress(Exception):  # only the clock and the task matter; there is nothing to pick them with
        await iteration_coordinator._candidate(None, clock, None, None, None, task)


async def _pick_by_the_command(clock, task):
    with suppress(Exception):
        iteration_dispatch._capacity(None, task, None, None, None)


PICKERS = [_pick_by_the_coordinator, _pick_by_the_command]


@pytest.mark.parametrize("pick", PICKERS)
async def test_a_dispatch_by_the_real_time_is_refused(monkeypatch, pick):
    monkeypatch.undo()  # takes this test's own guard away, so that only the one below sees the dispatch
    with pytest.raises(pytest.fail.Exception, match="served by the real time"):
        with refuse_dispatch_by_the_real_time(monkeypatch):
            await pick(iteration_coordinator.utcnow, SERVED)


@pytest.mark.parametrize("pick", PICKERS)
async def test_a_dispatch_by_a_fixed_clock_or_of_a_scripted_task_is_allowed(monkeypatch, pick):
    fixed = datetime(2026, 7, 22, 12, tzinfo=UTC)
    with refuse_dispatch_by_the_real_time(monkeypatch):
        await pick(iteration_coordinator.utcnow, {})
        monkeypatch.setattr(agent_work_service, "utc_now", lambda: fixed)
        await pick(lambda: fixed, SERVED)


def test_the_guard_tells_a_clock_of_the_real_time_without_calling_it():
    calls, moved = [], timedelta(hours=7)

    def counting():
        calls.append(True)
        return datetime(2026, 7, 22, 12, len(calls), tzinfo=UTC)

    def held():
        fixed = datetime(2026, 7, 22, 12, tzinfo=UTC)
        return lambda: fixed

    for clock in (counting, held()):
        assert not _reads_the_real_time(clock)
    assert not calls
    # real clock: these clocks are only read by the guard, which never calls them
    for clock in (utc_now, iteration_coordinator.utcnow, lambda: utc_now() + moved, lambda: datetime.now(UTC)):
        assert _reads_the_real_time(clock)


def test_the_guard_watches_every_dispatch():
    assert iteration_coordinator._candidate.__name__ == "checked_coordinate"
    assert iteration_dispatch._capacity.__name__ == "checked_capacity"


def test_no_test_takes_a_day_from_the_real_clock():
    refused, _exempted = read_tests(Path(__file__).resolve().parent)
    assert not refused, "\n".join(str(finding) for finding in refused)


IMPORTS = """\
import time
from datetime import UTC, date, datetime, timedelta
from contextlib import nullcontext
from unittest.mock import patch

import pytest
from sqlalchemy import extract, func, select, text

from app.services import admin_elevation, agent_work_service, work_metrics
from app.utils.time import utc_now
"""
FIRST = IMPORTS.count("\n") + 1


def _findings(body):
    return read_source(IMPORTS + dedent(body).lstrip("\n"), "tests/test_example.py")


# One or more trials for each way that tests/README.md lists, under the same words.
LISTED_WAYS = {
    "`date.today()` and `datetime.today()`, called or passed on": [
        ("""
         def test_a(monkeypatch):
             pin_working_day(monkeypatch, date.today())
         """, 1),
        ("""
         def test_a():
             return datetime.today()
         """, 1),
        ("""
         def test_a():
             today = date.today
             return today()
         """, 1),
    ],
    "`.date()`, `.year`, `.month`, `.day` or a date-only format of the time": [
        ("""
         def test_a(task):
             assert task.start_date >= utc_now().date()
         """, 1),
        ("""
         def test_a():
             return datetime.now(UTC).year
         """, 1),
        ("""
         def test_a():
             return f"{utc_now():%Y}"
         """, 1),
        ("""
         def test_a():
             return format(utc_now(), "%Y-%m-%d"), 1
         """, 1),
        ("""
         def test_a():
             return "{:%d.%m.%Y}".format(utc_now())
         """, 1),
        ("""
         def test_a():
             return time.strftime("%Y-%m-%d")
         """, 1),
        ("""
         def test_a(zone):
             return utc_now().astimezone(zone).date()
         """, 1),
        ("""
         def test_a():
             return utc_now().strftime(format="%Y")
         """, 1),
        ("""
         def test_a():
             return "{d:%Y}".format(d=utc_now())
         """, 1),
    ],
    "`date.fromtimestamp()` and `date.fromordinal()` of the time": [
        ("""
         def test_a():
             return date.fromtimestamp(time.time())
         """, 1),
        ("""
         def test_a():
             return date.fromordinal(719163 + int(time.time()) // 86400)
         """, 1),
        ("""
         def test_a():
             return time.gmtime(time.time()).tm_year
         """, 1),
        ("""
         def test_a():
             return datetime.utcfromtimestamp(time.time()).date()
         """, 1),
        ("""
         def test_a():
             return date.fromordinal(int(time.time()) % 3000 + 738000)
         """, 1),
    ],
    "the time kept in a local or module name, or returned by a helper or fixture of the same file": [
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
         def _window_end(days, calendar_year):
             return min(utc_now().date() + timedelta(days=days), date(calendar_year, 12, 31))
         """, 1),
        ("""
         def test_a():
             clock = utc_now
             return clock().date()
         """, 2),
        ("""
         def test_a():
             now = utc_now()
             now = datetime(2026, 7, 1, tzinfo=UTC)
             now = utc_now()
             return now.date()
         """, 4),
        ("""
         @pytest.fixture
         def now():
             return utc_now()

         def test_a(now):
             return now.date()
         """, 5),
        ("""
         @pytest.fixture
         def later(now):
             yield now + timedelta(days=3)

         @pytest.fixture(name="now")
         def the_time():
             return utc_now()

         def test_a(later):
             return later.year
         """, 9),
        ("""
         def moments():
             yield utc_now()

         def test_a():
             return [moment.date() for moment in moments()]
         """, 4),
        ("""
         def test_a():
             stamps = []
             stamps.append(utc_now())
             return stamps[0].date()
         """, 3),
        ("""
         def test_a():
             seen = dict(start=utc_now())
             return seen.copy()["start"].date()
         """, 2),
        ("""
         def test_a():
             stamps = [utc_now()]
             return stamps.pop().date()
         """, 2),
        ("""
         def test_a():
             return next(iter([utc_now()])).date()
         """, 1),
        ("""
         def test_a():
             stamps = set()
             stamps.add(utc_now())
             return min(stamps).date()
         """, 3),
        ("""
         def test_a():
             stamps = []
             stamps.extend([utc_now()])
             return stamps[0].date()
         """, 3),
    ],
    "a loop, comprehension or `with` target that takes the time": [
        ("""
         def test_a():
             for moment in (utc_now(), utc_now() + timedelta(days=1)):
                 day = moment.date()
         """, 2),
        ("""
         def test_a():
             return [moment.date() for moment in [utc_now() + timedelta(days=n) for n in range(2)]]
         """, 1),
        ("""
         def test_a():
             with nullcontext(utc_now()) as now:
                 return now.date()
         """, 2),
        ("""
         def test_a():
             for _, moment in enumerate(sorted(list([utc_now()]))):
                 return moment.date()
         """, 2),
        ("""
         def test_a(names):
             for _, moment in zip(names, reversed(tuple(set([utc_now()])))):
                 return moment.date()
         """, 2),
        ("""
         def test_a():
             for moment in {"start": utc_now()}.values():
                 return moment.date()
         """, 2),
        ("""
         def test_a():
             seen = {"start": utc_now()}
             for _, moment in seen.items():
                 return moment.date(), seen.get('start')
         """, 3),
    ],
    "`timetuple()`": [
        ("""
         def test_a():
             parts = utc_now().timetuple()
             return date(parts.tm_year, parts.tm_mon, parts.tm_mday)
         """, 1),
    ],
    "`datetime.date(x)` and the other day methods called on the class": [
        ("""
         def test_a():
             return datetime.date(datetime.now(UTC))
         """, 1),
        ("""
         def test_a():
             return datetime.strftime(utc_now(), "%Y-%m-%d")
         """, 1),
        ("""
         def test_a():
             return datetime.isoformat(utc_now())[:10]
         """, 1),
    ],
    "a day cut or split out of a time text, ISO or mixed format": [
        ("""
         def test_a():
             return utc_now().isoformat()[:10]
         """, 1),
        ("""
         def test_a():
             return utc_now().isoformat().split("T")[0]
         """, 1),
        ("""
         def test_a():
             return str(utc_now()).split()[0]
         """, 1),
        ("""
         def test_a():
             return utc_now().strftime("%Y-%m-%dT%H:%M")[:10]
         """, 1),
        ("""
         def test_a():
             return datetime.fromisoformat(utc_now().isoformat()).date()
         """, 1),
        ("""
         def test_a():
             return utc_now().isoformat().replace("+00:00", "Z").partition("T")[0]
         """, 1),
        ("""
         def test_a():
             return str(utc_now()).rsplit(" ", 1)[0]
         """, 1),
        ("""
         def test_a():
             return str(utc_now()).rpartition(" ")[0]
         """, 1),
        ("""
         SHAPE = "%Y-%m-%dT%H"

         def test_a():
             return utc_now().strftime(SHAPE)[:10]
         """, 3),
        ("""
         def test_a():
             return datetime.strptime(utc_now().strftime("%Y-%m-%d %H"), "%Y-%m-%d %H").date()
         """, 1),
        ("""
         def test_a():
             return f"{utc_now()}"[:10]
         """, 1),
        ("""
         def test_a():
             return f"{utc_now():%Y-%m-%dT%H}".split("T")[0]
         """, 1),
        ("""
         def test_a():
             return utc_now().isoformat()[5:10]
         """, 1),
        ("""
         def test_a():
             return utc_now().isoformat()[0:10]
         """, 1),
        ("""
         def test_a():
             return ("%s" % utc_now())[:10]
         """, 1),
        ("""
         def test_a():
             return "{}".format(utc_now())[:10]
         """, 1),
    ],
    "the database's current date, by `func` or in SQL text": [
        ("""
         async def test_a(db):
             return await db.scalar(select(func.current_date()))
         """, 1),
        ("""
         async def test_a(db):
             return await db.scalar(text("select current_date"))
         """, 1),
        ("""
         async def test_a(db):
             return await db.execute(text("SELECT date('now')"))
         """, 1),
        ("""
         async def test_a(db):
             return await db.scalar(select(func.date(func.now())))
         """, 1),
        ("""
         def test_a(connection):
             return connection.execute("select current_date")
         """, 1),
        ("""
         def test_a(connection):
             return connection.exec_driver_sql("select CURRENT_DATE")
         """, 1),
        ("""
         async def test_a(db):
             return await db.scalar(select(func.date("now")))
         """, 1),
        ("""
         async def test_a(db):
             return await db.scalar(select(extract("year", func.now())))
         """, 1),
        ("""
         def test_a(connection):
             return connection.execute(text("select now()::date"))
         """, 1),
        ("""
         def test_a(connection):
             return connection.execute(text("select current_timestamp::date"))
         """, 1),
    ],
    "days counted from a fixed date": [
        ("""
         def test_a():
             return (datetime.now(UTC) - datetime(2026, 1, 1, tzinfo=UTC)).days
         """, 1),
        ("""
         START = datetime(2026, 1, 1, tzinfo=UTC)
         
         def test_a():
             passed = utc_now() - START
             return date(2026, 1, 1) + timedelta(days=passed.days)
         """, 4),
        ("""
         def test_a():
             return date(1970, 1, 1) + timedelta(days=int(time.time() // 86400))
         """, 1),
        ("""
         def test_a():
             return (utc_now() - datetime.fromisoformat("2026-01-01T00:00:00+00:00")).days
         """, 1),
        ("""
         def test_a():
             return int((utc_now() - datetime(2026, 1, 1, tzinfo=UTC)).total_seconds() // 86400)
         """, 1),
        ("""
         def test_a():
             return int(time.time() // 86400)
         """, 1),
        ("""
         def test_a():
             return (utc_now() - datetime(2026, 1, 1, tzinfo=UTC)) // timedelta(days=1)
         """, 1),
        ("""
         def test_a():
             return int(time.time() // (24 * 60 * 60))
         """, 1),
        ("""
         def test_a():
             return datetime(1970, 1, 1) + timedelta(seconds=time.time())
         """, 1),
    ],
    "a working-day or service clock set from the real clock, other than a lease shift": [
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
             monkeypatch.setattr(work_metrics, "utc_now", lambda: utc_now() + timedelta(hours=1))
         """, 1),
        ("""
         def test_a(monkeypatch):
             now = utc_now()
             monkeypatch.setattr(agent_work_service, "utc_now", lambda: now)
         """, 2),
        ("""
         def test_a(monkeypatch):
             monkeypatch.setattr(agent_work_service, "utc_now", lambda: utc_now() + timedelta(days=1))
         """, 1),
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
         def test_a(monkeypatch):
             monkeypatch.setattr(admin_elevation, "utc_now", lambda: utc_now().replace(day=1))
         """, 1),
        ("""
         def test_a():
             now = utc_now()
             with patch("app.services.work_metrics.utc_now", return_value=now):
                 pass
         """, 2),
        ("""
         def test_a(monkeypatch):
             monkeypatch.setattr(admin_elevation, "utc_now", lambda: utc_now() + timedelta(hours=48))
         """, 1),
        ("""
         def test_a(monkeypatch):
             later = utc_now() + timedelta(hours=20)
             monkeypatch.setattr(admin_elevation, "utc_now", lambda: later + timedelta(hours=4))
         """, 2),
        ("""
         def test_a(monkeypatch, span):
             monkeypatch.setattr(admin_elevation, "utc_now", lambda: utc_now() + timedelta(seconds=span))
         """, 1),
    ],
    "a real time read once and handed over as `clock=` by a lambda or a function of the same file": [
        ("""
         def test_a(writer):
             now = utc_now()
             return tick(writer, clock=lambda: now)
         """, 2),
        ("""
         def test_a(writer):
             seen = datetime.now(UTC)
             later = seen + timedelta(minutes=5)
             return tick(writer, clock=lambda: later)
         """, 3),
        ("""
         def test_a(writer):
             now = utc_now()
             clock = lambda: now
             return tick(writer, clock=clock)
         """, 3),
        ("""
         def test_a(writer):
             now = utc_now()
             def clock():
                 return now
             return tick(writer, clock=clock)
         """, 4),
        ("""
         def test_a(writer):
             now = utc_now()
             frozen = lambda: now
             return tick(writer, clock=frozen)
         """, 3),
    ],
    "`working_today()` where it runs before the day is fixed": [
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
    ],
}


@pytest.mark.parametrize("body, offset", [
    pytest.param(body, offset, id=f"{way}-{index}")
    for way, trials in LISTED_WAYS.items() for index, (body, offset) in enumerate(trials)
])
def test_a_day_from_the_real_clock_is_refused_with_its_file_and_line(body, offset):
    refused, exempted = _findings(body)
    assert {(finding.path, finding.line) for finding in refused} == {("tests/test_example.py", FIRST + offset)}
    assert str(refused[0]).startswith(f"tests/test_example.py:{FIRST + offset}: ")
    assert not exempted


def test_the_test_instructions_list_the_ways_that_are_tried():
    readme = (Path(__file__).parent / "README.md").read_text(encoding="utf-8")
    listed = readme.split("The source check covers these ways and no others:\n\n", 1)[1].split("\n\n", 1)[0]
    assert [" ".join(item.split()) for item in listed.removeprefix("- ").split("\n- ")] == list(LISTED_WAYS)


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
    """
    NOW = datetime(2026, 7, 22, 12, tzinfo=UTC)

    def utc_now():
        return NOW

    def test_a():
        return utc_now().date()
    """,
    """
    def test_a():
        now = utc_now()
        now = datetime(2026, 7, 1, tzinfo=UTC)
        return now.date(), now.isoformat()[:10]
    """,
    """
    def test_a(monkeypatch):
        monkeypatch.setattr(agent_work_service, "utc_now", lambda: utc_now() + timedelta(hours=7))
    """,
    """
    def test_a(monkeypatch):
        later = utc_now() + timedelta(minutes=9)
        monkeypatch.setattr(admin_elevation, "utc_now", lambda: later)
        monkeypatch.setattr("app.services.admin_elevation.utc_now", lambda: utc_now().replace(microsecond=0))
    """,
    """
    def test_a():
        stamps = [utc_now(), utc_now()]
        stamp = utc_now().isoformat()
        parts = stamp.split(".")[0], stamp.split(sep=".")[0], stamp[11:19], f"{utc_now():%H%M%S}"[:2]
        return (utc_now() - utc_now()).days, stamps[:1], parts
    """,
    """
    START = datetime(2026, 7, 1, tzinfo=UTC)

    def test_a():
        now = utc_now()
        now = datetime(2026, 7, 2, tzinfo=UTC).date() + timedelta(days=1)
        return now.year, (START + timedelta(days=1)).date()
    """,
    """
    def test_a(writer, monkeypatch):
        fixed = datetime(2026, 7, 22, 12, tzinfo=UTC)
        state = {"now": utc_now()}
        monkeypatch.setattr(admin_elevation, "utc_now", lambda: state["now"])
        tick(writer, clock=lambda: fixed)
        tick(writer, clock=utc_now)

        def clock():
            return datetime.now(UTC)

        monkeypatch.setattr(admin_elevation, "utc_now", lambda: utc_now() - timedelta(hours=23, minutes=59))
        return tick(writer, clock=clock)
    """,
    """
    def test_a(writer):
        team = dict(seen=utc_now().isoformat())
        now = datetime.fromisoformat(team["seen"])
        return tick(writer, clock=lambda: now)
    """,
    """
    @pytest.fixture
    def now():
        return datetime(2026, 7, 22, tzinfo=UTC)

    @pytest.fixture
    def stamp():
        return utc_now()

    @pytest.mark.parametrize("stamp", [datetime(2026, 7, 22, tzinfo=UTC)])
    def test_a(now, stamp):
        return now.date(), stamp.date()

    def test_b(stamp):
        return stamp - timedelta(seconds=1)

    def helper(stamp):
        return stamp.date()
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
])
def test_a_reason_on_the_line_or_above_it_exempts_the_statement(body):
    refused, exempted = _findings(body)
    assert not refused
    assert [finding.reason for finding in exempted] == ["the product compares it with the present"]


def test_a_reason_above_a_function_does_not_cover_the_lines_in_it():
    refused, exempted = _findings("""
        # real clock: the lease needs it
        def test_a(task):
            task.start_date = date.today()
        """)
    assert [finding.line for finding in refused] == [FIRST + 2] and not exempted


def test_an_exemption_without_a_reason_does_not_count():
    refused, exempted = _findings("""
        def test_a():
            return utc_now().date()  # real clock:
        """)
    assert [finding.line for finding in refused] == [FIRST + 1] and not exempted
