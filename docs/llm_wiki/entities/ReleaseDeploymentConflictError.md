# ReleaseDeploymentConflictError

**Location:** `backend/app/services/release_deployment_service.py:27`
**Kind:** Class
**Bases:** `Exception`
**Module:** [release_deployment_service](../modules/release_deployment_service.md)

## Description

The deployment was already recorded with different facts.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseDeploymentConflictError (backend/app/services/release_deployment_service.py)"]
    n1["Exception"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["backend/app/routers/projects.py"]
    n4["ReleaseDeploymentService._replay (backend/app/services/release_deployment_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/release_deployment_service.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/projects.md"
    click n4 "../modules/release_deployment_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [release_deployment_service](../modules/release_deployment_service.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Exception` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `projects` | import | [projects](../modules/projects.md) | — |
| `ReleaseDeploymentService._replay` | call | [release_deployment_service](../modules/release_deployment_service.md) | 1 |
