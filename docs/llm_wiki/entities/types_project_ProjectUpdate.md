# ProjectUpdate

**Location:** `frontend/src/types/project.ts:100`
**Kind:** Interface
**Bases:** —
**Module:** [types_project](../modules/types_project.md)

## Description

_Auto-generated from `ProjectUpdate` in `frontend/src/types/project.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `team_override_id` | `number \| null` | No | — | — |
| `expected_team_revision` | `string` | No | — | — |
| `name` | `string` | No | — | — |
| `description` | `string \| null` | No | — | — |
| `status` | `ProjectStatus` | No | — | — |
| `health` | `ProjectHealth` | No | — | — |
| `owner_id` | `number \| null` | No | — | — |
| `owner_profile_id` | `number \| null` | No | — | — |
| `initiative_id` | `number \| null` | No | — | — |
| `start_date` | `string \| null` | No | — | — |
| `target_date` | `string \| null` | No | — | — |
| `completed_at` | `string \| null` | No | — | — |
| `sort_order` | `number` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ProjectUpdate (frontend/src/types/project.ts)"]
    n1["frontend/src/components/projects/ProjectForm.tsx"]
    n2["frontend/src/components/projects/ProjectHeaderFields.tsx"]
    n3["frontend/src/services/projectService.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/types_project.md"
    click n1 "../modules/ProjectForm.md"
    click n2 "../modules/ProjectHeaderFields.md"
    click n3 "../modules/projectService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_project](../modules/types_project.md) | 0 | `completed_at`, `description`, `expected_team_revision`, `health`, `initiative_id`, `name`, `owner_id`, `owner_profile_id`, `sort_order`, `start_date`, `status`, `target_date` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ProjectForm` | import | [ProjectForm](../modules/ProjectForm.md) | — |
| `ProjectHeaderFields` | import | [ProjectHeaderFields](../modules/ProjectHeaderFields.md) | — |
| `projectService` | import | [projectService](../modules/projectService.md) | — |
