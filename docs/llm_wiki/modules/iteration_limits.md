# iteration_limits Module

**Path:** `backend/app/cli/iteration_limits.py`

## Description

Reconcile subscription measurements before a new decision or after an attempt.

The host binds a single actor to its own harness and serializes by supplier account.
These checks never authorize a dispatch, a paid API allocation or a claim renewal.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli.iteration_ci` | `Hold`, `load_json`, `write_json_atomic` |
| `app.cli.iteration_profiles` | `_read`, `_service_origin` |
| `app.cli.iteration_publish` | `_journal_lock`, `WorkChordClient` |
| `app.cli.subscription_sources` | `captured_reader` |
| `dataclasses` | `asdict`, `dataclass` |
| `datetime` | `datetime`, `timedelta`, `timezone` |
| `decimal` | `Decimal` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `subprocess` | `subprocess` |
| `threading` | `Timer` |
| `typing` | `Callable` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_limits.py"]
    n2["backend/app/cli/iteration_profiles.py"]
    n3["backend/app/cli/iteration_publish.py"]
    n4["backend/app/cli/subscription_sources.py"]
    n5["backend/tests/test_iteration_limits.py"]
    n6["backend/tests/test_subscription_sources.py"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n6 --> n0
    n6 --> n1
    n6 --> n3
    n6 --> n4
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_limits.md"
    click n2 "../modules/iteration_profiles.md"
    click n3 "../modules/iteration_publish.md"
    click n4 "../modules/subscription_sources.md"
    click n5 "../modules/test_iteration_limits.md"
    click n6 "../modules/test_subscription_sources.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_publish](../modules/iteration_publish.md) |
| Inbound | [subscription_sources](../modules/subscription_sources.md) |
| Inbound | [test_iteration_limits](../modules/test_iteration_limits.md) |
| Inbound | [test_subscription_sources](../modules/test_subscription_sources.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_profiles](../modules/iteration_profiles.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [subscription_sources](../modules/subscription_sources.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Sample](../entities/Sample.md) | 70 | — | — |
| [SubscriptionGate](../entities/SubscriptionGate.md) | 163 | — | Callbacks use the authenticated actor. Keep one protected journal per actor and account. |
| [RunCheckpoint](../entities/RunCheckpoint.md) | 316 | — | Reference existing protected execution evidence without copying its credentials. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `now_utc` | `() -> datetime` | — | — |
| `instant` | `(value: str) -> datetime` | — | — |
| `read_codex` | `() -> dict` | — | One bounded, read-only exchange. Do not pass WorkChord secrets to the harness. |
| `sample` | `(snapshot: dict, observed: datetime, buckets: dict[str, str]) -> Sample` | — | Match provider identifiers to explicit window keys, never by list position. |
| `_account` | `(view: dict, actor: int, account: int) -> dict` | — | — |
| `_check_order` | `(rows: dict, reading: Sample) -> bool` | — | — |
| `_matches` | `(rows: dict, reading: Sample) -> bool` | — | — |
| `add_arguments` | `(commands) -> None` | — | — |
| `quota_check` | `(args) -> int` | — | — |
