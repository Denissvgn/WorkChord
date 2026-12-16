# TeamTransition

**Location:** `backend/app/services/team_transition.py:22`
**Kind:** Class
**Bases:** —
**Module:** [team_transition](../modules/team_transition.md)

## Description

_Auto-generated from `TeamTransition` in `backend/app/services/team_transition.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db)` | — | — |
| `map_existing` | *(async)* `(data: TeamMapping)` | `@atomic_command` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamTransition (backend/app/services/team_transition.py)"]
    n1["map_existing (backend/app/routers/operating_teams.py)"]
    n2["test_backfill_is_reviewed_restartable_and_never_guesses (backend/tests/test_operating_teams.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/team_transition.md"
    click n1 "../modules/routers_operating_teams.md"
    click n2 "../modules/test_operating_teams.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [team_transition](../modules/team_transition.md) | 2 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `map_existing` | call | [routers_operating_teams](../modules/routers_operating_teams.md) | 1 |
| `test_backfill_is_reviewed_restartable_and_never_guesses` | call | [test_operating_teams](../modules/test_operating_teams.md) | 1 |
