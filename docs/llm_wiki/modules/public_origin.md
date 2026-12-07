# public_origin Module

**Path:** `backend/app/utils/public_origin.py`

## Description

The external origin that client-facing links are generated against.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `get_settings` |
| `starlette.requests` | `Request` |
| `urllib.parse` | `urlsplit` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/routers/agent.py"]
    n2["backend/app/utils/public_origin.py"]
    n3["backend/tests/test_public_origin.py"]
    n1 --> n0
    n1 --> n2
    n2 --> n0
    n3 --> n0
    n3 --> n2
    click n0 "../modules/config.md"
    click n1 "../modules/routers_agent.md"
    click n2 "../modules/public_origin.md"
    click n3 "../modules/test_public_origin.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [routers_agent](../modules/routers_agent.md) |
| Inbound | [test_public_origin](../modules/test_public_origin.md) |
| Outbound | [config](../modules/config.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `configured_public_origin` | `() -> str \| None` | — | Return ``scheme://host[:port]`` from ``PUBLIC_BASE_URL``, or None when unset or unusable. |
| `external_server_url` | `(request: Request) -> str` | — | The origin clients should use to reach this server. |
