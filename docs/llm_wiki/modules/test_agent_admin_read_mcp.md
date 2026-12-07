# test_agent_admin_read_mcp Module

**Path:** `backend/tests/test_agent_admin_read_mcp.py`

## Description

The admin:read MCP tools: the same authority, redaction and audit as the REST admin reads.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_server` |
| `app.admin_read` | `ADMIN_READ_AUDIT_ACTION`, `ADMIN_READ_SCOPE` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentActor` |
| `app.models.identity` | `CommandAudit` |
| `app.routers.agent_connect` | `ADMIN_READ_MCP_TOOLS` |
| `httpx` | `httpx` |
| `json` | `json` |
| `mcp.server.fastmcp.exceptions` | `ToolError` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_agent_admin_read` | `SEEDED_SECRETS`, `agent_client`, `create_agent`, `key_client`, `seed_reads`, `seeded_secret_settings` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/admin_read.py"]
    n1["backend/app/main.py"]
    n2["backend/app/mcp_server.py"]
    n3["backend/app/models/agent.py"]
    n4["backend/app/models/identity.py"]
    n5["backend/app/routers/agent_connect.py"]
    n6["backend/tests/test_agent_admin_read.py"]
    n7["backend/tests/test_agent_admin_read_mcp.py"]
    n8["backend/tests/test_delivery_scenarios.py"]
    n9["backend/tests/test_managed_authority.py"]
    n0 --> n4
    n1 --> n0
    n1 --> n2
    n1 --> n5
    n2 --> n0
    n2 --> n3
    n5 --> n0
    n6 --> n0
    n6 --> n1
    n6 --> n3
    n6 --> n4
    n6 --> n8
    n6 --> n9
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n6
    n7 --> n8
    n7 --> n9
    n8 --> n1
    n9 --> n1
    n9 --> n3
    n9 --> n4
    n9 --> n8
    click n0 "../modules/admin_read.md"
    click n1 "../modules/app_main.md"
    click n2 "../modules/mcp_server.md"
    click n3 "../modules/models_agent.md"
    click n4 "../modules/models_identity.md"
    click n5 "../modules/routers_agent_connect.md"
    click n6 "../modules/test_agent_admin_read.md"
    click n7 "../modules/test_agent_admin_read_mcp.md"
    click n8 "../modules/test_delivery_scenarios.md"
    click n9 "../modules/test_managed_authority.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [admin_read](../modules/admin_read.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [mcp_server](../modules/mcp_server.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [routers_agent_connect](../modules/routers_agent_connect.md) |
| Outbound | [test_agent_admin_read](../modules/test_agent_admin_read.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `mcp_store` | `(managed_store)` | `@pytest.fixture` | — |
| `call` | *(async)* `(name, key, **arguments)` | — | — |
| `http_read` | *(async)* `(key, path)` | — | — |
| `audited_reads` | *(async)* `(factory)` | — | — |
| `test_the_tools_are_listed_read_only_and_describe_what_is_redacted` | *(async)* `()` | — | — |
| `test_an_agent_with_the_scope_gets_the_same_redacted_content_as_the_http_reads` | *(async)* `(mcp_store, seeded_secret_settings)` | — | — |
| `test_a_seeded_secret_never_appears_in_a_tool_result` | *(async)* `(mcp_store, seeded_secret_settings)` | — | — |
| `test_a_tool_without_the_scope_is_refused_naming_it` | *(async)* `(mcp_store)` | — | — |
| `test_an_invalid_key_is_refused` | *(async)* `(mcp_store)` | — | — |
| `test_each_call_is_audited_by_route_and_a_refusal_is_not` | *(async)* `(mcp_store)` | — | — |
| `test_the_scope_is_checked_on_every_call` | *(async)* `(mcp_store)` | — | — |
| `test_the_tools_change_nothing` | *(async)* `(mcp_store)` | — | — |
| `test_the_connect_document_lists_the_scope_and_its_tools` | *(async)* `()` | — | — |
