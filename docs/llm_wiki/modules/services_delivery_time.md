# delivery_time Module

**Path:** `backend/app/services/delivery_time.py`

## Description

Interval arithmetic for elapsed delivery time.

Pure functions over recorded facts: no database, no clock, no provider. Overlapping
work counts once in elapsed time and in full in job time. An interval without a
recorded end adds nothing, and the current time never stands in for one. Nothing here
says how much effort, cost or model usage a delivery took.

## Imports

| Source | Symbols |
|--------|---------|
| `app.utils.time` | `as_utc` |
| `collections.abc` | `Iterable`, `Sequence` |
| `dataclasses` | `dataclass`, `field`, `replace` |
| `datetime` | `datetime` |
| `statistics` | `median` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/services/delivery_time.py"]
    n1["backend/app/services/delivery_time_github.py"]
    n2["backend/app/services/delivery_time_service.py"]
    n3["backend/app/utils/time.py"]
    n4["backend/tests/test_delivery_time.py"]
    n0 --> n3
    n1 --> n0
    n1 --> n2
    n2 --> n0
    n2 --> n3
    n4 --> n0
    n4 --> n1
    click n0 "../modules/services_delivery_time.md"
    click n1 "../modules/delivery_time_github.md"
    click n2 "../modules/delivery_time_service.md"
    click n3 "../modules/time.md"
    click n4 "../modules/test_delivery_time.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [delivery_time_github](../modules/delivery_time_github.md) |
| Inbound | [delivery_time_service](../modules/delivery_time_service.md) |
| Inbound | [test_delivery_time](../modules/test_delivery_time.md) |
| Outbound | [time](../modules/time.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Entry](../entities/services_delivery_time_Entry.md) | 35 | — | One stage interval, moment or wait, with what it belongs to and who stated it. |
| [Current](../entities/Current.md) | 90 | — | What the task's current submission is, as the history is judged against it. |
| [Unread](../entities/services_delivery_time_Unread.md) | 101 | — | A stage whose provider facts could not be read, and how many workflow runs that leaves. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `length` | `(interval: Interval) -> int` | — | — |
| `union` | `(intervals: Iterable[Interval]) -> list[Interval]` | — | The covered time as disjoint intervals in order; adjacent ones are joined. |
| `total` | `(intervals: Iterable[Interval]) -> int` | — | — |
| `subtract` | `(intervals: Iterable[Interval], covered: Iterable[Interval]) -> list[Interval]` | — | The part of ``intervals`` that ``covered`` leaves open. |
| `clip` | `(intervals: Iterable[Interval], span: Interval) -> list[Interval]` | — | — |
| `_work` | `(entries: Iterable[Entry]) -> list[Interval]` | — | — |
| `_waits` | `(entries: Iterable[Entry]) -> list[Interval]` | — | — |
| `stage_times` | `(entries: Sequence[Entry]) -> list[dict[str, Any]]` | — | Elapsed and job time per stage. A stage without a finished interval has null, never 0. |
| `span` | `(start: Optional[datetime], end: Optional[datetime], entries: Sequence[Entry], *, reached: bool = True, code: Optional[str] = None) -> dict[str, Any]` | — | Split the time between two moments into working, waiting only and unexplained. |
| `queue_waits` | `(entries: Iterable[Entry]) -> list[Entry]` | — | The time each job waited for a runner, as waits of their own. |
| `rated_waits` | `(entries: Sequence[Entry]) -> list[Entry]` | — | Every finished wait with the part of it during which no stage ran. |
| `largest` | `(waits: Iterable[Entry]) -> list[Entry]` | — | The longest waits, first by the time in which nothing else happened, then by their full length. |
| `open_waits` | `(entries: Iterable[Entry]) -> list[Entry]` | — | — |
| `sample` | `(values: Sequence[int]) -> dict[str, Any]` | — | — |
| `span_samples` | `(spans: Sequence[dict[str, Any]]) -> dict[str, Any]` | — | — |
| `wait_samples` | `(waits: Iterable[Entry], still_open: Iterable[Entry]) -> list[dict[str, Any]]` | — | How often each reason occurred, its median and longest, and how many still last. |
| `missing_stages` | `(entries: Sequence[Entry], current: Current, *, first_commit: bool, deployment: Optional[str], unread: Sequence[Unread] = (), wait_codes: Iterable[str] = ()) -> list[dict[str, Any]]` | — | What keeps the history incomplete; an empty list means that it is complete. |
| `answer_rank` | `(answer: dict[str, Any]) -> tuple` | — | Newer answers about one workflow run rank higher, whatever order they arrived in. |
| `newest_answers` | `(answers: Iterable[dict[str, Any]], *, key: str = 'workflow_run') -> dict[Any, dict[str, Any]]` | — | The newest whole answer per key: it holds every attempt, so it replaces the older one. |
| `run_entries` | `(answer: dict[str, Any], **shared: Any) -> list[Entry]` | — | The jobs of one workflow run, and the waits of those that never got a runner. |
| `_never_ran` | `(job: dict[str, Any]) -> bool` | — | Whether no runner took this completed job. GitHub gives such a job a start all the same: its creation. |
| `_without_copies` | `(jobs: list[tuple]) -> list[tuple]` | — | Each job once. |
| `parse_time` | `(value: Any) -> Optional[datetime]` | — | A recorded or provider time in UTC, cut to the second; None when absent or malformed. |
| `shared_once` | `(entries: Iterable[Entry]) -> list[Entry]` | — | Entries of several tasks, with each job of a shared workflow run once, from its newest answer. |
