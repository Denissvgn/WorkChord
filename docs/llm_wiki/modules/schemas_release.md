# release Module

**Path:** `backend/app/schemas/release.py`

## Description

Release schemas.

## Imports

| Source | Symbols |
|--------|---------|
| `app.schemas.work_metrics` | `WorkMetricSummary` |
| `datetime` | `date`, `datetime`, `timedelta`, `timezone` |
| `enum` | `Enum` |
| `pydantic` | `BaseModel`, `ConfigDict`, `Field`, `field_validator`, `model_validator` |
| `typing` | `Literal`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_release.py"]
    n1["backend/app/mcp_agent_tools.py"]
    n2["backend/app/routers/projects.py"]
    n3["backend/app/schemas/__init__.py"]
    n4["backend/app/schemas/release.py"]
    n5["backend/app/schemas/work_metrics.py"]
    n6["backend/app/services/release_deployment_service.py"]
    n7["backend/app/services/release_service.py"]
    n8["backend/tests/test_iteration_release.py"]
    n9["backend/tests/test_release_deployments.py"]
    n10["backend/tests/test_release_move_archive.py"]
    n11["backend/tests/test_server_features.py"]
    n0 --> n4
    n1 --> n4
    n1 --> n6
    n1 --> n7
    n2 --> n4
    n2 --> n6
    n2 --> n7
    n3 --> n4
    n4 --> n5
    n6 --> n4
    n7 --> n4
    n8 --> n0
    n8 --> n4
    n9 --> n1
    n9 --> n4
    n10 --> n1
    n10 --> n4
    n10 --> n7
    n11 --> n4
    click n0 "../modules/iteration_release.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/projects.md"
    click n3 "../modules/schemas___init__.md"
    click n4 "../modules/schemas_release.md"
    click n5 "../modules/schemas_work_metrics.md"
    click n6 "../modules/release_deployment_service.md"
    click n7 "../modules/release_service.md"
    click n8 "../modules/test_iteration_release.md"
    click n9 "../modules/test_release_deployments.md"
    click n10 "../modules/test_release_move_archive.md"
    click n11 "../modules/test_server_features.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_release](../modules/iteration_release.md) |
| Inbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Inbound | [projects](../modules/projects.md) |
| Inbound | [schemas___init__](../modules/schemas___init__.md) |
| Inbound | [release_deployment_service](../modules/release_deployment_service.md) |
| Inbound | [release_service](../modules/release_service.md) |
| Inbound | [test_iteration_release](../modules/test_iteration_release.md) |
| Inbound | [test_release_deployments](../modules/test_release_deployments.md) |
| Inbound | [test_release_move_archive](../modules/test_release_move_archive.md) |
| Inbound | [test_server_features](../modules/test_server_features.md) |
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
| [ReleaseDeploymentCreate](../entities/ReleaseDeploymentCreate.md) | Pydantic model | 96 | `BaseModel` | The safe facts of one deployment of a release to one environment. |
| [ReleaseDeploymentResponse](../entities/ReleaseDeploymentResponse.md) | Pydantic model | 135 | `BaseModel` | One recorded deployment of a release. |
| [ReleaseDeploymentRecordResult](../entities/ReleaseDeploymentRecordResult.md) | Pydantic model | 155 | `BaseModel` | The outcome of recording a deployment: a new event or the existing one. |
| [ReleaseHistoryEntryResponse](../entities/ReleaseHistoryEntryResponse.md) | Pydantic model | 162 | `BaseModel` | One recorded move or archive of a release. |
| [ReleaseMoveRequest](../entities/schemas_release_ReleaseMoveRequest.md) | Pydantic model | 179 | `BaseModel` | Move one release, with its ID and history, to another project. |
| [ReleaseArchiveRequest](../entities/schemas_release_ReleaseArchiveRequest.md) | Pydantic model | 192 | `BaseModel` | Archive a historical release, keeping its links and history. |
| [ReleaseMoveIncompatibleTask](../entities/ReleaseMoveIncompatibleTask.md) | Pydantic model | 201 | `BaseModel` | A linked task that cannot stay linked once the release moves. |
| [ReleaseMoveCheckResponse](../entities/ReleaseMoveCheckResponse.md) | Pydantic model | 209 | `BaseModel` | What a move would do, and every reason it would be refused, before anything changes. |
| [ReleaseResponse](../entities/ReleaseResponse.md) | Pydantic model | 224 | `WorkMetricSummary` | Schema for release responses. |
