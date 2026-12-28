# World

**Location:** `backend/tests/support/quota_world.py:71`
**Kind:** Class
**Bases:** —
**Module:** [quota_world](../modules/quota_world.md)

## Description

_Auto-generated from `World` in `backend/tests/support/quota_world.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(factory, scenario, clock, path: Path, monkeypatch)` | — | — |
| `open` | *(async)* `(reset: datetime, *, capture = False, windows = ('weekly',), recorded = 40)` | — | The account with a recorded reading of 40 % from nine o'clock. |
| `new_account` | *(async)* `(name, *actors) -> int` | — | — |
| `link` | *(async)* `(at, account)` | — | — |
| `add_window` | *(async)* `(key)` | — | — |
| `turn` | *(async)* `(state)` | — | — |
| `record` | *(async)* `(actor, payload) -> dict` | — | The server handles a report now. |
| `report` | *(async)* `(actor, used, at, *, reset = None, windows = ('weekly',), stop = None, handled = None)` | — | An agent reports by itself, not through the check. |
| `_call` | `(coroutine)` | — | — |
| `capacity` | *(async)* `() -> dict` | — | — |
| `resolved` | *(async)* `() -> dict` | — | — |
| `_page` | *(async)* `(query) -> dict` | — | — |
| `_post` | *(async)* `(payload, forward)` | — | One report of the check on its way to the server. |
| `_measure` | `(payload)` | — | — |
| `_live` | `()` | — | — |
| `event` | `(at, used = None, *, windows = ('weekly',), reset = None, stop = None, account = None, single = False)` | — | The capture file after a status event, or after two that agree. |
| `run` | *(async)* `(at, *, report = True, boundary = False, state = None)` | — | The result of the check, or why it holds. |
| `runs` | *(async)* `(first, count, **options) -> list` | — | — |
| `lose` | *(async)* `(how, at = TEN, *, used = 50, **event) -> dict` | — | A changed figure is reported, and the request or only its answer is lost. |
| `argv` | `(*options, account = None, state = None) -> list[str]` | — | — |
| `environment` | `()` | `@property` | — |
| `handle` | *(async)* `(method, path, key, content) -> tuple` | — | Answer a request of the command: status and body, or nothing. |
| `_refuse` | *(async)* `()` | — | — |
| `command` | *(async)* `(at, *options, **target) -> SimpleNamespace` | — | — |
| `child` | `() -> Child` | — | — |
| `journal` | `(state = None) -> dict` | — | — |
| `entries` | *(async)* `(report, account = None) -> list[tuple[str, str]]` | — | What the ledger holds of a report: windows, and whether they counted. |
| `_observations` | *(async)* `(account)` | — | — |
| `check_books` | *(async)* `()` | — | No report has two entries, none with an entry is set aside, and the newest counted reading is recorded. |
| `_check_recorded` | *(async)* `(account)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["World (backend/tests/support/quota_world.py)"]
    n1["Child.__init__ (backend/tests/support/quota_world.py)"]
    n2["world (backend/tests/test_quota_lost_report.py)"]
    n3["world (backend/tests/test_quota_renewal.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/quota_world.md"
    click n1 "../modules/quota_world.md"
    click n2 "../modules/test_quota_lost_report.md"
    click n3 "../modules/test_quota_renewal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota_world](../modules/quota_world.md) | 30 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `Child.__init__` | type_reference | [quota_world](../modules/quota_world.md) | — |
| `world` | call | [test_quota_lost_report](../modules/test_quota_lost_report.md) | 1 |
| `world` | call | [test_quota_renewal](../modules/test_quota_renewal.md) | 1 |
