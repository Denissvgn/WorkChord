# agent_connect Module

**Path:** `backend/app/schemas/agent_connect.py`

## Description

Secret-free connection hint for agents that do not yet hold a key.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.schemas.network_access` | `NetworkAccess` |
| `pydantic` | `BaseModel`, `ConfigDict` |
| `typing` | `Literal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/routers/agent_connect.py"]
    n1["backend/app/schemas/agent_connect.py"]
    n2["backend/app/schemas/network_access.py"]
    n0 --> n1
    n1 --> n2
    click n0 "../modules/routers_agent_connect.md"
    click n1 "../modules/schemas_agent_connect.md"
    click n2 "../modules/schemas_network_access.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [routers_agent_connect](../modules/routers_agent_connect.md) |
| Outbound | [schemas_network_access](../modules/schemas_network_access.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [AgentConnectModel](../entities/AgentConnectModel.md) | 11 | `BaseModel` | Reject undeclared fields so nothing extra is ever published here. |
| [AgentConnectCredential](../entities/AgentConnectCredential.md) | 17 | `AgentConnectModel` | Where an agent sends its key and where its runtime may read it from. |
| [AgentConnectRole](../entities/AgentConnectRole.md) | 28 | `AgentConnectModel` | The actor role and scopes an operator provisions for one role skill. |
| [AgentConnectAdminRead](../entities/AgentConnectAdminRead.md) | 38 | `AgentConnectModel` | The scope an owner may grant for redacted admin reads, and the MCP tools that use it. |
| [AgentConnectResponse](../entities/AgentConnectResponse.md) | 45 | `AgentConnectModel` | How to reach this server as an agent; never holds credentials or instance data. |
