# OwnerApprovalGate

**Location:** `frontend/src/types/task.ts:762`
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
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `accepted`, `can_record`, `record_blocker`, `record_commands`, `status`, `task_id`, `title` |
