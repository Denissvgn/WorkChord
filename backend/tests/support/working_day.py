"""The working day in tests.

The server plans from its working day, places started work on it and takes the year of a new default
calendar from it. Left to the real clock, a test can give another result on another day, and fails for
good once its work reaches a year that its calendar does not cover. So every test runs with one fixed
working day, and a schedule run that reads the real clock all the same is refused.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, date, datetime

import pytest

from app.services import agent_work_service, calendar_service, work_metrics
from app.services.agent_work_service import AgentWorkService
from app.services.scheduler_service import IncrementalScheduler, SchedulerService

# The working day of every test that sets no other one. It lies in the year of the seeded calendars and
# inside the week of the routed task, after its first day, so that work recalculated to it visibly moves.
DEFAULT_WORKING_DAY = date(2026, 7, 22)

_REAL_CLOCK = (work_metrics.working_today, work_metrics.utc_now)
_SERVICE_CLOCK = agent_work_service.utc_now
_DAY_OF_WORK = AgentWorkService._working_today

REFUSAL = (
    "This test lets the scheduler plan from the real day, so its result changes with the date. "
    "The working day is fixed for every test: do not undo that or put the real clock back. "
    "For another day, call `pin_working_day(monkeypatch, day)` from tests/support/working_day.py "
    "with a day that the test's calendar covers. Mark a test that is about the real clock "
    "`real_working_day`."
)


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
        # A test that sets the work service's own clock keeps it; otherwise work lands on the server's day.
        if agent_work_service.utc_now is _SERVICE_CLOCK:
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


@pytest.fixture(autouse=True)
def planning_day_guard(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    if request.node.get_closest_marker("real_working_day") is not None:
        yield
        return
    pin_working_day(monkeypatch, DEFAULT_WORKING_DAY)
    with refuse_planning_from_the_real_day(monkeypatch):
        yield
