# TeamMemberProfileMergePreview

**Location:** `frontend/src/types/team.ts:91`
**Kind:** Interface
**Bases:** —
**Module:** [types_team](../modules/types_team.md)

## Description

Everything merging one profile into another would move, every conflict, and the revisions to apply it at.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `survivor_profile_id` | `number` | Yes | — | — |
| `survivor_name` | `string` | Yes | — | — |
| `source_profile_id` | `number` | Yes | — | — |
| `source_name` | `string` | Yes | — | — |
| `can_apply` | `boolean` | Yes | — | — |
| `conflicts` | `TeamMemberProfileMergeConflict[]` | Yes | — | — |
| `rows` | `{ id: number; iteration_id?: number \| null; iteration_name?: string \| null; name: string; availability_percent: number; vacations: number; adjustments: number }[]` | Yes | — | — |
| `actors` | `{ id: number; name: string; display_name: string; role: string; enabled: boolean; models: string[]; supplier_account_id?: number \| null; live_assignments: number }[]` | Yes | — | — |
| `tasks` | `{ id: number; title: string; status: string; iteration_id?: number \| null; references: ('owner' \| 'assignee' \| 'reviewer')[] }[]` | Yes | — | — |
| `tasks_total` | `number` | Yes | — | — |
| `tasks_truncated` | `boolean` | Yes | — | — |
| `owned_project_ids` | `number[]` | Yes | — | — |
| `owned_initiative_ids` | `number[]` | Yes | — | — |
| `absences` | `number` | Yes | — | — |
| `skills_added` | `string[]` | Yes | — | — |
| `skills_kept_on_merged_profile` | `string[]` | Yes | — | — |
| `assignment_modes_added` | `string[]` | Yes | — | — |
| `models_after` | `string[]` | Yes | — | — |
| `models_added` | `string[]` | Yes | — | — |
| `seed_key_moves` | `string \| null` | No | — | — |
| `merged_profiles_repointed` | `number[]` | Yes | — | — |
| `expected_revisions` | `Record<number, number>` | Yes | — | — |
| `preview_digest` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamMemberProfileMergePreview (frontend/src/types/team.ts)"]
    n1["frontend/src/components/team/ProfileMergeDialog.test.tsx"]
    n2["frontend/src/components/team/ProfileMergeDialog.tsx"]
    n3["frontend/src/services/teamService.contract.test.ts"]
    n4["frontend/src/services/teamService.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/types_team.md"
    click n1 "../modules/ProfileMergeDialog.test.md"
    click n2 "../modules/ProfileMergeDialog.md"
    click n3 "../modules/teamService.contract.test.md"
    click n4 "../modules/teamService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_team](../modules/types_team.md) | 0 | `absences`, `actors`, `assignment_modes_added`, `can_apply`, `conflicts`, `expected_revisions`, `merged_profiles_repointed`, `models_added`, `models_after`, `owned_initiative_ids`, `owned_project_ids`, `preview_digest` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ProfileMergeDialog.test` | import | [ProfileMergeDialog.test](../modules/ProfileMergeDialog.test.md) | — |
| `ProfileMergeDialog` | import | [ProfileMergeDialog](../modules/ProfileMergeDialog.md) | — |
| `teamService.contract.test` | import | [teamService.contract.test](../modules/teamService.contract.test.md) | — |
| `teamService` | import | [teamService](../modules/teamService.md) | — |
