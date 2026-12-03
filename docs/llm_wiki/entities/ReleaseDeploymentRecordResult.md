# ReleaseDeploymentRecordResult

**Location:** `backend/app/schemas/release.py:155`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_release](../modules/schemas_release.md)

## Description

The outcome of recording a deployment: a new event or the existing one.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `created` | `bool` | `created` | Yes | No | — | — | — | — |
| `deployment` | `ReleaseDeploymentResponse` | `deployment` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseDeploymentRecordResult (backend/app/schemas/release.py)"]
    n1["BaseModel"]
    n2["record_release_deployment (backend/app/mcp_agent_tools.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_release.md"
    click n2 "../modules/mcp_agent_tools.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_release](../modules/schemas_release.md) | 0 | `created`, `deployment` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `record_release_deployment` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
