# TeamMemberProfileMergePreview

**Location:** `backend/app/schemas/team.py:382`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_team](../modules/schemas_team.md)

## Description

Everything a merge would move, every conflict it finds, and the revisions to apply it at.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `survivor_profile_id` | `int` | `survivor_profile_id` | Yes | No | — | — | — | — |
| `survivor_name` | `str` | `survivor_name` | Yes | No | — | — | — | — |
| `source_profile_id` | `int` | `source_profile_id` | Yes | No | — | — | — | — |
| `source_name` | `str` | `source_name` | Yes | No | — | — | — | — |
| `can_apply` | `bool` | `can_apply` | Yes | No | — | — | — | — |
| `conflicts` | `list[TeamMemberProfileMergeConflict]` | `conflicts` | No | No | factory: `list` | — | — | — |
| `rows` | `list[TeamMemberProfileMergeRow]` | `rows` | No | No | factory: `list` | — | — | — |
| `actors` | `list[TeamMemberProfileMergeActor]` | `actors` | No | No | factory: `list` | — | — | — |
| `tasks` | `list[TeamMemberProfileMergeTask]` | `tasks` | No | No | factory: `list` | — | — | — |
| `tasks_total` | `int` | `tasks_total` | No | No | `0` | — | — | — |
| `tasks_truncated` | `bool` | `tasks_truncated` | No | No | `False` | — | — | — |
| `owned_project_ids` | `list[int]` | `owned_project_ids` | No | No | factory: `list` | — | — | — |
| `owned_initiative_ids` | `list[int]` | `owned_initiative_ids` | No | No | factory: `list` | — | — | — |
| `absences` | `int` | `absences` | No | No | `0` | — | — | — |
| `skills_added` | `list[str]` | `skills_added` | No | No | factory: `list` | — | — | — |
| `skills_kept_on_merged_profile` | `list[str]` | `skills_kept_on_merged_profile` | No | No | factory: `list` | — | — | — |
| `assignment_modes_added` | `list[str]` | `assignment_modes_added` | No | No | factory: `list` | — | — | — |
| `models_after` | `list[str]` | `models_after` | No | No | factory: `list` | — | — | — |
| `models_added` | `list[str]` | `models_added` | No | No | factory: `list` | — | — | — |
| `seed_key_moves` | `Optional[str]` | `seed_key_moves` | No | Yes | `None` | — | — | — |
| `merged_profiles_repointed` | `list[int]` | `merged_profiles_repointed` | No | No | factory: `list` | — | — | — |
| `expected_revisions` | `dict[int, int]` | `expected_revisions` | No | No | factory: `dict` | — | — | — |
| `preview_digest` | `str` | `preview_digest` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamMemberProfileMergePreview (backend/app/schemas/team.py)"]
    n1["BaseModel"]
    n2["preview_team_member_profile_merge (backend/app/routers/team.py)"]
    n3["ProfileMergeService.preview (backend/app/services/profile_merge_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_team.md"
    click n2 "../modules/routers_team.md"
    click n3 "../modules/profile_merge_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_team](../modules/schemas_team.md) | 0 | `absences`, `actors`, `assignment_modes_added`, `can_apply`, `conflicts`, `expected_revisions`, `merged_profiles_repointed`, `models_added`, `models_after`, `owned_initiative_ids`, `owned_project_ids`, `preview_digest` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `preview_team_member_profile_merge` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `ProfileMergeService.preview` | call | [profile_merge_service](../modules/profile_merge_service.md) | 1 |
| `ProfileMergeService.preview` | type_reference | [profile_merge_service](../modules/profile_merge_service.md) | — |
