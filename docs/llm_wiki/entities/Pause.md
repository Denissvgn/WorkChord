# Pause

**Location:** `backend/app/cli/iteration_coordinator.py:253`
**Kind:** Class
**Bases:** `Exception`
**Module:** [iteration_coordinator](../modules/iteration_coordinator.md)

## Description

Only locally defined, credential-free diagnostics may cross the host boundary.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(reason, owner = 'pm', contact = None, codes = ())` | — | — |
| `_set_contact` | `(contact)` | — | — |
| `_role_detail` | `(role)` | — | — |
| `_set_role_detail` | `(role, contact, codes, action, *, require_contact = False)` | — | — |
| `_retain_role_diagnostics` | `(hold)` | — | — |
| `_set_routing_summary` | `(hold)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Pause (backend/app/cli/iteration_coordinator.py)"]
    n1["Exception"]
    n2["_AccessPause (backend/app/cli/iteration_coordinator.py)"]
    n3["_CapabilityReadPause (backend/app/cli/iteration_coordinator.py)"]
    n4["_CapacityPause (backend/app/cli/iteration_coordinator.py)"]
    n5["_ProfileReadPause (backend/app/cli/iteration_coordinator.py)"]
    n6["_QueueCapabilityPause (backend/app/cli/iteration_coordinator.py)"]
    n7["_ReadPause (backend/app/cli/iteration_coordinator.py)"]
    n8["_RoutingContractPause (backend/app/cli/iteration_coordinator.py)"]
    n9["_ServerDataPause (backend/app/cli/iteration_coordinator.py)"]
    n10["_WritePause (backend/app/cli/iteration_coordinator.py)"]
    n11["_check_conflicting_reviewer_registration (backend/app/cli/iteration_coordinator.py)"]
    n12["_check_routing_preview (backend/app/cli/iteration_coordinator.py)"]
    n13["_feasibility_hold (backend/app/cli/iteration_coordinator.py)"]
    n14["_member_blocker (backend/app/cli/iteration_coordinator.py)"]
    n15["_PollEvidence.pm_access_hold (backend/app/cli/iteration_coordinator.py)"]
    n16["_queue_features (backend/app/cli/iteration_coordinator.py)"]
    n17["_reviewer_fingerprint (backend/app/cli/iteration_coordinator.py)"]
    n18["_routing_hold (backend/app/cli/iteration_coordinator.py)"]
    n19["_runtime_hold (backend/app/cli/iteration_coordinator.py)"]
    n20["_validate_member (backend/app/cli/iteration_coordinator.py)"]
    n21["_validate_pm_capabilities (backend/app/cli/iteration_coordinator.py)"]
    n22["Connection._exchange (backend/app/cli/iteration_coordinator.py)"]
    n0 --> n1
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
    n13 --> n0
    n14 --> n0
    n15 --> n0
    n16 --> n0
    n17 --> n0
    n18 --> n0
    n19 --> n0
    n20 --> n0
    n21 --> n0
    n22 --> n0
    click n0 "../modules/iteration_coordinator.md"
    click n2 "../modules/iteration_coordinator.md"
    click n3 "../modules/iteration_coordinator.md"
    click n4 "../modules/iteration_coordinator.md"
    click n5 "../modules/iteration_coordinator.md"
    click n6 "../modules/iteration_coordinator.md"
    click n7 "../modules/iteration_coordinator.md"
    click n8 "../modules/iteration_coordinator.md"
    click n9 "../modules/iteration_coordinator.md"
    click n10 "../modules/iteration_coordinator.md"
    click n11 "../modules/iteration_coordinator.md"
    click n12 "../modules/iteration_coordinator.md"
    click n13 "../modules/iteration_coordinator.md"
    click n14 "../modules/iteration_coordinator.md"
    click n15 "../modules/iteration_coordinator.md"
    click n16 "../modules/iteration_coordinator.md"
    click n17 "../modules/iteration_coordinator.md"
    click n18 "../modules/iteration_coordinator.md"
    click n19 "../modules/iteration_coordinator.md"
    click n20 "../modules/iteration_coordinator.md"
    click n21 "../modules/iteration_coordinator.md"
    click n22 "../modules/iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_coordinator](../modules/iteration_coordinator.md) | 6 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Exception` | — |
| Subclass | `_AccessPause` | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Subclass | `_CapabilityReadPause` | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Subclass | `_CapacityPause` | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Subclass | `_ProfileReadPause` | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Subclass | `_QueueCapabilityPause` | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Subclass | `_ReadPause` | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Subclass | `_RoutingContractPause` | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Subclass | `_ServerDataPause` | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Subclass | `_WritePause` | [iteration_coordinator](../modules/iteration_coordinator.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_check_conflicting_reviewer_registration` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `_check_routing_preview` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 3 |
| `_feasibility_hold` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 5 |
| `_member_blocker` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `_PollEvidence.pm_access_hold` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `_queue_features` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `_reviewer_fingerprint` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 3 |
| `_routing_hold` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 3 |
| `_runtime_hold` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `_validate_member` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `_validate_pm_capabilities` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `Connection._exchange` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |

> References: showing 12 of 23 logical references; 11 omitted by the 12-row generated summary limit.
