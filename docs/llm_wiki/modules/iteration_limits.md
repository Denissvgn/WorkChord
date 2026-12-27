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
| `app.services.supplier_quota_service` | `CLOCK_SKEW`, `NEWER_READING_RECORDED`, `POSSIBLE_SESSION_WINDOW`, `SUPERSEDED_REASONS`, `reading_effect` |
| `dataclasses` | `asdict`, `dataclass`, `field` |
| `datetime` | `datetime`, `timedelta`, `timezone` |
| `decimal` | `Decimal` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `subprocess` | `subprocess` |
| `threading` | `Timer` |
| `typing` | `Callable`, `Iterable`, `Iterator` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/cli/iteration_limits.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/iteration_limits.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (9) |
| Outbound | `backend` (5) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Sample](../entities/Sample.md) | 82 | — | — |
| [SubscriptionGate](../entities/SubscriptionGate.md) | 253 | — | Callbacks use the authenticated actor. Keep one protected journal per actor and account. |
| [RunCheckpoint](../entities/RunCheckpoint.md) | 486 | — | Reference existing protected execution evidence without copying its credentials. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `now_utc` | `() -> datetime` | — | — |
| `instant` | `(value: str) -> datetime` | — | — |
| `read_codex` | `() -> dict` | — | One bounded, read-only exchange. Do not pass WorkChord secrets to the harness. |
| `sample` | `(snapshot: dict, observed: datetime, buckets: dict[str, str]) -> Sample` | — | Match provider identifiers to explicit window keys, never by list position. |
| `_account` | `(view: dict, actor: int, account: int) -> dict` | — | — |
| `_effect` | `(row: dict, observed: datetime, used, end: datetime) -> str` | — | What the server would do with this newer reading of one window, by the server's own rule. |
| `_check_order` | `(rows: dict, reading: Sample) -> tuple[bool, bool]` | — | Whether the reading changes a reset, and whether a second live reading must agree before it is recorded. |
| `_figures` | `(used, observed, end, open_work, limit) -> dict` | — | — |
| `compare` | `(rows: dict, reading: Sample) -> dict` | — | The recorded figures beside the provider's newer ones, per window. It writes nothing. |
| `_matches` | `(rows: dict, reading: Sample) -> bool` | — | Whether the server already holds this reading, also where it kept its own reset. |
| `read_ledger` | `(page: Callable[[str], dict], since: datetime) -> Iterator[dict]` | — | The ledger, newest first. A page that was read is given whole, and the next one is read only while |
| `_check_records` | `(saved: dict) -> None` | — | Hold when the journal's own records of reports without an entry cannot be read. |
| `add_arguments` | `(commands) -> None` | — | — |
| `quota_check` | `(args) -> int` | — | — |
