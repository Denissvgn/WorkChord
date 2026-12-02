# ReleaseMoveRequest

**Location:** `backend/app/schemas/release.py:179`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_release](../modules/schemas_release.md)

## Description

Move one release, with its ID and history, to another project.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `target_project_id` | `int` | `target_project_id` | Yes | No | — | ge=1 | — | — |
| `expected_project_id` | `Optional[int]` | `expected_project_id` | No | Yes | `None` | ge=1 | — | — |
| `unlink_task_ids` | `list[int]` | `unlink_task_ids` | No | No | factory: `list` | max_length=500 | — | — |
| `reason` | `Optional[str]` | `reason` | No | Yes | `None` | max_length=2000 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseMoveRequest (backend/app/schemas/release.py)"]
    n1["BaseModel"]
    n2["check_release_move (backend/app/mcp_agent_tools.py)"]
    n3["move_release (backend/app/mcp_agent_tools.py)"]
    n4["check_release_move (backend/app/routers/projects.py)"]
    n5["move_release (backend/app/routers/projects.py)"]
    n6["ReleaseService._assess_move (backend/app/services/release_service.py)"]
    n7["ReleaseService.check_move (backend/app/services/release_service.py)"]
    n8["ReleaseService.move (backend/app/services/release_service.py)"]
    n9["test_a_move_check_counts_linked_tasks_the_caller_cannot_read (backend/tests/test_release_move_archive.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/schemas_release.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/mcp_agent_tools.md"
    click n4 "../modules/projects.md"
    click n5 "../modules/projects.md"
    click n6 "../modules/release_service.md"
    click n7 "../modules/release_service.md"
    click n8 "../modules/release_service.md"
    click n9 "../modules/test_release_move_archive.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_release](../modules/schemas_release.md) | 0 | `expected_project_id`, `reason`, `target_project_id`, `unlink_task_ids` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `check_release_move` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `move_release` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `check_release_move` | call | [projects](../modules/projects.md) | 1 |
| `move_release` | type_reference | [projects](../modules/projects.md) | — |
| `ReleaseService._assess_move` | type_reference | [release_service](../modules/release_service.md) | — |
| `ReleaseService.check_move` | type_reference | [release_service](../modules/release_service.md) | — |
| `ReleaseService.move` | type_reference | [release_service](../modules/release_service.md) | — |
| `test_a_move_check_counts_linked_tasks_the_caller_cannot_read` | call | [test_release_move_archive](../modules/test_release_move_archive.md) | 1 |
