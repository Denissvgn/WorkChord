"""The working day in tests.

The server plans from its working day, places started work on it and takes the year of a new default
calendar from it. Left to the real clock, a test can give another result on another day, and fails for
good once its work reaches a year that its calendar does not cover. So every test runs with one fixed
working day, and a schedule run that reads the real clock all the same is refused.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, date, datetime

import pytest

from app.cli import iteration_coordinator
from app.services import agent_work_service, calendar_service, work_metrics
from app.services.agent_work_service import AgentWorkService
from app.services.scheduler_service import IncrementalScheduler, SchedulerService
from app.utils.time import utc_now

# The working day of every test that sets no other one. It lies in the year of the seeded calendars and
# inside the week of the routed task, after its first day, so that work recalculated to it visibly moves.
DEFAULT_WORKING_DAY = date(2026, 7, 22)

_REAL_CLOCK = (work_metrics.working_today, work_metrics.utc_now)
_SERVICE_CLOCK = agent_work_service.utc_now
_DAY_OF_WORK = AgentWorkService._working_today
# The functions that answer with the real time: the application's clock and the coordinator's own.
_REAL_TIME = (utc_now, iteration_coordinator.utcnow)
# A field that the application sends with every task, and a scripted server of a test does not.
_SERVED = "baseline_provenance"
DISPATCH_REFUSAL = (
    "This test dispatches a task that the application served by the real time, so its result changes with the date. For the "
    "dispatch command, set the server's clock, `agent_work_service.utc_now`, to a fixed time. Mark a test of "
    "the iteration coordinator, which reads its own clock, `real_working_day`."
)

REFUSAL = (
    "This test lets the scheduler plan from the real day, so its result changes with the date. "
    "The working day is fixed for every test: do not undo that or put the real clock back. "
    "For another day, call `pin_working_day(monkeypatch, day)` from tests/support/working_day.py "
    "with a day that the test's calendar covers. Mark a test that is about the real clock "
    "`real_working_day`."
)


def _reads_the_real_time(clock: Callable[[], datetime]) -> bool:
    """Whether a call of ``clock`` reads the real time.

    Its code says so: it is a real clock, or it names one, or ``datetime.now``. The clock is not called,
    so a test's clock that counts its calls or steps forward is left as it is.
    """

    if any(clock is real for real in _REAL_TIME):
        return True
    code = getattr(clock, "__code__", None)
    if code is None:
        return False
    used = [clock.__globals__.get(name) for name in code.co_names]
    used += [cell.cell_contents for cell in clock.__closure__ or ()]
    return any(value is real for value in used for real in _REAL_TIME) or (
        "now" in code.co_names and any(value is datetime for value in used))


class _WorkingDate(date):
    """``date`` for the calendar service, which takes the year of a new default calendar from ``today()``."""

    @classmethod
    def today(cls) -> date:
        return work_metrics.working_today()


def pin_working_day(monkeypatch: pytest.MonkeyPatch, day: date) -> None:
    """Make ``day`` the server's working day for the rest of the test.

    Schedule runs plan from it, started and submitted work lands on it, and a default calendar is
    created for its year. Leases, expiry and sessions keep the real clock, and so does a check that
    asks for the day of an instant of its own, such as the reactivation date check.
    """

    noon = datetime(day.year, day.month, day.day, 12, tzinfo=UTC)
    monkeypatch.setattr(work_metrics, "utc_now", lambda: noon)
    monkeypatch.setattr(calendar_service, "date", _WorkingDate)

    async def day_of_work(service, task, now):
        # A test that sets the work service's clock to a fixed time keeps it. A running clock, such as the
        # one a lease test moves some hours ahead, does not decide the day: work lands on the server's day.
        if agent_work_service.utc_now is _SERVICE_CLOCK or _reads_the_real_time(agent_work_service.utc_now):
            now = work_metrics.utc_now()
        return await _DAY_OF_WORK(service, task, now)

    monkeypatch.setattr(AgentWorkService, "_working_today", day_of_work)


@contextmanager
def refuse_planning_from_the_real_day(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Fail on leaving the block if a schedule run inside it read the working day from the real clock.

    A schedule run is a full one, the recalculation that follows started or submitted work, or the
    incremental scheduler's.
    """

    schedule = SchedulerService.schedule_iteration
    reschedule = IncrementalScheduler._reschedule_subset
    from_the_real_day = []

    def note() -> None:
        if (work_metrics.working_today, work_metrics.utc_now) == _REAL_CLOCK:
            from_the_real_day.append(True)

    async def checked_schedule(scheduler, *args, **kwargs):
        note()
        return await schedule(scheduler, *args, **kwargs)

    async def checked_reschedule(scheduler, *args, **kwargs):
        note()
        return await reschedule(scheduler, *args, **kwargs)

    monkeypatch.setattr(SchedulerService, "schedule_iteration", checked_schedule)
    monkeypatch.setattr(IncrementalScheduler, "_reschedule_subset", checked_reschedule)
    yield
    # Decided after the block: the application may catch what a schedule run raises.
    if from_the_real_day:
        pytest.fail(REFUSAL, pytrace=False)


@contextmanager
def refuse_dispatch_by_the_real_time(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Fail on leaving the block if inside it a task of the application was taken up for dispatch by the real time.

    The iteration coordinator reads a clock of its own and the dispatch command takes the server's time, so
    the fixed working day reaches neither. A task of a test's scripted server is left alone.
    """

    from app.cli import iteration_dispatch

    coordinate, capacity = iteration_coordinator._candidate, iteration_dispatch._capacity
    by_the_real_time = []

    async def checked_coordinate(writer, clock, evidence, pm, today, picked, *args, **kwargs):
        if _SERVED in picked and _reads_the_real_time(clock):
            by_the_real_time.append(True)
        return await coordinate(writer, clock, evidence, pm, today, picked, *args, **kwargs)

    def checked_capacity(read, task, *args, **kwargs):
        if _SERVED in task and _reads_the_real_time(agent_work_service.utc_now):
            by_the_real_time.append(True)
        return capacity(read, task, *args, **kwargs)

    monkeypatch.setattr(iteration_coordinator, "_candidate", checked_coordinate)
    monkeypatch.setattr(iteration_dispatch, "_capacity", checked_capacity)
    yield
    if by_the_real_time:
        pytest.fail(DISPATCH_REFUSAL, pytrace=False)


@pytest.fixture(autouse=True)
def planning_day_guard(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    if request.node.get_closest_marker("real_working_day") is not None:
        yield
        return
    pin_working_day(monkeypatch, DEFAULT_WORKING_DAY)
    with refuse_planning_from_the_real_day(monkeypatch), refuse_dispatch_by_the_real_time(monkeypatch):
        yield
