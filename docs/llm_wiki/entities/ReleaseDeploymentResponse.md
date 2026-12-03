# ReleaseDeploymentResponse

**Location:** `backend/app/schemas/release.py:135`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_release](../modules/schemas_release.md)

## Description

One recorded deployment of a release.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `from_attributes` | `True` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `release_id` | `int` | `release_id` | Yes | No | — | — | — | — |
| `project_id` | `int` | `project_id` | Yes | No | — | — | — | — |
| `deployment_key` | `str` | `deployment_key` | Yes | No | — | — | — | — |
| `environment` | `str` | `environment` | Yes | No | — | — | — | — |
| `source_revision` | `str` | `source_revision` | Yes | No | — | — | — | — |
| `deployed_at` | `datetime` | `deployed_at` | Yes | No | — | — | — | — |
| `downtime_seconds` | `Optional[int]` | `downtime_seconds` | No | Yes | `None` | — | — | — |
| `recovery_point_reference` | `Optional[str]` | `recovery_point_reference` | No | Yes | `None` | — | — | — |
| `acceptance_decision` | `str` | `acceptance_decision` | Yes | No | — | — | — | — |
| `receipt_digest` | `Optional[str]` | `receipt_digest` | No | Yes | `None` | — | — | — |
| `recorded_via` | `str` | `recorded_via` | Yes | No | — | — | — | — |
| `created_at` | `datetime` | `created_at` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseDeploymentResponse (backend/app/schemas/release.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["list_release_deployments (backend/app/routers/projects.py)"]
    n4["record_release_deployment (backend/app/routers/projects.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_release.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/projects.md"
    click n4 "../modules/projects.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_release](../modules/schemas_release.md) | 0 | `acceptance_decision`, `created_at`, `deployed_at`, `deployment_key`, `downtime_seconds`, `environment`, `id`, `project_id`, `receipt_digest`, `recorded_via`, `recovery_point_reference`, `release_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `list_release_deployments` | type_reference | [projects](../modules/projects.md) | — |
| `record_release_deployment` | type_reference | [projects](../modules/projects.md) | — |
