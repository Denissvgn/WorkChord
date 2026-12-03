# ReleaseMoveCheckResponse

**Location:** `backend/app/schemas/release.py:130`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_release](../modules/schemas_release.md)

## Description

What a move would do, and every reason it would be refused, before anything changes.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `release_id` | `int` | `release_id` | Yes | No | — | — | — | — |
| `source_project_id` | `int` | `source_project_id` | Yes | No | — | — | — | — |
| `target_project_id` | `int` | `target_project_id` | Yes | No | — | — | — | — |
| `can_move` | `bool` | `can_move` | Yes | No | — | — | — | — |
| `authorized` | `bool` | `authorized` | Yes | No | — | — | — | — |
| `refusals` | `list[dict]` | `refusals` | No | No | factory: `list` | — | — | — |
| `incompatible_tasks` | `list[ReleaseMoveIncompatibleTask]` | `incompatible_tasks` | No | No | factory: `list` | — | — | — |
| `hidden_incompatible_task_count` | `int` | `hidden_incompatible_task_count` | No | No | `0` | — | — | — |
| `conflicting_release_ids` | `list[int]` | `conflicting_release_ids` | No | No | factory: `list` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseMoveCheckResponse (backend/app/schemas/release.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["check_release_move (backend/app/routers/projects.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_release.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/projects.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_release](../modules/schemas_release.md) | 0 | `authorized`, `can_move`, `conflicting_release_ids`, `hidden_incompatible_task_count`, `incompatible_tasks`, `refusals`, `release_id`, `source_project_id`, `target_project_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `check_release_move` | type_reference | [projects](../modules/projects.md) | — |
