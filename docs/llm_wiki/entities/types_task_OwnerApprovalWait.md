# OwnerApprovalWait

**Location:** `frontend/src/types/task.ts:775`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

The start of this task is refused until these owner approvals are recorded.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `code` | `'owner_approval_required'` | Yes | — | — |
| `total` | `number` | Yes | — | — |
| `gates` | `OwnerApprovalGate[]` | Yes | — | — |
| `next_step` | `RefusalNextStep` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OwnerApprovalWait (frontend/src/types/task.ts)"]
    n1["approvalWait (frontend/src/test/fixtures/ownerApproval.ts)"]
    n2["frontend/src/types/iteration.ts"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/fixtures_ownerApproval.md"
    click n2 "../modules/types_iteration.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `code`, `gates`, `next_step`, `total` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `approvalWait` | type_reference | [fixtures_ownerApproval](../modules/fixtures_ownerApproval.md) | — |
| `iteration` | import | [types_iteration](../modules/types_iteration.md) | — |
