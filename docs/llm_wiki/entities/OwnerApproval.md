# OwnerApproval

**Location:** `frontend/src/components/tasks/ownerApproval.ts:30`
**Kind:** Interface
**Bases:** —
**Module:** [tasks_ownerApproval](../modules/tasks_ownerApproval.md)

## Description

_Auto-generated from `OwnerApproval` in `frontend/src/components/tasks/ownerApproval.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `gate` | `'canceled' \| 'recorded' \| 'earlier' \| 'summary' \| 'missing' \| null` | Yes | — | — |
| `waiting` | `{ total: number; gates: WaitingGate[] } \| null` | Yes | — | — |
| `checking` | `boolean` | Yes | — | — |
| `unread` | `boolean` | Yes | — | — |
| `outOfDate` | `boolean` | Yes | — | — |
| `retrying` | `boolean` | Yes | — | — |
| `retry` | `() => void` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OwnerApproval (frontend/src/components/tasks/ownerApproval.ts)"]
    n1["useOwnerApproval (frontend/src/components/tasks/ownerApproval.ts)"]
    n2["OwnerApprovalNotice (frontend/src/components/tasks/OwnerApprovalNotice.tsx)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/tasks_ownerApproval.md"
    click n1 "../modules/tasks_ownerApproval.md"
    click n2 "../modules/OwnerApprovalNotice.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [tasks_ownerApproval](../modules/tasks_ownerApproval.md) | 0 | `checking`, `gate`, `outOfDate`, `retry`, `retrying`, `unread`, `waiting` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `useOwnerApproval` | type_reference | [tasks_ownerApproval](../modules/tasks_ownerApproval.md) | — |
| `OwnerApprovalNotice` | type_reference | [OwnerApprovalNotice](../modules/OwnerApprovalNotice.md) | — |
