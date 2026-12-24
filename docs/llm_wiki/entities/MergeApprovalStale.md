# MergeApprovalStale

**Location:** `backend/app/services/merge_approval_service.py:243`
**Kind:** Class
**Bases:** `PlanningConflict`
**Module:** [merge_approval_service](../modules/merge_approval_service.md)

## Description

A close refused because the approval no longer describes the work, with the next step when resubmitting is due.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(approval: TaskMergeApproval, reasons: list[str])` | — | — |
| `detail` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["MergeApprovalStale (backend/app/services/merge_approval_service.py)"]
    n1["PlanningConflict (backend/app/commands.py)"]
    n2["require_redeemable (backend/app/services/merge_approval_service.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/merge_approval_service.md"
    click n1 "../modules/commands.md"
    click n2 "../modules/merge_approval_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [merge_approval_service](../modules/merge_approval_service.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `PlanningConflict` | [commands](../modules/commands.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `require_redeemable` | call | [merge_approval_service](../modules/merge_approval_service.md) | 1 |
