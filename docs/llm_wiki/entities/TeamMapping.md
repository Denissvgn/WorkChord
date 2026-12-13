# TeamMapping

**Location:** `backend/app/schemas/operating_teams.py:85`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_operating_teams](../modules/schemas_operating_teams.md)

## Description

Only fill missing references. No actor, grant, account or credential payloads.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `dry_run` | `bool` | `dry_run` | No | No | `True` | — | — | — |
| `expected_digest` | `str \| None` | `expected_digest` | No | Yes | `None` | pattern='^[a-f0-9]{64}$' | — | — |
| `initiatives` | `dict[PositiveId, PositiveId]` | `initiatives` | No | No | factory: `dict` | max_length=100 | — | — |
| `projects` | `dict[PositiveId, PositiveId]` | `projects` | No | No | factory: `dict` | max_length=100 | — | — |
| `allocations` | `dict[PositiveId, ActorRef]` | `allocations` | No | No | factory: `dict` | max_length=100 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamMapping (backend/app/schemas/operating_teams.py)"]
    n1["BaseModel"]
    n2["map_existing (backend/app/routers/operating_teams.py)"]
    n3["TeamTransition.map_existing (backend/app/services/team_transition.py)"]
    n4["test_backfill_is_reviewed_restartable_and_never_guesses (backend/tests/test_operating_teams.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_operating_teams.md"
    click n2 "../modules/routers_operating_teams.md"
    click n3 "../modules/team_transition.md"
    click n4 "../modules/test_operating_teams.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_operating_teams](../modules/schemas_operating_teams.md) | 0 | `allocations`, `dry_run`, `expected_digest`, `initiatives`, `projects` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `map_existing` | type_reference | [routers_operating_teams](../modules/routers_operating_teams.md) | — |
| `TeamTransition.map_existing` | type_reference | [team_transition](../modules/team_transition.md) | — |
| `test_backfill_is_reviewed_restartable_and_never_guesses` | call | [test_operating_teams](../modules/test_operating_teams.md) | 1 |
