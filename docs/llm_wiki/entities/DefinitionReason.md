# DefinitionReason

**Location:** `frontend/src/components/tasks/taskStateChip.ts:19`
**Kind:** Interface
**Bases:** —
**Module:** [taskStateChip](../modules/taskStateChip.md)

## Description

One failed definition criterion, worded by the server as the task's own readiness states it.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `key` | `string` | Yes | — | — |
| `label` | `string` | Yes | — | — |
| `reason` | `string` | Yes | — | — |
| `field` | `DefinitionField \| null` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DefinitionReason (frontend/src/components/tasks/taskStateChip.ts)"]
    n1["DefinitionReasonsChip (frontend/src/components/tasks/DefinitionReasonsChip.tsx)"]
    n2["definitionReasons (frontend/src/components/tasks/taskStateChip.ts)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/taskStateChip.md"
    click n1 "../modules/DefinitionReasonsChip.md"
    click n2 "../modules/taskStateChip.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [taskStateChip](../modules/taskStateChip.md) | 0 | `field`, `key`, `label`, `reason` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `DefinitionReasonsChip` | type_reference | [DefinitionReasonsChip](../modules/DefinitionReasonsChip.md) | — |
| `definitionReasons` | type_reference | [taskStateChip](../modules/taskStateChip.md) | — |
