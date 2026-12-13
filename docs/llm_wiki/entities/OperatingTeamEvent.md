# OperatingTeamEvent

**Location:** `backend/app/models/operating_teams.py:35`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_operating_teams](../modules/models_operating_teams.md)

## Description

_Auto-generated from `OperatingTeamEvent` in `backend/app/models/operating_teams.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(primary_key=True)` | — |
| `team_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('operating_teams.id', ondelete='RESTRICT'))` | — |
| `version` | `Mapped[int]` | *required* | — |
| `principal_id` | `Mapped[int \| None]` | *required* | — |
| `actor_id` | `Mapped[int \| None]` | *required* | — |
| `correlation_id` | `Mapped[str]` | `mapped_column(String(255))` | — |
| `reason` | `Mapped[str \| None]` | `mapped_column(String(1024))` | — |
| `snapshot` | `Mapped[dict]` | `mapped_column(JSON)` | — |
| `usable` | `Mapped[bool]` | *required* | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OperatingTeamEvent (backend/app/models/operating_teams.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["OperatingTeamService.save (backend/app/services/operating_teams.py)"]
    n4["TeamTransition.map_existing (backend/app/services/team_transition.py)"]
    n5["backend/tests/test_operating_teams.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/models_operating_teams.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/services_operating_teams.md"
    click n4 "../modules/team_transition.md"
    click n5 "../modules/test_operating_teams.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_operating_teams](../modules/models_operating_teams.md) | 0 | `actor_id`, `correlation_id`, `created_at`, `id`, `principal_id`, `reason`, `snapshot`, `team_id`, `usable`, `version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `OperatingTeamService.save` | call | [services_operating_teams](../modules/services_operating_teams.md) | 1 |
| `TeamTransition.map_existing` | call | [team_transition](../modules/team_transition.md) | 1 |
| `test_operating_teams` | import | [test_operating_teams](../modules/test_operating_teams.md) | — |
