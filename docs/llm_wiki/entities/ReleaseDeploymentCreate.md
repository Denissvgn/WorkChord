# ReleaseDeploymentCreate

**Location:** `backend/app/schemas/release.py:96`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_release](../modules/schemas_release.md)

## Description

The safe facts of one deployment of a release to one environment.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `aware_past_time` | field | deployed_at | after | — |
| `no_secret_markers` | field | recovery_point_reference | after | — |
| `receipt_matches_decision` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `environment` | `str` | `environment` | Yes | No | — | pattern=unknown (DEPLOYMENT_ENVIRONMENT_PATTERN) | — | — |
| `source_revision` | `str` | `source_revision` | Yes | No | — | pattern=unknown (SOURCE_REVISION_PATTERN) | — | — |
| `deployed_at` | `datetime` | `deployed_at` | Yes | No | — | — | — | — |
| `downtime_seconds` | `Optional[int]` | `downtime_seconds` | No | Yes | `None` | ge=0; le=unknown (MAX_DEPLOYMENT_DOWNTIME_SECONDS) | — | — |
| `recovery_point_reference` | `Optional[str]` | `recovery_point_reference` | No | Yes | `None` | pattern=unknown (RECOVERY_POINT_REFERENCE_PATTERN) | — | — |
| `acceptance_decision` | `Literal['accepted', 'blocked', 'not_run']` | `acceptance_decision` | Yes | No | — | — | — | — |
| `receipt_digest` | `Optional[str]` | `receipt_digest` | No | Yes | `None` | pattern=unknown (RECEIPT_DIGEST_PATTERN) | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `aware_past_time` | `(value: datetime) -> datetime` | `@field_validator('deployed_at')`, `@classmethod` | — |
| `no_secret_markers` | `(value: Optional[str]) -> Optional[str]` | `@field_validator('recovery_point_reference')`, `@classmethod` | — |
| `receipt_matches_decision` | `() -> 'ReleaseDeploymentCreate'` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseDeploymentCreate (backend/app/schemas/release.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["record_release_deployment (backend/app/routers/projects.py)"]
    n4["ReleaseDeploymentCreate.receipt_matches_decision (backend/app/schemas/release.py)"]
    n5["ReleaseDeploymentService._replay (backend/app/services/release_deployment_service.py)"]
    n6["ReleaseDeploymentService._same_deployment (backend/app/services/release_deployment_service.py)"]
    n7["ReleaseDeploymentService.record (backend/app/services/release_deployment_service.py)"]
    n8["backend/tests/test_release_deployments.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/schemas_release.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/projects.md"
    click n4 "../modules/schemas_release.md"
    click n5 "../modules/release_deployment_service.md"
    click n6 "../modules/release_deployment_service.md"
    click n7 "../modules/release_deployment_service.md"
    click n8 "../modules/test_release_deployments.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_release](../modules/schemas_release.md) | 3 | `acceptance_decision`, `deployed_at`, `downtime_seconds`, `environment`, `receipt_digest`, `recovery_point_reference`, `source_revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `record_release_deployment` | type_reference | [projects](../modules/projects.md) | — |
| `ReleaseDeploymentCreate.receipt_matches_decision` | type_reference | [schemas_release](../modules/schemas_release.md) | — |
| `ReleaseDeploymentService._replay` | type_reference | [release_deployment_service](../modules/release_deployment_service.md) | — |
| `ReleaseDeploymentService._same_deployment` | type_reference | [release_deployment_service](../modules/release_deployment_service.md) | — |
| `ReleaseDeploymentService.record` | type_reference | [release_deployment_service](../modules/release_deployment_service.md) | — |
| `test_release_deployments` | import | [test_release_deployments](../modules/test_release_deployments.md) | — |
