# ReleaseDeploymentService

**Location:** `backend/app/services/release_deployment_service.py:37`
**Kind:** Class
**Bases:** —
**Module:** [release_deployment_service](../modules/release_deployment_service.md)

## Description

Record and list the deployments of one release within its project.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db: AsyncSession)` | — | — |
| `_release` | *(async)* `(project_id: int, release_id: int) -> Optional[Release]` | — | — |
| `list_for_release` | *(async)* `(project_id: int, release_id: int) -> Optional[Sequence[ReleaseDeployment]]` | — | — |
| `_existing` | *(async)* `(release_id: int, key: str) -> Optional[ReleaseDeployment]` | — | — |
| `_same_deployment` | `(existing: ReleaseDeployment, data: ReleaseDeploymentCreate) -> bool` | `@staticmethod` | — |
| `_replay` | `(existing: ReleaseDeployment, data: ReleaseDeploymentCreate) -> tuple[ReleaseDeployment, bool]` | — | — |
| `record` | *(async)* `(project_id: int, release_id: int, data: ReleaseDeploymentCreate, *, recorded_via: str) -> Optional[tuple[ReleaseDeployment, bool]]` | — | Record one deployment, or return the one already recorded for it. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseDeploymentService (backend/app/services/release_deployment_service.py)"]
    n1["list_release_deployments (backend/app/mcp_agent_tools.py)"]
    n2["record_release_deployment (backend/app/mcp_agent_tools.py)"]
    n3["get_release_deployment_service (backend/app/routers/projects.py)"]
    n4["list_release_deployments (backend/app/routers/projects.py)"]
    n5["record_release_deployment (backend/app/routers/projects.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/release_deployment_service.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/projects.md"
    click n4 "../modules/projects.md"
    click n5 "../modules/projects.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [release_deployment_service](../modules/release_deployment_service.md) | 7 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `list_release_deployments` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `record_release_deployment` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_release_deployment_service` | call | [projects](../modules/projects.md) | 1 |
| `get_release_deployment_service` | type_reference | [projects](../modules/projects.md) | — |
| `list_release_deployments` | type_reference | [projects](../modules/projects.md) | — |
| `record_release_deployment` | type_reference | [projects](../modules/projects.md) | — |
