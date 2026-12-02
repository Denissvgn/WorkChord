# ReleaseResponse

**Location:** `backend/app/schemas/release.py:224`
**Kind:** Class
**Bases:** `WorkMetricSummary`
**Module:** [schemas_release](../modules/schemas_release.md)

## Description

Schema for release responses.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `from_attributes` | `True` | model_config |

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `total_tasks` | `int` | `0` | — |
| `completed_tasks` | `int` | `0` | — |
| `overdue_tasks` | `int` | `0` | — |
| `target_overflow_tasks` | `int` | `0` | — |
| `id` | `int` | *required* | — |
| `project_id` | `int` | *required* | — |
| `name` | `str` | *required* | — |
| `description` | `Optional[str]` | `None` | — |
| `status` | `str` | *required* | — |
| `target_date` | `Optional[date]` | `None` | — |
| `shipped_at` | `Optional[datetime]` | `None` | — |
| `version` | `Optional[str]` | `None` | — |
| `environment` | `Optional[str]` | `None` | — |
| `task_ids` | `list[int]` | *required* | — |
| `tasks` | `list[ReleaseTaskSummary]` | *required* | — |
| `deployments` | `list[ReleaseDeploymentResponse]` | *required* | — |
| `created_at` | `datetime` | *required* | — |
| `updated_at` | `datetime` | *required* | — |
| `archived_at` | `Optional[datetime]` | `None` | — |
| `archive_reason` | `Optional[str]` | `None` | — |
| `archived_by_principal_id` | `Optional[int]` | `None` | — |
| `superseded_by_release_id` | `Optional[int]` | `None` | — |
| `is_eligible` | `bool` | `True` | — |
| `history` | `list[ReleaseHistoryEntryResponse]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseResponse (backend/app/schemas/release.py)"]
    n1["WorkMetricSummary (backend/app/schemas/work_metrics.py)"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["archive_release (backend/app/routers/projects.py)"]
    n4["create_project_release (backend/app/routers/projects.py)"]
    n5["get_project_release_by_version (backend/app/routers/projects.py)"]
    n6["get_release (backend/app/routers/projects.py)"]
    n7["list_project_releases (backend/app/routers/projects.py)"]
    n8["move_release (backend/app/routers/projects.py)"]
    n9["update_release (backend/app/routers/projects.py)"]
    n10["backend/app/schemas/__init__.py"]
    n11["backend/tests/test_server_features.py"]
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
    click n0 "../modules/schemas_release.md"
    click n1 "../modules/schemas_work_metrics.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/projects.md"
    click n4 "../modules/projects.md"
    click n5 "../modules/projects.md"
    click n6 "../modules/projects.md"
    click n7 "../modules/projects.md"
    click n8 "../modules/projects.md"
    click n9 "../modules/projects.md"
    click n10 "../modules/schemas___init__.md"
    click n11 "../modules/test_server_features.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_release](../modules/schemas_release.md) | 0 | `archive_reason`, `archived_at`, `archived_by_principal_id`, `completed_tasks`, `created_at`, `deployments`, `description`, `environment`, `history`, `id`, `is_eligible`, `name` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `WorkMetricSummary` | [schemas_work_metrics](../modules/schemas_work_metrics.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `archive_release` | type_reference | [projects](../modules/projects.md) | — |
| `create_project_release` | type_reference | [projects](../modules/projects.md) | — |
| `get_project_release_by_version` | type_reference | [projects](../modules/projects.md) | — |
| `get_release` | type_reference | [projects](../modules/projects.md) | — |
| `list_project_releases` | type_reference | [projects](../modules/projects.md) | — |
| `move_release` | type_reference | [projects](../modules/projects.md) | — |
| `update_release` | type_reference | [projects](../modules/projects.md) | — |
| `__init__` | import | [schemas___init__](../modules/schemas___init__.md) | — |
| `test_server_features` | import | [test_server_features](../modules/test_server_features.md) | — |
