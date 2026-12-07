# AgentConnectAdminRead

**Location:** `backend/app/schemas/agent_connect.py:36`
**Kind:** Pydantic model
**Bases:** `AgentConnectModel`
**Module:** [schemas_agent_connect](../modules/schemas_agent_connect.md)

## Description

The scope an owner may grant for redacted admin reads, and the MCP tools that use it.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `scope` | `str` | `scope` | Yes | No | — | — | — | — |
| `mcp_tools` | `list[str]` | `mcp_tools` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentConnectAdminRead (backend/app/schemas/agent_connect.py)"]
    n1["AgentConnectModel (backend/app/schemas/agent_connect.py)"]
    n2["get_agent_connect_hint (backend/app/routers/agent_connect.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_agent_connect.md"
    click n1 "../modules/schemas_agent_connect.md"
    click n2 "../modules/routers_agent_connect.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent_connect](../modules/schemas_agent_connect.md) | 0 | `mcp_tools`, `scope` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentConnectModel` | [schemas_agent_connect](../modules/schemas_agent_connect.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_agent_connect_hint` | call | [routers_agent_connect](../modules/routers_agent_connect.md) | 1 |
