# ProfileMergeRefused

**Location:** `backend/app/services/profile_merge_service.py:52`
**Kind:** Class
**Bases:** `PlanningConflict`
**Module:** [profile_merge_service](../modules/profile_merge_service.md)

## Description

A refused merge, or a write to a merged profile, with the facts the caller can act on.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(code: str, message: str, **extra: Any)` | — | — |
| `detail` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ProfileMergeRefused (backend/app/services/profile_merge_service.py)"]
    n1["PlanningConflict (backend/app/commands.py)"]
    n2["ProfileMergeService._profiles (backend/app/services/profile_merge_service.py)"]
    n3["ProfileMergeService.merge (backend/app/services/profile_merge_service.py)"]
    n4["refuse_merged_profile (backend/app/services/profile_merge_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/profile_merge_service.md"
    click n1 "../modules/commands.md"
    click n2 "../modules/profile_merge_service.md"
    click n3 "../modules/profile_merge_service.md"
    click n4 "../modules/profile_merge_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [profile_merge_service](../modules/profile_merge_service.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `PlanningConflict` | [commands](../modules/commands.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ProfileMergeService._profiles` | call | [profile_merge_service](../modules/profile_merge_service.md) | 1 |
| `ProfileMergeService.merge` | call | [profile_merge_service](../modules/profile_merge_service.md) | 3 |
| `refuse_merged_profile` | call | [profile_merge_service](../modules/profile_merge_service.md) | 1 |
