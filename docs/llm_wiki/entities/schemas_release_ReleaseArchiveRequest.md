# ReleaseArchiveRequest

**Location:** `backend/app/schemas/release.py:192`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_release](../modules/schemas_release.md)

## Description

Archive a historical release, keeping its links and history.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `reason` | `str` | `reason` | Yes | No | — | max_length=2000; min_length=1 | — | — |
| `superseded_by_release_id` | `Optional[int]` | `superseded_by_release_id` | No | Yes | `None` | ge=1 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseArchiveRequest (backend/app/schemas/release.py)"]
    n1["BaseModel"]
    n2["archive_release (backend/app/mcp_agent_tools.py)"]
    n3["archive_release (backend/app/routers/projects.py)"]
    n4["ReleaseService.archive (backend/app/services/release_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_release.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/projects.md"
    click n4 "../modules/release_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_release](../modules/schemas_release.md) | 0 | `reason`, `superseded_by_release_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `archive_release` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `archive_release` | type_reference | [projects](../modules/projects.md) | — |
| `ReleaseService.archive` | type_reference | [release_service](../modules/release_service.md) | — |
