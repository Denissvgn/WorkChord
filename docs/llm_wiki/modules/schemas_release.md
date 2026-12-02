# release Module

**Path:** `backend/app/schemas/release.py`

## Description

Release schemas.

## Imports

| Source | Symbols |
|--------|---------|
| `app.schemas.work_metrics` | `WorkMetricSummary` |
| `datetime` | `date`, `datetime` |
| `enum` | `Enum` |
| `pydantic` | `BaseModel`, `ConfigDict`, `Field` |
| `typing` | `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/mcp_agent_tools.py"]
    n1["backend/app/routers/projects.py"]
    n2["backend/app/schemas/__init__.py"]
    n3["backend/app/schemas/release.py"]
    n4["backend/app/schemas/work_metrics.py"]
    n5["backend/app/services/release_service.py"]
    n6["backend/tests/test_iteration_release.py"]
    n0 --> n3
    n0 --> n5
    n1 --> n3
    n1 --> n5
    n2 --> n3
    n3 --> n4
    n5 --> n3
    n6 --> n3
    click n0 "../modules/mcp_agent_tools.md"
    click n1 "../modules/projects.md"
    click n2 "../modules/schemas___init__.md"
    click n3 "../modules/schemas_release.md"
    click n4 "../modules/schemas_work_metrics.md"
    click n5 "../modules/release_service.md"
    click n6 "../modules/test_iteration_release.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Inbound | [projects](../modules/projects.md) |
| Inbound | [schemas___init__](../modules/schemas___init__.md) |
| Inbound | [release_service](../modules/release_service.md) |
| Inbound | [test_iteration_release](../modules/test_iteration_release.md) |
| Outbound | [schemas_work_metrics](../modules/schemas_work_metrics.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ReleaseStatus](../entities/schemas_release_ReleaseStatus.md) | Enum | 11 | `str`, `Enum` | Release lifecycle independent of task status. |
| [ReleaseTaskSummary](../entities/schemas_release_ReleaseTaskSummary.md) | Pydantic model | 20 | `BaseModel` | Compact task identity embedded in release responses. |
| [ReleaseCreate](../entities/ReleaseCreate.md) | Pydantic model | 33 | `BaseModel` | Schema for creating a release. |
| [ReleaseCreateRequest](../entities/schemas_release_ReleaseCreateRequest.md) | Pydantic model | 49 | `BaseModel` | API request for creating a project-scoped release. |
| [ReleaseUpdate](../entities/ReleaseUpdate.md) | Pydantic model | 64 | `BaseModel` | Schema for updating a release. |
| [ReleaseUpdateRequest](../entities/schemas_release_ReleaseUpdateRequest.md) | Pydantic model | 79 | `ReleaseUpdate` | API request for partially updating a release. |
| [ReleaseResponse](../entities/ReleaseResponse.md) | Pydantic model | 83 | `WorkMetricSummary` | Schema for release responses. |
