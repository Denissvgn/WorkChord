# release_deployment_service Module

**Path:** `backend/app/services/release_deployment_service.py`

## Description

Record deployments of a release and the digest of their acceptance receipts.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `require_project` |
| `app.commands` | `commit_or_flush` |
| `app.models.release` | `Release`, `ReleaseDeployment` |
| `app.schemas.release` | `ReleaseDeploymentCreate` |
| `hashlib` | `sha256` |
| `sqlalchemy` | `select` |
| `sqlalchemy.exc` | `IntegrityError` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Optional`, `Sequence` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/authority.py"]
    n1["backend/app/commands.py"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["backend/app/models/release.py"]
    n4["backend/app/routers/projects.py"]
    n5["backend/app/schemas/release.py"]
    n6["backend/app/services/release_deployment_service.py"]
    n1 --> n0
    n2 --> n1
    n2 --> n5
    n2 --> n6
    n4 --> n5
    n4 --> n6
    n6 --> n0
    n6 --> n1
    n6 --> n3
    n6 --> n5
    click n0 "../modules/app_authority.md"
    click n1 "../modules/commands.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/models_release.md"
    click n4 "../modules/projects.md"
    click n5 "../modules/schemas_release.md"
    click n6 "../modules/release_deployment_service.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Inbound | [projects](../modules/projects.md) |
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [commands](../modules/commands.md) |
| Outbound | [models_release](../modules/models_release.md) |
| Outbound | [schemas_release](../modules/schemas_release.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ReleaseDeploymentConflictError](../entities/ReleaseDeploymentConflictError.md) | 27 | `Exception` | The deployment was already recorded with different facts. |
| [ReleaseDeploymentService](../entities/ReleaseDeploymentService.md) | 37 | — | Record and list the deployments of one release within its project. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `deployment_key` | `(environment: str, source_revision: str, deployed_at) -> str` | — | The stable identity of one deployment: where, what and when. |
