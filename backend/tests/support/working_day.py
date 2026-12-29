"""The working day in tests.

The server plans from its working day, and places started work on it. A test that leaves that day to
the real clock can give another result on another day, and fails for good once its work reaches a year
that its calendar does not cover. Such a schedule run is refused on the day the test is written.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, date, datetime

import pytest

from app.services import agent_work_service, work_metrics
from app.services.agent_work_service import AgentWorkService
from app.services.scheduler_service import SchedulerService

_REAL_CLOCK = (work_metrics.working_today, work_metrics.utc_now)
_SERVICE_CLOCK = agent_work_service.utc_now
_DAY_OF_WORK = AgentWorkService._working_today

REFUSAL = (
    "This test lets the scheduler plan from the real day, so its result changes with the date. "
    "Pin the working day: use the `delivery_store` scenario, or call "
    "`pin_working_day(monkeypatch, day)` from tests/support/working_day.py with a day that the "
    "test's calendar covers. Mark a test that is about the real clock `real_working_day`."
)


def pin_working_day(monkeypatch: pytest.MonkeyPatch, day: date) -> None:
    """Make ``day`` the server's working day for the rest of the test.

    Schedule runs plan from it, and started and submitted work lands on it. Leases, expiry and
    sessions keep the real clock, and so does a check that asks for the day of an instant of its own,
    such as the reactivation date check.
    """

    noon = datetime(day.year, day.month, day.day, 12, tzinfo=UTC)
    monkeypatch.setattr(work_metrics, "utc_now", lambda: noon)

    async def day_of_work(service, task, now):
        # A test that sets the work service's own clock keeps it.
        if agent_work_service.utc_now is _SERVICE_CLOCK:
            now = noon
        return await _DAY_OF_WORK(service, task, now)

    monkeypatch.setattr(AgentWorkService, "_working_today", day_of_work)


@contextmanager
def refuse_planning_from_the_real_day(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Fail on leaving the block if a schedule run inside it read the working day from the real clock.

    The recalculation that follows started or submitted work (``follow_date``) is not refused: many
    tests of claims, leases and reviews cause it in passing and read none of its dates.
    """

    schedule = SchedulerService.schedule_iteration
    from_the_real_day = []

    async def checked(scheduler, iteration_id, *args, **kwargs):
        real = (work_metrics.working_today, work_metrics.utc_now) == _REAL_CLOCK
        if real and kwargs.get("follow_date") is None:
            from_the_real_day.append(iteration_id)
        return await schedule(scheduler, iteration_id, *args, **kwargs)

    monkeypatch.setattr(SchedulerService, "schedule_iteration", checked)
    yield
    # Decided after the block: the application may catch what a schedule run raises.
    if from_the_real_day:
        pytest.fail(REFUSAL, pytrace=False)


@pytest.fixture(autouse=True)
def planning_day_guard(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    if request.node.get_closest_marker("real_working_day") is not None:
        yield
        return
    with refuse_planning_from_the_real_day(monkeypatch):
        yield
