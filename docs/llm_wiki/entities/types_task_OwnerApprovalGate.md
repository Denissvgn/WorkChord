# OwnerApprovalGate

**Location:** `frontend/src/types/task.ts:764`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

A prerequisite whose missing owner approval holds the start. Its facts are null when this caller cannot read it.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `task_id` | `number` | Yes | — | — |
| `title` | `string \| null` | No | — | — |
| `status` | `TaskStatus \| null` | No | — | — |
| `accepted` | `boolean \| null` | No | — | — |
| `can_record` | `boolean` | Yes | — | — |
| `record_blocker` | `'approval_recorder_required' \| 'approval_requires_leaf_work' \| null` | No | — | — |
| `record_commands` | `Record<string, string>` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OwnerApprovalGate (frontend/src/types/task.ts)"]
    n1["frontend/src/components/planning/PlanBlockersSection.test.tsx"]
    n2["frontend/src/components/planning/PlanOwnerApprovals.tsx"]
    n3["approvalWait (frontend/src/test/fixtures/ownerApproval.ts)"]
    n4["gateWait (frontend/src/test/fixtures/ownerApproval.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/PlanBlockersSection.test.md"
    click n2 "../modules/PlanOwnerApprovals.md"
    click n3 "../modules/fixtures_ownerApproval.md"
    click n4 "../modules/fixtures_ownerApproval.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `accepted`, `can_record`, `record_blocker`, `record_commands`, `status`, `task_id`, `title` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `PlanBlockersSection.test` | import | [PlanBlockersSection.test](../modules/PlanBlockersSection.test.md) | — |
| `PlanOwnerApprovals` | import | [PlanOwnerApprovals](../modules/PlanOwnerApprovals.md) | — |
| `approvalWait` | type_reference | [fixtures_ownerApproval](../modules/fixtures_ownerApproval.md) | — |
| `gateWait` | type_reference | [fixtures_ownerApproval](../modules/fixtures_ownerApproval.md) | — |
