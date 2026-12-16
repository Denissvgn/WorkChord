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
    n6["prepare (backend/tests/test_task_model_choice.py)"]
    n7["test_connected_pm_can_review_over_http_and_save_once_via_mcp (backend/tests/test_task_model_choice.py)"]
    n8["test_unassigned_choice_rechecks_quota_and_preserves_a_human (backend/tests/test_task_model_choice.py)"]
    n9["scripts/ci/serve_disposable_api.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/models_operating_teams.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/demo_workspace.md"
    click n3 "../modules/models___init__.md"
    click n4 "../modules/agent_work_service.md"
    click n5 "../modules/services_operating_teams.md"
    click n6 "../modules/test_task_model_choice.md"
    click n7 "../modules/test_task_model_choice.md"
    click n8 "../modules/test_task_model_choice.md"
    click n9 "../modules/serve_disposable_api.md"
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
| `prepare` | call | [test_task_model_choice](../modules/test_task_model_choice.md) | 1 |
| `test_connected_pm_can_review_over_http_and_save_once_via_mcp` | call | [test_task_model_choice](../modules/test_task_model_choice.md) | 1 |
| `test_unassigned_choice_rechecks_quota_and_preserves_a_human` | call | [test_task_model_choice](../modules/test_task_model_choice.md) | 1 |
| `serve_disposable_api` | import | [serve_disposable_api](../modules/serve_disposable_api.md) | — |
