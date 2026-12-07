# NetworkAccess

**Location:** `backend/app/schemas/network_access.py:45`
**Kind:** Pydantic model
**Bases:** `NetworkAccessModel`
**Module:** [schemas_network_access](../modules/schemas_network_access.md)

## Description

The origin a remote host must use, and what it must trust and resolve.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `mode` | `Literal['loopback_only', 'lan', 'public']` | `mode` | Yes | No | — | — | — | — |
| `public_origin` | `str \| None` | `public_origin` | No | Yes | `None` | — | — | — |
| `host` | `str \| None` | `host` | No | Yes | `None` | — | — | — |
| `port` | `int \| None` | `port` | No | Yes | `None` | — | — | — |
| `summary` | `str` | `summary` | Yes | No | — | — | — | — |
| `certificate` | `NetworkAccessCertificate \| None` | `certificate` | No | Yes | `None` | — | — | — |
| `name_resolution_steps` | `list[NetworkAccessPlatformSteps]` | `name_resolution_steps` | No | No | factory: `list` | — | — | — |
| `trust_steps` | `list[NetworkAccessPlatformSteps]` | `trust_steps` | No | No | factory: `list` | — | — | — |
| `notes` | `list[str]` | `notes` | No | No | factory: `list` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["NetworkAccess (backend/app/schemas/network_access.py)"]
    n1["NetworkAccessModel (backend/app/schemas/network_access.py)"]
    n2["backend/app/schemas/agent_connect.py"]
    n3["backend/app/schemas/agent_team_setup.py"]
    n4["_configured_certificate (backend/app/services/network_access.py)"]
    n5["_name_resolution_steps (backend/app/services/network_access.py)"]
    n6["_trust_steps (backend/app/services/network_access.py)"]
    n7["build_network_access (backend/app/services/network_access.py)"]
    n8["read_public_certificate (backend/app/services/network_access.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/schemas_network_access.md"
    click n1 "../modules/schemas_network_access.md"
    click n2 "../modules/schemas_agent_connect.md"
    click n3 "../modules/agent_team_setup.md"
    click n4 "../modules/services_network_access.md"
    click n5 "../modules/services_network_access.md"
    click n6 "../modules/services_network_access.md"
    click n7 "../modules/services_network_access.md"
    click n8 "../modules/services_network_access.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_network_access](../modules/schemas_network_access.md) | 0 | `certificate`, `host`, `mode`, `name_resolution_steps`, `notes`, `port`, `public_origin`, `summary`, `trust_steps` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `NetworkAccessModel` | [schemas_network_access](../modules/schemas_network_access.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agent_connect` | import | [schemas_agent_connect](../modules/schemas_agent_connect.md) | — |
| `agent_team_setup` | import | [agent_team_setup](../modules/agent_team_setup.md) | — |
| `_configured_certificate` | type_reference | [services_network_access](../modules/services_network_access.md) | — |
| `_name_resolution_steps` | type_reference | [services_network_access](../modules/services_network_access.md) | — |
| `_trust_steps` | type_reference | [services_network_access](../modules/services_network_access.md) | — |
| `build_network_access` | call | [services_network_access](../modules/services_network_access.md) | 2 |
| `build_network_access` | type_reference | [services_network_access](../modules/services_network_access.md) | — |
| `read_public_certificate` | type_reference | [services_network_access](../modules/services_network_access.md) | — |
