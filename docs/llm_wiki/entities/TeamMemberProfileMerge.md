# TeamMemberProfileMerge

**Location:** `backend/app/schemas/team.py:411`
**Kind:** Pydantic model
**Bases:** `PlanningInputRevisions`
**Module:** [schemas_team](../modules/schemas_team.md)

## Description

Operator request that merges a duplicate profile into this one, as previewed.

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `trim_reason` | field | reason | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `source_profile_id` | `int` | `source_profile_id` | Yes | No | — | gt=0 | — | — |
| `preview_digest` | `str` | `preview_digest` | Yes | No | — | max_length=128; min_length=16 | — | — |
| `reason` | `str` | `reason` | Yes | No | — | max_length=500; min_length=1 | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `trim_reason` | `(value: str) -> str` | `@field_validator('reason', mode='after')`, `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamMemberProfileMerge (backend/app/schemas/team.py)"]
    n1["PlanningInputRevisions (backend/app/schemas/planning_inputs.py)"]
    n2["merge_team_member_profile (backend/app/routers/team.py)"]
    n3["preview_team_member_profile_merge (backend/app/routers/team.py)"]
    n4["ProfileMergeService.merge (backend/app/services/profile_merge_service.py)"]
    n5["ProfileMergeService.preview (backend/app/services/profile_merge_service.py)"]
    n6["_request (backend/tests/test_profile_merge.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/schemas_team.md"
    click n1 "../modules/planning_inputs.md"
    click n2 "../modules/routers_team.md"
    click n3 "../modules/routers_team.md"
    click n4 "../modules/profile_merge_service.md"
    click n5 "../modules/profile_merge_service.md"
    click n6 "../modules/test_profile_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_team](../modules/schemas_team.md) | 1 | `preview_digest`, `reason`, `source_profile_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `PlanningInputRevisions` | [planning_inputs](../modules/planning_inputs.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `merge_team_member_profile` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `preview_team_member_profile_merge` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `ProfileMergeService.merge` | type_reference | [profile_merge_service](../modules/profile_merge_service.md) | — |
| `ProfileMergeService.preview` | type_reference | [profile_merge_service](../modules/profile_merge_service.md) | — |
| `_request` | call | [test_profile_merge](../modules/test_profile_merge.md) | 1 |
