# Connection

**Location:** `backend/app/cli/iteration_coordinator.py:506`
**Kind:** Class
**Bases:** —
**Module:** [iteration_coordinator](../modules/iteration_coordinator.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Owned by one role. Never pass a connection or response headers to a different role.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `client` | `httpx.AsyncClient` | `field(repr=False)` | — |
| `credential` | `str` | `field(repr=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `call` | *(async)* `(path, body = None, *, key = None)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Connection (backend/app/cli/iteration_coordinator.py)"]
    n1["activate (backend/app/cli/iteration_coordinator.py)"]
    n2["host (backend/app/cli/iteration_coordinator.py)"]
    n3["backend/app/cli/iteration_queue.py"]
    n4["_interrupt_after_team_reads (backend/tests/test_iteration_coordinator.py)"]
    n5["acknowledge_runtimes (backend/tests/test_iteration_coordinator.py)"]
    n6["linked_delivery (backend/tests/test_iteration_coordinator.py)"]
    n7["test_activation_requires_the_pm_harness_write_scope (backend/tests/test_iteration_coordinator.py)"]
    n8["test_ambiguous_write_stops_with_no_credential_or_body (backend/tests/test_iteration_coordinator.py)"]
    n9["test_busy_or_unapproved_first_task_and_late_receipt (backend/tests/test_iteration_coordinator.py)"]
    n10["test_capacity_accepts_contract_quantities_and_optional_reset (backend/tests/test_iteration_coordinator.py)"]
    n11["test_cold_routing_hold_ranks_attributable_team_blockers (backend/tests/test_iteration_coordinator.py)"]
    n12["test_contactless_secondary_role_gains_detail_only_for_its_actor (backend/tests/test_iteration_coordinator.py)"]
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
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/iteration_coordinator.md"
    click n3 "../modules/iteration_queue.md"
    click n4 "../modules/test_iteration_coordinator.md"
    click n5 "../modules/test_iteration_coordinator.md"
    click n6 "../modules/test_iteration_coordinator.md"
    click n7 "../modules/test_iteration_coordinator.md"
    click n8 "../modules/test_iteration_coordinator.md"
    click n9 "../modules/test_iteration_coordinator.md"
    click n10 "../modules/test_iteration_coordinator.md"
    click n11 "../modules/test_iteration_coordinator.md"
    click n12 "../modules/test_iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_coordinator](../modules/iteration_coordinator.md) | 1 | `client`, `credential` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `activate` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `host` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `iteration_queue` | import | [iteration_queue](../modules/iteration_queue.md) | — |
| `_interrupt_after_team_reads` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `acknowledge_runtimes` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 2 |
| `linked_delivery` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_activation_requires_the_pm_harness_write_scope` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_ambiguous_write_stops_with_no_credential_or_body` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_busy_or_unapproved_first_task_and_late_receipt` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_capacity_accepts_contract_quantities_and_optional_reset` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_cold_routing_hold_ranks_attributable_team_blockers` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_contactless_secondary_role_gains_detail_only_for_its_actor` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |

> References: showing 12 of 70 logical references; 58 omitted by the 12-row generated summary limit.
