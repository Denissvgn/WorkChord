# settings_read Module

**Path:** `backend/app/settings_read.py`

## Description

Read-only settings for people without the admin key.

Workspace members and trusted-local sessions may read the settings that explain
how the workspace behaves. Every change needs a workspace admin. Values that
are not secrets but are still sensitive are withheld from these readers:
endpoint URLs are reduced to their host, and the mail host and login, webhook
header values, and delivery response bodies and errors are left out. Secrets
are never returned to anyone; responses only say whether one is set.

## Imports

| Source | Symbols |
|--------|---------|
| `app.http_authority` | `require_workspace_admin` |
| `fastapi` | `Request` |
| `urllib.parse` | `urlsplit` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/http_authority.py"]
    n1["backend/app/mcp_agent_tools.py"]
    n2["backend/app/routers/email_settings.py"]
    n3["backend/app/routers/outbound_webhooks.py"]
    n4["backend/app/routers/scheduling_rules.py"]
    n5["backend/app/routers/system_settings.py"]
    n6["backend/app/settings_read.py"]
    n7["backend/tests/test_trusted_local_agent_authority.py"]
    n0 --> n6
    n1 --> n6
    n2 --> n6
    n3 --> n6
    n4 --> n6
    n5 --> n6
    n6 --> n0
    n7 --> n6
    click n0 "../modules/http_authority.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/routers_email_settings.md"
    click n3 "../modules/outbound_webhooks.md"
    click n4 "../modules/routers_scheduling_rules.md"
    click n5 "../modules/routers_system_settings.md"
    click n6 "../modules/settings_read.md"
    click n7 "../modules/test_trusted_local_agent_authority.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [http_authority](../modules/http_authority.md) |
| Inbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Inbound | [routers_email_settings](../modules/routers_email_settings.md) |
| Inbound | [outbound_webhooks](../modules/outbound_webhooks.md) |
| Inbound | [routers_scheduling_rules](../modules/routers_scheduling_rules.md) |
| Inbound | [routers_system_settings](../modules/routers_system_settings.md) |
| Inbound | [test_trusted_local_agent_authority](../modules/test_trusted_local_agent_authority.md) |
| Outbound | [http_authority](../modules/http_authority.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `settings_reader` | `(authority) -> bool` | — | Who may read settings without the admin key: a workspace member, or any trusted-local |
| `withholds` | `(authority) -> bool` | — | Whether a settings response must leave out sensitive values. |
| `host_only` | `(url: str \| None) -> str` | — | — |
| `require_settings_access` | *(async)* `(request: Request) -> None` | — | Let settings readers read; every other request needs a workspace admin. |
| `redact_system_settings` | `(response)` | — | — |
| `redact_email_settings` | `(response)` | — | — |
| `redact_webhook_target` | `(response)` | — | — |
| `redact_webhook_delivery` | `(response)` | — | — |
