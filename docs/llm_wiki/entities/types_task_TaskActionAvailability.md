# TaskActionAvailability

**Location:** `frontend/src/types/task.ts:671`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

_Auto-generated from `TaskActionAvailability` in `frontend/src/types/task.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `action` | `string` | Yes | — | — |
| `allowed` | `boolean` | Yes | — | — |
| `blockers` | `{ code: string; message: string; next_step?: RefusalNextStep \| null; root_blocker?: RootBlocker \| null }[]` | Yes | — | — |
| `holds_for_merge` | `boolean` | No | — | — |
| `merge_hold` | `TaskMergeHold \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `action`, `allowed`, `blockers`, `holds_for_merge`, `merge_hold` |
