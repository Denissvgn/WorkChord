# TaskMergeApprovalReceipt

**Location:** `frontend/src/types/task.ts:158`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

An independent approval of the exact submitted delivery that waits for its merge: accepted, awaiting merge.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `task_id` | `number` | Yes | — | — |
| `approver_kind` | `'agent' \| 'person' \| 'operator'` | Yes | — | — |
| `assignment_id` | `number \| null` | No | — | — |
| `actor_id` | `number \| null` | No | — | — |
| `principal_id` | `number \| null` | No | — | — |
| `override_reason` | `string \| null` | No | — | — |
| `state` | `'pending' \| 'closed' \| 'stale'` | Yes | — | — |
| `stale_reasons` | `string[]` | Yes | — | — |
| `next_step` | `RefusalNextStep \| null` | No | — | — |
| `close_ready` | `boolean` | Yes | — | — |
| `merge_hold` | `TaskMergeHold \| null` | No | — | — |
| `reviewed_task_version` | `number` | Yes | — | — |
| `brief_revision` | `number` | Yes | — | — |
| `artifact_revision` | `number` | Yes | — | — |
| `commit_sha` | `string \| null` | No | — | — |
| `pr_url` | `string \| null` | No | — | — |
| `hold_reason` | `string` | Yes | — | — |
| `created_at` | `string` | Yes | — | — |
| `closed_at` | `string \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `actor_id`, `approver_kind`, `artifact_revision`, `assignment_id`, `brief_revision`, `close_ready`, `closed_at`, `commit_sha`, `created_at`, `hold_reason`, `id`, `merge_hold` |
