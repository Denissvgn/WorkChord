# Scope

**Location:** `backend/app/cli/iteration_coordinator.py:491`
**Kind:** Class
**Bases:** —
**Module:** [iteration_coordinator](../modules/iteration_coordinator.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `Scope` in `backend/app/cli/iteration_coordinator.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `project` | `int` | *required* | — |
| `iteration` | `int` | *required* | — |
| `pm` | `int` | *required* | — |
| `installation` | `str` | *required* | — |
| `freshness` | `int` | `300` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `()` | — | — |
| `contains` | `(task)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Scope (backend/app/cli/iteration_coordinator.py)"]
    n1["host (backend/app/cli/iteration_coordinator.py)"]
    n2["linked_delivery (backend/tests/test_iteration_coordinator.py)"]
    n3["test_failed_pre_dispatch_reads_preserve_verified_capacity (backend/tests/test_iteration_coordinator.py)"]
    n4["test_handoff_dispatch_with_real_readiness_and_revoked_grant (backend/tests/test_iteration_coordinator.py)"]
    n5["test_routing_hold_after_withdrawing_project_team_eligibility (backend/tests/test_iteration_coordinator.py)"]
    n6["test_team_status_distinguishes_unconfigured_member_from_stale_runtime (backend/tests/test_iteration_coordinator.py)"]
    n7["workspace (backend/tests/test_iteration_coordinator.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/test_iteration_coordinator.md"
    click n3 "../modules/test_iteration_coordinator.md"
    click n4 "../modules/test_iteration_coordinator.md"
    click n5 "../modules/test_iteration_coordinator.md"
    click n6 "../modules/test_iteration_coordinator.md"
    click n7 "../modules/test_iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_coordinator](../modules/iteration_coordinator.md) | 2 | `freshness`, `installation`, `iteration`, `pm`, `project` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `host` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `linked_delivery` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_failed_pre_dispatch_reads_preserve_verified_capacity` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_handoff_dispatch_with_real_readiness_and_revoked_grant` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 2 |
| `test_routing_hold_after_withdrawing_project_team_eligibility` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_team_status_distinguishes_unconfigured_member_from_stale_runtime` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `workspace` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
