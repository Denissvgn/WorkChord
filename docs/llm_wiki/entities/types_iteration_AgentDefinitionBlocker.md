# AgentDefinitionBlocker

**Location:** `frontend/src/types/iteration.ts:91`
**Kind:** Interface
**Bases:** —
**Module:** [types_iteration](../modules/types_iteration.md)

## Description

_Auto-generated from `AgentDefinitionBlocker` in `frontend/src/types/iteration.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `task_id` | `number` | Yes | — | — |
| `task_title` | `string` | Yes | — | — |
| `criteria` | `Array<{ key: string; label: string; reason: string }>` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentDefinitionBlocker (frontend/src/types/iteration.ts)"]
    n1["PlanAgentDefinitionSection (frontend/src/components/planning/PlanAgentDefinitionSection.tsx)"]
    n1 --> n0
    click n0 "../modules/types_iteration.md"
    click n1 "../modules/PlanAgentDefinitionSection.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_iteration](../modules/types_iteration.md) | 0 | `criteria`, `task_id`, `task_title` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `PlanAgentDefinitionSection` | type_reference | [PlanAgentDefinitionSection](../modules/PlanAgentDefinitionSection.md) | — |
