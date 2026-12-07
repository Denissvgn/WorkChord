# maintenance Module

**Path:** `backend/app/maintenance.py`

## Description

Fail-closed maintenance/validation authority shared by REST, MCP, and workers.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `get_settings` |
| `app.runtime_telemetry` | `activity`, `correlation_id_context`, `metrics` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `re` | `re` |
| `socket` | `socket` |
| `starlette.responses` | `JSONResponse` |
| `starlette.types` | `ASGIApp`, `Message`, `Receive`, `Scope`, `Send` |
| `time` | `monotonic` |
| `typing` | `Any` |
| `uuid` | `uuid4` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/maintenance.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/app_maintenance.md"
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
| python | 1 | 1 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [MaintenanceModeError](../entities/MaintenanceModeError.md) | 25 | `RuntimeError` | A write or non-allowlisted validation read was fenced. |
| [RuntimeBoundaryMiddleware](../entities/RuntimeBoundaryMiddleware.md) | 134 | — | Enforce REST fencing and record bounded request/drain telemetry. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `maintenance_configuration_fingerprint` | `() -> str` | — | Identify the complete restart-bound fence configuration. |
| `maintenance_state` | `() -> dict[str, Any]` | — | — |
| `_path_allowed` | `(path: str, allowlist: list[str]) -> bool` | — | — |
| `_is_mcp_path` | `(path: str) -> bool` | — | — |
| `scope_requirement_is_mutating` | `(required_scope: Any) -> bool` | — | Classify MCP mutations from their enforced authorization contract. |
| `enforce_mcp_access` | `(required_scope: Any) -> None` | — | Fence every scope-classified MCP mutation before opening a transaction. |
| `require_background_writes_enabled` | `(operation: str) -> None` | — | Fence worker, seed, and repair writes under the same deployment mode. |
| `_header` | `(scope: Scope, name: str) -> str \| None` | — | — |
