# working_day Module

**Path:** `backend/tests/support/working_day.py`

## Description

The one clock of the backend tests, and so their working day.

A pytest process, each parallel worker included, runs on a clock that starts at ``TEST_CLOCK_START`` and keeps
running, so a result does not depend on the day on which the tests run. ``tests/support/__init__.py`` imports
this module before anything else, so the clock is in place before an application or test module is read.
Monotonic clocks stay real. "The test clock" in ``tests/README.md`` lists what the clock does not reach and
says when to move the day.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `datetime` | `UTC`, `datetime` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `sys` | `sys` |
| `time` | `time` |
| `time_machine` | `time_machine` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/tests/conftest.py"]
    n1["backend/tests/support/__init__.py"]
    n2["backend/tests/support/working_day.py"]
    n3["backend/tests/test_demo_workspace.py"]
    n4["backend/tests/test_working_day_guard.py"]
    n0 --> n1
    n0 --> n2
    n1 --> n2
    n3 --> n2
    n4 --> n2
    click n0 "../modules/conftest.md"
    click n1 "../modules/support___init__.md"
    click n2 "../modules/working_day.md"
    click n3 "../modules/test_demo_workspace.md"
    click n4 "../modules/test_working_day_guard.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [conftest](../modules/conftest.md) |
| Inbound | [support___init__](../modules/support___init__.md) |
| Inbound | [test_demo_workspace](../modules/test_demo_workspace.md) |
| Inbound | [test_working_day_guard](../modules/test_working_day_guard.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 2 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `clock_fault` | `() -> str \| None` | — | Why this process is not on the test clock alone, or None when it is. |
| `require_test_clock` | `(culprit: str) -> None` | — | Fail when the test clock was lost, and put it back for what runs next. |
| `child_clock_directory` | `(directory: Path) -> Path` | — | Write a start-up file that puts a Python program on this process's clock. |
| `_machine_time` | `() -> float` | — | — |
| `_now_on_test_clock` | `() -> float` | — | — |
| `_run_from` | `(seconds: float) -> None` | — | — |
| `_follow_in_ctime_and_asctime` | `() -> None` | — | ``time.ctime()`` and ``time.asctime()`` without an argument read the machine's clock by themselves. |
| `_start` | `() -> None` | — | — |
