# ReleaseMoveCheck

**Location:** `frontend/src/types/release.ts:89`
**Kind:** Interface
**Bases:** —
**Module:** [types_release](../modules/types_release.md)

## Description

_Auto-generated from `ReleaseMoveCheck` in `frontend/src/types/release.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `release_id` | `number` | Yes | — | — |
| `source_project_id` | `number` | Yes | — | — |
| `target_project_id` | `number` | Yes | — | — |
| `can_move` | `boolean` | Yes | — | — |
| `authorized` | `boolean` | Yes | — | — |
| `refusals` | `ReleaseMoveRefusal[]` | Yes | — | — |
| `incompatible_tasks` | `{ id: number; title: string; project_id?: number \| null }[]` | Yes | — | — |
| `hidden_incompatible_task_count` | `number` | No | — | — |
| `conflicting_release_ids` | `number[]` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseMoveCheck (frontend/src/types/release.ts)"]
    n1["frontend/src/services/releaseService.ts"]
    n1 --> n0
    click n0 "../modules/types_release.md"
    click n1 "../modules/releaseService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_release](../modules/types_release.md) | 0 | `authorized`, `can_move`, `conflicting_release_ids`, `hidden_incompatible_task_count`, `incompatible_tasks`, `refusals`, `release_id`, `source_project_id`, `target_project_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `releaseService` | import | [releaseService](../modules/releaseService.md) | — |
