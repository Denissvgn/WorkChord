# NetworkAccessPlatformSteps

**Location:** `backend/app/schemas/network_access.py:38`
**Kind:** Pydantic model
**Bases:** `NetworkAccessModel`
**Module:** [schemas_network_access](../modules/schemas_network_access.md)

## Description

Short steps for one operating system or client runtime.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `platform` | `Literal['macos', 'linux', 'windows', 'node', 'python']` | `platform` | Yes | No | — | — | — | — |
| `steps` | `list[str]` | `steps` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["NetworkAccessPlatformSteps (backend/app/schemas/network_access.py)"]
    n1["NetworkAccessModel (backend/app/schemas/network_access.py)"]
    n2["_name_resolution_steps (backend/app/services/network_access.py)"]
    n3["_trust_steps (backend/app/services/network_access.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_network_access.md"
    click n1 "../modules/schemas_network_access.md"
    click n2 "../modules/services_network_access.md"
    click n3 "../modules/services_network_access.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_network_access](../modules/schemas_network_access.md) | 0 | `platform`, `steps` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `NetworkAccessModel` | [schemas_network_access](../modules/schemas_network_access.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_name_resolution_steps` | call | [services_network_access](../modules/services_network_access.md) | 3 |
| `_name_resolution_steps` | type_reference | [services_network_access](../modules/services_network_access.md) | — |
| `_trust_steps` | call | [services_network_access](../modules/services_network_access.md) | 5 |
| `_trust_steps` | type_reference | [services_network_access](../modules/services_network_access.md) | — |
