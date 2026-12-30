"""The test process runs on one fixed clock: it shows the test day however it is asked, and cannot be lost unnoticed."""

import asyncio
from datetime import UTC, date, datetime, timedelta
import multiprocessing
import os
from pathlib import Path
import re
import subprocess
import sys
import threading
import time
from time import time as time_bound_at_import

import time_machine

from app.services.work_metrics import working_today
from app.utils.time import utc_now
from tests.support import working_day
from tests.support.working_day import TEST_CLOCK_START, clock_fault

# The day that the machine's local time zone has at the start of the test clock.
DAY = datetime.fromtimestamp(TEST_CLOCK_START.timestamp()).date()
TODAY_AT_IMPORT = date.today()


def _day_of_default_argument(day: date = date.today()) -> date:
    return day


def _on_test_day(seconds: float) -> bool:
    """Whether the time lies on the clock that started on the test day; a day leaves room for any test run."""
    return 0 <= seconds - TEST_CLOCK_START.timestamp() < timedelta(days=1).total_seconds()


def test_every_way_of_asking_python_gives_the_test_day():
    days = {
        "date.today": date.today(),
        "datetime.now": datetime.now().date(),
        "datetime.today": datetime.today().date(),
        "value taken at import": TODAY_AT_IMPORT,
        "default argument": _day_of_default_argument(),
        "server working day": working_today(),
    }
    assert days == dict.fromkeys(days, DAY)
    assert datetime.now(UTC).date() == utc_now().date() == TEST_CLOCK_START.date()

    for name, seconds in {
        "time.time": time.time(),
        "name imported from time": time_bound_at_import(),
        "time.time_ns": time.time_ns() / 1e9,
        "time.clock_gettime": time.clock_gettime(time.CLOCK_REALTIME),
        "time.mktime of localtime": time.mktime(time.localtime()),
    }.items():
        assert _on_test_day(seconds), name

    stamp = f"{DAY:%Y-%m-%d}"
    assert time.strftime("%Y-%m-%d") == stamp
    assert time.strftime("%Y-%m-%d", time.localtime()) == stamp
    assert time.gmtime().tm_yday == TEST_CLOCK_START.timetuple().tm_yday
    for text in (time.ctime(), time.asctime()):
        assert datetime.strptime(text, "%a %b %d %H:%M:%S %Y").date() == DAY, text


def test_a_thread_and_an_event_loop_read_the_same_clock():
    seen = []
    thread = threading.Thread(target=lambda: seen.append(date.today()))
    thread.start()
    thread.join()

    async def today() -> list[date]:
        return [date.today(), await asyncio.to_thread(date.today)]

    assert seen + asyncio.run(today()) == [DAY] * 3


def test_the_clock_runs_and_started_before_the_application_was_read():
    first = time.time()
    time.sleep(0.02)
    assert time.time() > first
    assert working_day.started_before_application
    assert clock_fault() is None


def test_a_spawned_process_keeps_the_machine_clock(tmp_path):
    report = tmp_path / "clock"
    # It loads pytest first, as a module of tests may: it still gets no clock of its own.
    code = ("import pathlib, pytest; from tests.support.working_day import clock_fault; "
            f"pathlib.Path({str(report)!r}).write_text(str(clock_fault()))")
    process = multiprocessing.get_context("spawn").Process(target=exec, args=(code,))
    process.start()
    process.join(60)
    assert process.exitcode == 0 and report.read_text() == "the test clock was not started"


def test_a_lost_clock_is_seen(monkeypatch):
    with time_machine.travel(TEST_CLOCK_START.timestamp(), tick=False):
        assert "another clock" in clock_fault()
    assert clock_fault() is None
    monkeypatch.setattr(time, "time", lambda: 0.0)
    assert "replaced" in clock_fault()


# Each culprit is followed by a test that passes only when the clock was put back.
CULPRITS = '''from datetime import UTC, datetime
import time

import time_machine

from tests.support.working_day import TEST_CLOCK_START


def _read_the_test_day():
    assert datetime.now(UTC).date() == TEST_CLOCK_START.date()


def test_stops_the_clock():
    time_machine.travel(0).stop()


def test_after_a_stopped_clock():
    _read_the_test_day()


def test_leaves_a_frozen_time():
    time_machine.travel(0, tick=False).start()


def test_after_a_frozen_time():
    _read_the_test_day()


def test_moves_time_and_puts_it_back(monkeypatch):
    with time_machine.travel(0, tick=False):
        assert time.time() == 0
    monkeypatch.setattr(time, "time", lambda: 0.0)


def test_after_time_that_was_put_back():
    _read_the_test_day()
'''


def test_a_test_that_leaves_the_clock_changed_fails_and_the_next_one_reads_the_test_day(tmp_path):
    module = tmp_path / "test_culprits.py"
    module.write_text(CULPRITS)
    backend = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "tests.conftest", "-p", "no:cacheprovider", "--rootdir", str(tmp_path),
         "--basetemp", str(tmp_path.parent / "clock-runs"), "-c", os.devnull, str(module)],
        cwd=backend, capture_output=True, text=True, timeout=120,
        env={**os.environ, "PYTHONPATH": str(backend)})
    errors = set(re.findall(r"^ERROR .*::(\w+)", result.stdout, re.M))
    assert errors == {"test_stops_the_clock", "test_leaves_a_frozen_time"}, result.stdout[-3000:]
    assert re.search(r"\b6 passed\b.*\b2 errors\b", result.stdout), result.stdout[-3000:]
    assert "did not leave the test clock as it was" in result.stdout
