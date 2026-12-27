# Context

**Location:** `backend/app/cli/iteration_release.py:543`
**Kind:** Class
**Bases:** —
**Module:** [iteration_release](../modules/iteration_release.md)

## Description

_Auto-generated from `Context` in `backend/app/cli/iteration_release.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(path: Path, journal: dict, workchord, provider, git, host: Host \| None = None)` | — | — |
| `save` | `()` | — | — |
| `saved_text` | `() -> Callable[[Hold], str]` | `@property` | How this journal keeps the reason of a hold. Only a supervised journal can move to another host. |
| `confirm_owner` | `()` | — | Read the writer from WorkChord right before an effect; a replaced coordinator stops here. |
| `cleanup_root` | `() -> Path` | `@property` | — |
| `secrets` | `() -> list[bytes]` | — | — |
| `evidence_dir` | `() -> Path` | `@property` | — |
| `operation` | `(name: str, intent: dict) -> dict` | — | — |
| `dispatch` | `(operation: dict, action)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Context (backend/app/cli/iteration_release.py)"]
    n1["_run_release (backend/app/cli/iteration_delivery.py)"]
    n2["_accepted_attempt (backend/app/cli/iteration_release.py)"]
    n3["_accepted_before (backend/app/cli/iteration_release.py)"]
    n4["_accepted_deployment (backend/app/cli/iteration_release.py)"]
    n5["_advance (backend/app/cli/iteration_release.py)"]
    n6["_capabilities (backend/app/cli/iteration_release.py)"]
    n7["_check_call (backend/app/cli/iteration_release.py)"]
    n8["_check_status (backend/app/cli/iteration_release.py)"]
    n9["_clean_files (backend/app/cli/iteration_release.py)"]
    n10["_cleanup (backend/app/cli/iteration_release.py)"]
    n11["_cleanup_one (backend/app/cli/iteration_release.py)"]
    n12["_confirm_release (backend/app/cli/iteration_release.py)"]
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
    click n0 "../modules/iteration_release.md"
    click n1 "../modules/iteration_delivery.md"
    click n2 "../modules/iteration_release.md"
    click n3 "../modules/iteration_release.md"
    click n4 "../modules/iteration_release.md"
    click n5 "../modules/iteration_release.md"
    click n6 "../modules/iteration_release.md"
    click n7 "../modules/iteration_release.md"
    click n8 "../modules/iteration_release.md"
    click n9 "../modules/iteration_release.md"
    click n10 "../modules/iteration_release.md"
    click n11 "../modules/iteration_release.md"
    click n12 "../modules/iteration_release.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_release](../modules/iteration_release.md) | 9 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_run_release` | call | [iteration_delivery](../modules/iteration_delivery.md) | 1 |
| `_accepted_attempt` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_accepted_before` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_accepted_deployment` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_advance` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_capabilities` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_check_call` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_check_status` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_clean_files` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_cleanup` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_cleanup_one` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_confirm_release` | type_reference | [iteration_release](../modules/iteration_release.md) | — |

> References: showing 12 of 48 logical references; 36 omitted by the 12-row generated summary limit.
