# network_access Module

**Path:** `backend/app/schemas/network_access.py`

## Description

Secret-free description of how a remote host reaches this server.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `pydantic` | `BaseModel`, `ConfigDict`, `Field`, `model_validator` |
| `re` | `re` |
| `typing` | `Any`, `Literal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/schemas/agent_connect.py"]
    n1["backend/app/schemas/agent_team_setup.py"]
    n2["backend/app/schemas/network_access.py"]
    n3["backend/app/services/network_access.py"]
    n0 --> n2
    n1 --> n2
    n3 --> n2
    click n0 "../modules/schemas_agent_connect.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/schemas_network_access.md"
    click n3 "../modules/services_network_access.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [schemas_agent_connect](../modules/schemas_agent_connect.md) |
| Inbound | [agent_team_setup](../modules/agent_team_setup.md) |
| Inbound | [services_network_access](../modules/services_network_access.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [NetworkAccessModel](../entities/NetworkAccessModel.md) | 10 | `BaseModel` | Reject undeclared fields so nothing extra is ever published here. |
| [NetworkAccessCertificate](../entities/NetworkAccessCertificate.md) | 16 | `NetworkAccessModel` | Public certificate facts only; a private key is never read or exposed. |
| [NetworkAccessPlatformSteps](../entities/schemas_network_access_NetworkAccessPlatformSteps.md) | 38 | `NetworkAccessModel` | Short steps for one operating system or client runtime. |
| [NetworkAccess](../entities/schemas_network_access_NetworkAccess.md) | 45 | `NetworkAccessModel` | The origin a remote host must use, and what it must trust and resolve. |
