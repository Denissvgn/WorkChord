# OperatingTeamMember

**Location:** `backend/app/models/operating_teams.py:21`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_operating_teams](../modules/models_operating_teams.md)

## Description

_Auto-generated from `OperatingTeamMember` in `backend/app/models/operating_teams.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(primary_key=True)` | — |
| `team_id` | `Mapped[int]` | `mapped_column(ForeignKey('operating_teams.id', ondelete='RESTRICT'))` | — |
| `person_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('team_member_profiles.id', ondelete='RESTRICT'), index=True)` | — |
| `agent_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('agent_actors.id', ondelete='RESTRICT'), index=True)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OperatingTeamMember (backend/app/models/operating_teams.py)"]
    n1["Base (backend/app/database.py)"]
    n2["_seed_operating_team (backend/app/cli/demo_workspace.py)"]
    n3["backend/app/models/__init__.py"]
    n4["backend/app/services/agent_work_service.py"]
    n5["OperatingTeamService.save (backend/app/services/operating_teams.py)"]
    n6["test_routing_hold_after_withdrawing_project_team_eligibility (backend/tests/test_iteration_coordinator.py)"]
    n7["test_lost_permissions_stop_the_next_write (backend/tests/test_iteration_saved_work_server.py)"]
    n8["test_bound_team_quota_revision_is_stable_and_tracks_coverage (backend/tests/test_reviewer_feasibility.py)"]
    n9["arrange (backend/tests/test_row_lock_races.py)"]
    n10["test_mapping_a_team_lets_new_rows_name_the_scope (backend/tests/test_row_lock_races.py)"]
    n11["prepare (backend/tests/test_task_model_choice.py)"]
    n12["test_connected_pm_can_review_over_http_and_save_once_via_mcp (backend/tests/test_task_model_choice.py)"]
    n13["test_unassigned_choice_rechecks_quota_and_preserves_a_human (backend/tests/test_task_model_choice.py)"]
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
    n13 --> n0
    click n0 "../modules/models_operating_teams.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/demo_workspace.md"
    click n3 "../modules/models___init__.md"
    click n4 "../modules/agent_work_service.md"
    click n5 "../modules/services_operating_teams.md"
    click n6 "../modules/test_iteration_coordinator.md"
    click n7 "../modules/test_iteration_saved_work_server.md"
    click n8 "../modules/test_reviewer_feasibility.md"
    click n9 "../modules/test_row_lock_races.md"
    click n10 "../modules/test_row_lock_races.md"
    click n11 "../modules/test_task_model_choice.md"
    click n12 "../modules/test_task_model_choice.md"
    click n13 "../modules/test_task_model_choice.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_operating_teams](../modules/models_operating_teams.md) | 0 | `agent_id`, `id`, `person_id`, `team_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_seed_operating_team` | call | [demo_workspace](../modules/demo_workspace.md) | 2 |
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `agent_work_service` | import | [agent_work_service](../modules/agent_work_service.md) | — |
| `OperatingTeamService.save` | call | [services_operating_teams](../modules/services_operating_teams.md) | 1 |
| `test_routing_hold_after_withdrawing_project_team_eligibility` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_lost_permissions_stop_the_next_write` | call | [test_iteration_saved_work_server](../modules/test_iteration_saved_work_server.md) | 1 |
| `test_bound_team_quota_revision_is_stable_and_tracks_coverage` | call | [test_reviewer_feasibility](../modules/test_reviewer_feasibility.md) | 1 |
| `arrange` | call | [test_row_lock_races](../modules/test_row_lock_races.md) | 1 |
| `test_mapping_a_team_lets_new_rows_name_the_scope` | call | [test_row_lock_races](../modules/test_row_lock_races.md) | 1 |
| `prepare` | call | [test_task_model_choice](../modules/test_task_model_choice.md) | 1 |
| `test_connected_pm_can_review_over_http_and_save_once_via_mcp` | call | [test_task_model_choice](../modules/test_task_model_choice.md) | 1 |
| `test_unassigned_choice_rechecks_quota_and_preserves_a_human` | call | [test_task_model_choice](../modules/test_task_model_choice.md) | 1 |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.
