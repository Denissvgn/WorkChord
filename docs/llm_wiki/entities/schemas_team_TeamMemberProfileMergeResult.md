# TeamMemberProfileMergeResult

**Location:** `backend/app/schemas/team.py:373`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_team](../modules/schemas_team.md)

## Description

The surviving profile after a merge, the tombstone left behind and the audit record.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `survivor` | `TeamMemberProfileResponse` | `survivor` | Yes | No | — | — | — | — |
| `merged_profile_id` | `int` | `merged_profile_id` | Yes | No | — | — | — | — |
| `audit_id` | `int` | `audit_id` | Yes | No | — | — | — | — |
| `preview` | `TeamMemberProfileMergePreview` | `preview` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamMemberProfileMergeResult (backend/app/schemas/team.py)"]
    n1["BaseModel"]
    n2["merge_team_member_profile (backend/app/routers/team.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_team.md"
    click n2 "../modules/routers_team.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_team](../modules/schemas_team.md) | 0 | `audit_id`, `merged_profile_id`, `preview`, `survivor` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `merge_team_member_profile` | call | [routers_team](../modules/routers_team.md) | 1 |
| `merge_team_member_profile` | type_reference | [routers_team](../modules/routers_team.md) | — |
