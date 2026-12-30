# OperatingTeam

**Location:** `backend/app/models/operating_teams.py:11`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_operating_teams](../modules/models_operating_teams.md)

## Description

_Auto-generated from `OperatingTeam` in `backend/app/models/operating_teams.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(primary_key=True)` | — |
| `name` | `Mapped[str]` | `mapped_column(String(255))` | — |
| `version` | `Mapped[int]` | `mapped_column(server_default='1')` | — |
| `archived` | `Mapped[bool]` | `mapped_column(server_default=false())` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OperatingTeam (backend/app/models/operating_teams.py)"]
    n1["Base (backend/app/database.py)"]
    n2["_seed_operating_team (backend/app/cli/demo_workspace.py)"]
    n3["backend/app/models/__init__.py"]
    n4["backend/app/models/project.py"]
    n5["list_teams (backend/app/services/operating_teams.py)"]
    n6["OperatingTeamService.save (backend/app/services/operating_teams.py)"]
    n7["backend/app/services/team_transition.py"]
    n8["test_routing_hold_after_withdrawing_project_team_eligibility (backend/tests/test_iteration_coordinator.py)"]
    n9["test_lost_permissions_stop_the_next_write (backend/tests/test_iteration_saved_work_server.py)"]
    n10["test_bound_team_quota_revision_is_stable_and_tracks_coverage (backend/tests/test_reviewer_feasibility.py)"]
    n11["arrange (backend/tests/test_row_lock_races.py)"]
    n12["test_mapping_a_team_lets_new_rows_name_the_scope (backend/tests/test_row_lock_races.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/models_operating_teams.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/demo_workspace.md"
    click n3 "../modules/models___init__.md"
    click n4 "../modules/models_project.md"
    click n5 "../modules/services_operating_teams.md"
    click n6 "../modules/services_operating_teams.md"
    click n7 "../modules/team_transition.md"
    click n8 "../modules/test_iteration_coordinator.md"
    click n9 "../modules/test_iteration_saved_work_server.md"
    click n10 "../modules/test_reviewer_feasibility.md"
    click n11 "../modules/test_row_lock_races.md"
    click n12 "../modules/test_row_lock_races.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_operating_teams](../modules/models_operating_teams.md) | 0 | `archived`, `id`, `name`, `version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_seed_operating_team` | call | [demo_workspace](../modules/demo_workspace.md) | 1 |
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `project` | import | [models_project](../modules/models_project.md) | — |
| `list_teams` | type_reference | [services_operating_teams](../modules/services_operating_teams.md) | — |
| `OperatingTeamService.save` | call | [services_operating_teams](../modules/services_operating_teams.md) | 1 |
| `OperatingTeamService.save` | type_reference | [services_operating_teams](../modules/services_operating_teams.md) | — |
| `team_transition` | import | [team_transition](../modules/team_transition.md) | — |
| `test_routing_hold_after_withdrawing_project_team_eligibility` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_lost_permissions_stop_the_next_write` | call | [test_iteration_saved_work_server](../modules/test_iteration_saved_work_server.md) | 1 |
| `test_bound_team_quota_revision_is_stable_and_tracks_coverage` | call | [test_reviewer_feasibility](../modules/test_reviewer_feasibility.md) | 1 |
| `arrange` | call | [test_row_lock_races](../modules/test_row_lock_races.md) | 1 |
| `test_mapping_a_team_lets_new_rows_name_the_scope` | call | [test_row_lock_races](../modules/test_row_lock_races.md) | 1 |

> References: showing 12 of 15 logical references; 3 omitted by the 12-row generated summary limit.
