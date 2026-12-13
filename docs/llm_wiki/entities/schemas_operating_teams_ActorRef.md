# ActorRef

**Location:** `backend/app/schemas/operating_teams.py:9`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_operating_teams](../modules/schemas_operating_teams.md)

## Description

_Auto-generated from `ActorRef` in `backend/app/schemas/operating_teams.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |
| `frozen` | `True` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `kind` | `Literal['person', 'agent']` | `kind` | Yes | No | — | — | — | — |
| `id` | `int` | `id` | Yes | No | — | gt=0; strict=True | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ActorRef (backend/app/schemas/operating_teams.py)"]
    n1["BaseModel"]
    n2["DirectoryActor (backend/app/schemas/operating_teams.py)"]
    n3["_ref (backend/app/services/operating_teams.py)"]
    n4["actor_directory (backend/app/services/operating_teams.py)"]
    n5["require_capacity_profile (backend/app/services/operating_teams.py)"]
    n6["test_backfill_is_reviewed_restartable_and_never_guesses (backend/tests/test_operating_teams.py)"]
    n7["test_directory_visibility_and_reuse (backend/tests/test_operating_teams.py)"]
    n8["test_scope_and_imports (backend/tests/test_operating_teams.py)"]
    n9["test_shared_profile_never_grants_sibling_membership (backend/tests/test_operating_teams.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/schemas_operating_teams.md"
    click n2 "../modules/schemas_operating_teams.md"
    click n3 "../modules/services_operating_teams.md"
    click n4 "../modules/services_operating_teams.md"
    click n5 "../modules/services_operating_teams.md"
    click n6 "../modules/test_operating_teams.md"
    click n7 "../modules/test_operating_teams.md"
    click n8 "../modules/test_operating_teams.md"
    click n9 "../modules/test_operating_teams.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_operating_teams](../modules/schemas_operating_teams.md) | 0 | `id`, `kind` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
| Subclass | `DirectoryActor` | [schemas_operating_teams](../modules/schemas_operating_teams.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_ref` | call | [services_operating_teams](../modules/services_operating_teams.md) | 2 |
| `_ref` | type_reference | [services_operating_teams](../modules/services_operating_teams.md) | — |
| `actor_directory` | call | [services_operating_teams](../modules/services_operating_teams.md) | 1 |
| `require_capacity_profile` | call | [services_operating_teams](../modules/services_operating_teams.md) | 1 |
| `test_backfill_is_reviewed_restartable_and_never_guesses` | call | [test_operating_teams](../modules/test_operating_teams.md) | 1 |
| `test_directory_visibility_and_reuse` | call | [test_operating_teams](../modules/test_operating_teams.md) | 3 |
| `test_scope_and_imports` | call | [test_operating_teams](../modules/test_operating_teams.md) | 1 |
| `test_shared_profile_never_grants_sibling_membership` | call | [test_operating_teams](../modules/test_operating_teams.md) | 1 |
