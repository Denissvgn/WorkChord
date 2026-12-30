"""The one clock of the backend tests, and so their working day.

A pytest process, each parallel worker included, runs on a clock that starts at ``TEST_CLOCK_START`` and keeps
running, so a result does not depend on the day on which the tests run. ``tests/support/__init__.py`` imports
this module before anything else, so the clock is in place before an application or test module is read.
Monotonic clocks stay real. "The test clock" in ``tests/README.md`` lists what the clock does not reach and
says when to move the day.
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
import sys
import time

# The day of the backend tests. No other place holds it.
TEST_CLOCK_START = datetime(2026, 12, 15, 10, tzinfo=UTC)

_travel = None  # the running time_machine.travel
_traveller = None
_real_start = 0.0  # the machine's time when the clock started
# False when application code was read before the clock started, and may hold a value from the machine's clock.
started_before_application = False


def clock_fault() -> str | None:
    """Why this process is not on the test clock alone, or None when it is."""
    if _traveller is None:
        return "the test clock was not started"
    if time_machine.traveller_stack != [_traveller]:
        return "the test clock was stopped, or another clock was started and not stopped"
    if abs(time.time() - _now_on_test_clock()) > 1:
        return f"the time was replaced or the test clock was moved: it now reads {datetime.now(UTC):%F %T} UTC"
    return None


def require_test_clock(culprit: str) -> None:
    """Fail when the test clock was lost, and put it back for what runs next."""
    fault = clock_fault()
    if fault is None:
        return
    import pytest

    if _traveller is not None:
        while time_machine.traveller_stack:
            _travel.stop()
        _run_from(_now_on_test_clock())
    pytest.fail(
        f"{culprit} did not leave the test clock as it was: {fault}. A test that moves time puts it back when it "
        "ends, with time_machine.travel as a context manager or with monkeypatch. "
        'See "The test clock" in tests/README.md.',
        pytrace=False,
    )


def child_clock_directory(directory: Path) -> Path:
    """Write a start-up file that puts a Python program on this process's clock.

    The program has to find the directory on its ``PYTHONPATH``. It is for the rare test that compares what a
    program that it starts says about the time with its own.
    """
    offset = time.time() - _machine_time()
    directory.mkdir()
    (directory / "sitecustomize.py").write_text(
        f"import time\nimport time_machine\ntime_machine.travel(time.time() + {offset!r}, tick=True).start()\n",
        encoding="utf-8",
    )
    return directory


def _machine_time() -> float:
    # The escape hatch answers only while a clock is in place; without one, time.time() is the machine's.
    return time_machine.escape_hatch.time.time() if time_machine.escape_hatch.is_travelling() else time.time()


def _now_on_test_clock() -> float:
    return TEST_CLOCK_START.timestamp() + _machine_time() - _real_start


def _run_from(seconds: float) -> None:
    global _travel, _traveller
    # A number, not a datetime in UTC: that would also set the time zone of the process.
    _travel = time_machine.travel(seconds, tick=True)
    _traveller = _travel.start()
    time.time()  # the clock runs from the first time that it is read, so read it now


def _follow_in_ctime_and_asctime() -> None:
    """``time.ctime()`` and ``time.asctime()`` without an argument read the machine's clock by themselves."""
    ctime, asctime = time.ctime, time.asctime
    time.ctime = lambda seconds=None: ctime(time.time() if seconds is None else seconds)
    time.asctime = lambda *moment: asctime(*(moment or (time.localtime(),)))


def _start() -> None:
    global time_machine, _real_start, started_before_application
    try:
        import time_machine
    except ImportError as error:
        raise ImportError(
            "The backend tests run on a fixed clock and need the time-machine package of the test dependency "
            "group. Install the test requirements; tests/README.md says how."
        ) from error
    started_before_application = "app" not in sys.modules
    _run_from(TEST_CLOCK_START.timestamp())
    _real_start = _machine_time()
    _follow_in_ctime_and_asctime()


# Only in a process that runs pytest. A program that a test starts keeps the machine's clock: one that was started
# afresh has not loaded pytest, and a process that multiprocessing spawned is left alone although it may have. A
# clock of its own would be behind the test's by all the time that the run has taken.
if "pytest" in sys.modules and "--multiprocessing-fork" not in sys.orig_argv:
    _start()
