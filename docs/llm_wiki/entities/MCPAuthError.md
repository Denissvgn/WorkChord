# MCPAuthError

**Location:** `backend/app/mcp_server.py:59`
**Kind:** Class
**Bases:** `PermissionError`
**Module:** [mcp_server](../modules/mcp_server.md)

## Description

Raised when MCP agent authentication fails.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["MCPAuthError (backend/app/mcp_server.py)"]
    n1["PermissionError"]
    n2["_admin_read_context (backend/app/mcp_server.py)"]
    n3["_agent_context (backend/app/mcp_server.py)"]
    n4["_authenticate_agent_key (backend/app/mcp_server.py)"]
    n5["MCPAgentKeyMiddleware.__call__ (backend/app/mcp_server.py)"]
    n6["test_a_refusal_unrelated_to_reading_keeps_its_envelope (backend/tests/test_agent_project_access_notice.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/mcp_server.md"
    click n2 "../modules/mcp_server.md"
    click n3 "../modules/mcp_server.md"
    click n4 "../modules/mcp_server.md"
    click n5 "../modules/mcp_server.md"
    click n6 "../modules/test_agent_project_access_notice.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [mcp_server](../modules/mcp_server.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `PermissionError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_admin_read_context` | call | [mcp_server](../modules/mcp_server.md) | 1 |
| `_agent_context` | call | [mcp_server](../modules/mcp_server.md) | 1 |
| `_authenticate_agent_key` | call | [mcp_server](../modules/mcp_server.md) | 3 |
| `MCPAgentKeyMiddleware.__call__` | call | [mcp_server](../modules/mcp_server.md) | 2 |
| `test_a_refusal_unrelated_to_reading_keeps_its_envelope` | call | [test_agent_project_access_notice](../modules/test_agent_project_access_notice.md) | 1 |
