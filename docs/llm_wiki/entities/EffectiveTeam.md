# EffectiveTeam

**Location:** `backend/app/services/operating_teams.py:30`
**Kind:** Class
**Bases:** —
**Module:** [services_operating_teams](../modules/services_operating_teams.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `EffectiveTeam` in `backend/app/services/operating_teams.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `team_id` | `int \| None` | *required* | — |
| `source` | `str` | *required* | — |
| `revision` | `str` | *required* | — |
| `required` | `bool` | *required* | — |
| `agent_ids` | `frozenset[int]` | `frozenset()` | — |
| `profile_ids` | `frozenset[int]` | `frozenset()` | — |
| `person_ids` | `frozenset[int]` | `frozenset()` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["EffectiveTeam (backend/app/services/operating_teams.py)"]
    n1["resolve_project_team (backend/app/services/operating_teams.py)"]
    n1 --> n0
    click n0 "../modules/services_operating_teams.md"
    click n1 "../modules/services_operating_teams.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [services_operating_teams](../modules/services_operating_teams.md) | 0 | `agent_ids`, `person_ids`, `profile_ids`, `required`, `revision`, `source`, `team_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `resolve_project_team` | call | [services_operating_teams](../modules/services_operating_teams.md) | 3 |
| `resolve_project_team` | type_reference | [services_operating_teams](../modules/services_operating_teams.md) | — |
