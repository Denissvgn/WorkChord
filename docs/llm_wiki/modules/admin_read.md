# admin_read Module

**Path:** `backend/app/admin_read.py`

## Description

The admin-read agent scope: admin reads with an agent's own key, redacted, never writes.

An owner or workspace admin grants ``admin:read`` to one agent actor. With it the
agent may send GET to the routes listed in ``ADMIN_READ_ROUTES`` and to nothing
else it could not already reach. It never satisfies a write, and it is not the
full ``admin`` scope. Each such read is recorded in the command audit, and its
JSON response passes through ``redact_admin_read`` before it leaves the server.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `internal_authority` |
| `app.config` | `get_settings` |
| `app.models.identity` | `CommandAudit`, `CommandAudit` |
| `json` | `json` |
| `re` | `re` |
| `starlette.types` | `ASGIApp`, `Message`, `Receive`, `Scope`, `Send` |
| `typing` | `Any` |
| `uuid` | `uuid4` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/admin_read.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/admin_read.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (13) |
| Outbound | `backend` (3) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [AdminReadRedactionMiddleware](../entities/AdminReadRedactionMiddleware.md) | 161 | — | Pass every admin:read response through ``redact_admin_read``. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `route_template` | `(request) -> str \| None` | — | The matched API route's path template below the API prefix, or None. |
| `admin_read_route` | `(authority, request) -> str \| None` | — | The route template when this request is an admin read by the scope, else None. |
| `secret_field_name` | `(name: str) -> bool` | — | — |
| `redact_text` | `(value: str) -> str` | — | — |
| `redact_admin_read` | `(value: Any) -> Any` | — | Return the payload without secret or credential material. |
| `_admin_read_request` | `(scope: Scope) -> bool` | — | — |
| `record_admin_read_grant` | `(db, actor_id: int, previous_scopes, scopes) -> None` | — | Audit a grant or revocation of admin:read on one actor, if this change is one. |
| `record_admin_read` | *(async)* `(db, authority, route: str, method: str = 'GET') -> None` | — | Audit one admin read by route template (never query values); REST and MCP share it. |
