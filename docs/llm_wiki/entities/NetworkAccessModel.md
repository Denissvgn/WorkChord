# NetworkAccessModel

**Location:** `backend/app/schemas/network_access.py:10`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_network_access](../modules/schemas_network_access.md)

## Description

Reject undeclared fields so nothing extra is ever published here.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |
| `frozen` | `True` | model_config |

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["NetworkAccessModel (backend/app/schemas/network_access.py)"]
    n1["BaseModel"]
    n2["NetworkAccess (backend/app/schemas/network_access.py)"]
    n3["NetworkAccessCertificate (backend/app/schemas/network_access.py)"]
    n4["NetworkAccessPlatformSteps (backend/app/schemas/network_access.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_network_access.md"
    click n2 "../modules/schemas_network_access.md"
    click n3 "../modules/schemas_network_access.md"
    click n4 "../modules/schemas_network_access.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_network_access](../modules/schemas_network_access.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
| Subclass | `NetworkAccess` | [schemas_network_access](../modules/schemas_network_access.md) |
| Subclass | `NetworkAccessCertificate` | [schemas_network_access](../modules/schemas_network_access.md) |
| Subclass | `NetworkAccessPlatformSteps` | [schemas_network_access](../modules/schemas_network_access.md) |
