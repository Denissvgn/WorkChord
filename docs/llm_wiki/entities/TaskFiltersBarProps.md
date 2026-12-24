# TaskFiltersBarProps

**Location:** `frontend/src/components/tasks/TaskFiltersBar.tsx:36`
**Kind:** Interface
**Bases:** —
**Module:** [TaskFiltersBar](../modules/TaskFiltersBar.md)

## Description

_Auto-generated from `TaskFiltersBarProps` in `frontend/src/components/tasks/TaskFiltersBar.tsx`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `iterationId` | `number` | Yes | — | — |
| `filters` | `TaskFilters` | Yes | — | — |
| `onFiltersChange` | `(filters: TaskFilters) => void` | Yes | — | — |
| `optionFeedbackHost` | `HTMLElement \| null` | No | — | — |
| `agentFilter` | `{ value: string; options: string[]; onChange: (value: string) => void }` | No | — | — |
| `hideProject` | `boolean` | No | — | — |
| `showAll` | `boolean` | No | — | — |
| `onClear` | `() => void` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskFiltersBarProps (frontend/src/components/tasks/TaskFiltersBar.tsx)"]
    n1["TaskFiltersBar (frontend/src/components/tasks/TaskFiltersBar.tsx)"]
    n1 --> n0
    click n0 "../modules/TaskFiltersBar.md"
    click n1 "../modules/TaskFiltersBar.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [TaskFiltersBar](../modules/TaskFiltersBar.md) | 0 | `agentFilter`, `filters`, `hideProject`, `iterationId`, `onClear`, `onFiltersChange`, `optionFeedbackHost`, `showAll` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskFiltersBar` | type_reference | [TaskFiltersBar](../modules/TaskFiltersBar.md) | — |
