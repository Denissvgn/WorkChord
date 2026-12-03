# Context

**Location:** `backend/app/cli/iteration_release.py:404`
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
| `__init__` | `(path: Path, journal: dict, workchord, provider, git)` | — | — |
| `save` | `()` | — | — |
| `evidence_dir` | `() -> Path` | `@property` | — |
| `operation` | `(name: str, intent: dict) -> dict` | — | — |
| `dispatch` | `(operation: dict, action)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Context (backend/app/cli/iteration_release.py)"]
    n1["_advance (backend/app/cli/iteration_release.py)"]
    n2["_capabilities (backend/app/cli/iteration_release.py)"]
    n3["_cleanup (backend/app/cli/iteration_release.py)"]
    n4["_cleanup_one (backend/app/cli/iteration_release.py)"]
    n5["_cut (backend/app/cli/iteration_release.py)"]
    n6["_deployment (backend/app/cli/iteration_release.py)"]
    n7["_docs (backend/app/cli/iteration_release.py)"]
    n8["_final_ci (backend/app/cli/iteration_release.py)"]
    n9["_hook_environment (backend/app/cli/iteration_release.py)"]
    n10["_inventory (backend/app/cli/iteration_release.py)"]
    n11["_issue_once (backend/app/cli/iteration_release.py)"]
    n12["_maintenance_window (backend/app/cli/iteration_release.py)"]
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
    click n1 "../modules/iteration_release.md"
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
| [iteration_release](../modules/iteration_release.md) | 5 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_advance` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_capabilities` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_cleanup` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_cleanup_one` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_cut` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_deployment` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_docs` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_final_ci` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_hook_environment` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_inventory` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_issue_once` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `_maintenance_window` | type_reference | [iteration_release](../modules/iteration_release.md) | — |

> References: showing 12 of 20 logical references; 8 omitted by the 12-row generated summary limit.
