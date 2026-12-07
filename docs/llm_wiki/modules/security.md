# security Module

**Path:** `backend/app/security.py`

## Description

Shared request authorization helpers.

## Imports

| Source | Symbols |
|--------|---------|
| `app.config` | `get_settings` |
| `app.demo_mode` | `is_demo_admin_key` |
| `fastapi` | `Header`, `HTTPException`, `status`, `Request` |
| `secrets` | `secrets` |
| `typing` | `Annotated`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/security.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/security.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (10) |
| Outbound | `backend` (2) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `admin_api_key_is_valid` | `(api_key: Optional[str]) -> bool` | — | Return whether a provided admin API key matches configured settings. |
| `require_admin_api_key` | *(async)* `(api_key: Annotated[Optional[str], Header(alias=ADMIN_API_KEY_HEADER)] = None, request: Request = None) -> None` | — | Require the configured admin API key for control-plane API routes. |
