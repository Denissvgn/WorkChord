# TeamMemberProfileMergeResult

**Location:** `frontend/src/types/team.ts:117`
**Kind:** Interface
**Bases:** —
**Module:** [types_team](../modules/types_team.md)

## Description

_Auto-generated from `TeamMemberProfileMergeResult` in `frontend/src/types/team.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `survivor` | `TeamMemberProfile` | Yes | — | — |
| `merged_profile_id` | `number` | Yes | — | — |
| `audit_id` | `number` | Yes | — | — |
| `preview` | `TeamMemberProfileMergePreview` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamMemberProfileMergeResult (frontend/src/types/team.ts)"]
    n1["frontend/src/components/team/ProfileMergeDialog.tsx"]
    n2["frontend/src/services/teamService.ts"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_team.md"
    click n1 "../modules/ProfileMergeDialog.md"
    click n2 "../modules/teamService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_team](../modules/types_team.md) | 0 | `audit_id`, `merged_profile_id`, `preview`, `survivor` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ProfileMergeDialog` | import | [ProfileMergeDialog](../modules/ProfileMergeDialog.md) | — |
| `teamService` | import | [teamService](../modules/teamService.md) | — |
