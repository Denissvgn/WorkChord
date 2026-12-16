# InitiativeUpdate

**Location:** `frontend/src/types/project.ts:39`
**Kind:** Interface
**Bases:** —
**Module:** [types_project](../modules/types_project.md)

## Description

_Auto-generated from `InitiativeUpdate` in `frontend/src/types/project.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `team_id` | `number` | No | — | — |
| `expected_team_revision` | `string` | No | — | — |
| `name` | `string` | No | — | — |
| `description` | `string \| null` | No | — | — |
| `owner_id` | `number \| null` | No | — | — |
| `owner_profile_id` | `number \| null` | No | — | — |
| `health` | `ProjectHealth` | No | — | — |
| `target_date` | `string \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["InitiativeUpdate (frontend/src/types/project.ts)"]
    n1["frontend/src/components/projects/InitiativeForm.tsx"]
    n2["frontend/src/services/projectService.ts"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_project.md"
    click n1 "../modules/InitiativeForm.md"
    click n2 "../modules/projectService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_project](../modules/types_project.md) | 0 | `description`, `expected_team_revision`, `health`, `name`, `owner_id`, `owner_profile_id`, `target_date`, `team_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `InitiativeForm` | import | [InitiativeForm](../modules/InitiativeForm.md) | — |
| `projectService` | import | [projectService](../modules/projectService.md) | — |
