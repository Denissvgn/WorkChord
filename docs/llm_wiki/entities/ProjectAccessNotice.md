# ProjectAccessNotice

**Location:** `backend/app/schemas/project_access.py:10`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_project_access](../modules/schemas_project_access.md)

## Description

An agent on a managed workspace whose principal holds no project role.

Its project reads come back empty and project resources answer as not found
until a workspace owner or operator, or the project's manager, gives the
principal a role. The server never grants one by itself.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |
| `frozen` | `True` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `code` | `Literal['no_project_membership']` | `code` | Yes | No | — | — | — | — |
| `message` | `str` | `message` | Yes | No | — | — | — | — |
| `principal_id` | `int \| None` | `principal_id` | No | Yes | `None` | — | — | The principal that needs a project role. |
| `next_step` | `RefusalNextStep` | `next_step` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ProjectAccessNotice (backend/app/schemas/project_access.py)"]
    n1["BaseModel"]
    n2["backend/app/project_access.py"]
    n3["backend/app/schemas/agent.py"]
    n4["backend/app/schemas/agent_team_setup.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_project_access.md"
    click n2 "../modules/app_project_access.md"
    click n3 "../modules/schemas_agent.md"
    click n4 "../modules/agent_team_setup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_project_access](../modules/schemas_project_access.md) | 0 | `code`, `message`, `next_step`, `principal_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `project_access` | import | [app_project_access](../modules/app_project_access.md) | — |
| `agent` | import | [schemas_agent](../modules/schemas_agent.md) | — |
| `agent_team_setup` | import | [agent_team_setup](../modules/agent_team_setup.md) | — |
