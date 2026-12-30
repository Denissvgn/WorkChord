# Finding

**Location:** `backend/app/cli/iteration_recovery.py:111`
**Kind:** Class
**Bases:** —
**Module:** [iteration_recovery](../modules/iteration_recovery.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

The value of one fact, with what a person has to know when it is not good.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `value` | `str` | `GOOD` | — |
| `blocker` | `str \| None` | `None` | — |
| `owner` | `str \| None` | `None` | — |
| `action` | `str \| None` | `None` | — |
| `actor_id` | `int \| None` | `None` | — |
| `retry_at` | `str \| None` | `None` | — |
| `retry_when` | `str \| None` | `None` | — |
| `fact` | `str \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Finding (backend/app/cli/iteration_recovery.py)"]
    n1["_entry (backend/app/cli/iteration_recovery.py)"]
    n2["_judge (backend/app/cli/iteration_recovery.py)"]
    n3["_refused (backend/app/cli/iteration_recovery.py)"]
    n4["NewAttempt._ask_preview (backend/app/cli/iteration_recovery.py)"]
    n5["NewAttempt._find (backend/app/cli/iteration_recovery.py)"]
    n6["NewAttempt._prepare (backend/app/cli/iteration_recovery.py)"]
    n7["NewAttempt._queued (backend/app/cli/iteration_recovery.py)"]
    n8["NewAttempt._quota (backend/app/cli/iteration_recovery.py)"]
    n9["NewAttempt.find (backend/app/cli/iteration_recovery.py)"]
    n10["Reader.held (backend/app/cli/iteration_recovery.py)"]
    n11["SavedWork._answer (backend/app/cli/iteration_recovery.py)"]
    n12["SavedWork._checks (backend/app/cli/iteration_recovery.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/iteration_recovery.md"
    click n1 "../modules/iteration_recovery.md"
    click n2 "../modules/iteration_recovery.md"
    click n3 "../modules/iteration_recovery.md"
    click n4 "../modules/iteration_recovery.md"
    click n5 "../modules/iteration_recovery.md"
    click n6 "../modules/iteration_recovery.md"
    click n7 "../modules/iteration_recovery.md"
    click n8 "../modules/iteration_recovery.md"
    click n9 "../modules/iteration_recovery.md"
    click n10 "../modules/iteration_recovery.md"
    click n11 "../modules/iteration_recovery.md"
    click n12 "../modules/iteration_recovery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_recovery](../modules/iteration_recovery.md) | 0 | `action`, `actor_id`, `blocker`, `fact`, `owner`, `retry_at`, `retry_when`, `value` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_entry` | call | [iteration_recovery](../modules/iteration_recovery.md) | 2 |
| `_judge` | call | [iteration_recovery](../modules/iteration_recovery.md) | 1 |
| `_refused` | call | [iteration_recovery](../modules/iteration_recovery.md) | 5 |
| `NewAttempt._ask_preview` | call | [iteration_recovery](../modules/iteration_recovery.md) | 1 |
| `NewAttempt._find` | call | [iteration_recovery](../modules/iteration_recovery.md) | 6 |
| `NewAttempt._prepare` | call | [iteration_recovery](../modules/iteration_recovery.md) | 2 |
| `NewAttempt._queued` | call | [iteration_recovery](../modules/iteration_recovery.md) | 5 |
| `NewAttempt._quota` | call | [iteration_recovery](../modules/iteration_recovery.md) | 1 |
| `NewAttempt.find` | call | [iteration_recovery](../modules/iteration_recovery.md) | 2 |
| `Reader.held` | call | [iteration_recovery](../modules/iteration_recovery.md) | 3 |
| `SavedWork._answer` | call | [iteration_recovery](../modules/iteration_recovery.md) | 3 |
| `SavedWork._checks` | call | [iteration_recovery](../modules/iteration_recovery.md) | 2 |

> References: showing 12 of 25 logical references; 13 omitted by the 12-row generated summary limit.
