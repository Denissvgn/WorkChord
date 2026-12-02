# ReleaseMoveRequest

**Location:** `frontend/src/types/release.ts:50`
**Kind:** Interface
**Bases:** —
**Module:** [types_release](../modules/types_release.md)

## Description

_Auto-generated from `ReleaseMoveRequest` in `frontend/src/types/release.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `target_project_id` | `number` | Yes | — | — |
| `expected_project_id` | `number \| null` | No | — | — |
| `unlink_task_ids` | `number[]` | No | — | — |
| `reason` | `string \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseMoveRequest (frontend/src/types/release.ts)"]
    n1["frontend/src/services/releaseService.ts"]
    n1 --> n0
    click n0 "../modules/types_release.md"
    click n1 "../modules/releaseService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_release](../modules/types_release.md) | 0 | `expected_project_id`, `reason`, `target_project_id`, `unlink_task_ids` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `releaseService` | import | [releaseService](../modules/releaseService.md) | — |
