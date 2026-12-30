# test_working_day_guard Module

**Path:** `backend/tests/test_working_day_guard.py`

## Description

The test process runs on one fixed clock: it shows the test day however it is asked, and cannot be lost unnoticed.

## Imports

| Source | Symbols |
|--------|---------|
| `app.services.work_metrics` | `working_today` |
| `app.utils.time` | `utc_now` |
| `asyncio` | `asyncio` |
| `datetime` | `UTC`, `date`, `datetime`, `timedelta` |
| `multiprocessing` | `multiprocessing` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tests.support` | `working_day` |
| `tests.support.working_day` | `TEST_CLOCK_START`, `clock_fault` |
| `threading` | `threading` |
| `time` | `time`, `time` |
| `time_machine` | `time_machine` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/services/work_metrics.py"]
    n1["backend/app/utils/time.py"]
    n2["backend/tests/support/working_day.py"]
    n3["backend/tests/test_working_day_guard.py"]
    n0 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    click n0 "../modules/services_work_metrics.md"
    click n1 "../modules/time.md"
    click n2 "../modules/working_day.md"
    click n3 "../modules/test_working_day_guard.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [services_work_metrics](../modules/services_work_metrics.md) |
| Outbound | [time](../modules/time.md) |
| Outbound | [working_day](../modules/working_day.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_day_of_default_argument` | `(day: date = date.today()) -> date` | — | — |
| `_on_test_day` | `(seconds: float) -> bool` | — | Whether the time lies on the clock that started on the test day; a day leaves room for any test run. |
| `test_every_way_of_asking_python_gives_the_test_day` | `()` | — | — |
| `test_a_thread_and_an_event_loop_read_the_same_clock` | `()` | — | — |
| `test_the_clock_runs_and_started_before_the_application_was_read` | `()` | — | — |
| `test_a_spawned_process_keeps_the_machine_clock` | `(tmp_path)` | — | — |
| `test_a_lost_clock_is_seen` | `(monkeypatch)` | — | — |
| `test_a_test_that_leaves_the_clock_changed_fails_and_the_next_one_reads_the_test_day` | `(tmp_path)` | — | — |
