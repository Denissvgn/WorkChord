# routes Module

**Path:** `backend/tests/support/routes.py`

## Description

Enumerate every API route of the application for tests.

Interface::

    from tests.support.routes import api_mutation_operations, api_operations, api_routes

    api_routes()        -> list[tuple[str, APIRoute]]
        One entry per route, as (full path, route). The full path includes the
        prefixes of every included router on the way down, so ``/api/...`` paths
        come back as the client sees them. Walks ``app.routes`` and descends into
        included routers (``original_router`` / ``include_context``), the same way
        the application mounts them, including routers that include other routers.

    api_operations()    -> list[tuple[str, str, APIRoute]]
        One entry per (full path, HTTP method, route), including GET and HEAD.
        Callers filter by method themselves.

    api_mutation_operations() -> list[tuple[str, str, APIRoute]]
        The operations whose method is not GET, HEAD or OPTIONS. Raises when there
        are fewer than ``MUTATION_OPERATION_FLOOR`` of them, so a walk that finds
        only read routes fails loudly.

    RouteEnumerationError
        Raised when a walk finds fewer entries than the requested minimum.

Limits: the walk does not descend into mounted sub-applications (``Mount``, for
example the MCP app), because their routes are not APIRoute objects of this
application. Plain Starlette routes are skipped for the same reason.

All functions take ``application`` (defaults to ``app.main.app``) and
``minimum`` (defaults to ``API_ROUTE_FLOOR``). The floor guards against a walk
that silently finds almost nothing, for example after a router is restructured.
Tests that need the OpenAPI document must not use this helper.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.main` | `app` |
| `fastapi.routing` | `APIRoute` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/main.py"]
    n1["backend/tests/support/routes.py"]
    n2["backend/tests/test_agent_admin_read.py"]
    n3["backend/tests/test_agent_admin_session.py"]
    n4["backend/tests/test_agent_route_permission_matrix.py"]
    n5["backend/tests/test_agent_write_route_authority.py"]
    n6["backend/tests/test_delivery_time_routes.py"]
    n7["backend/tests/test_runtime_boundaries.py"]
    n8["backend/tests/test_support_routes.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    n2 --> n5
    n3 --> n0
    n3 --> n1
    n4 --> n1
    n4 --> n3
    n5 --> n1
    n5 --> n2
    n6 --> n0
    n6 --> n1
    n7 --> n0
    n7 --> n1
    n8 --> n0
    n8 --> n1
    click n0 "../modules/app_main.md"
    click n1 "../modules/routes.md"
    click n2 "../modules/test_agent_admin_read.md"
    click n3 "../modules/test_agent_admin_session.md"
    click n4 "../modules/test_agent_route_permission_matrix.md"
    click n5 "../modules/test_agent_write_route_authority.md"
    click n6 "../modules/test_delivery_time_routes.md"
    click n7 "../modules/test_runtime_boundaries.md"
    click n8 "../modules/test_support_routes.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_agent_admin_read](../modules/test_agent_admin_read.md) |
| Inbound | [test_agent_admin_session](../modules/test_agent_admin_session.md) |
| Inbound | [test_agent_route_permission_matrix](../modules/test_agent_route_permission_matrix.md) |
| Inbound | [test_agent_write_route_authority](../modules/test_agent_write_route_authority.md) |
| Inbound | [test_delivery_time_routes](../modules/test_delivery_time_routes.md) |
| Inbound | [test_runtime_boundaries](../modules/test_runtime_boundaries.md) |
| Inbound | [test_support_routes](../modules/test_support_routes.md) |
| Outbound | [app_main](../modules/app_main.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [RouteEnumerationError](../entities/RouteEnumerationError.md) | 51 | `AssertionError` | The route walk found fewer entries than the minimum it was asked for. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_application` | `(application: Any = None) -> Any` | — | — |
| `_walk_routes` | `(routes: Any, prefix: str, found: list[tuple[str, APIRoute]]) -> None` | — | — |
| `_walk` | `(application: Any) -> list[tuple[str, APIRoute]]` | — | — |
| `api_routes` | `(application: Any = None, minimum: int = API_ROUTE_FLOOR) -> list[tuple[str, APIRoute]]` | — | Every route as (full path, route), raising when there are fewer than ``minimum``. |
| `api_operations` | `(application: Any = None, minimum: int = API_ROUTE_FLOOR) -> list[tuple[str, str, APIRoute]]` | — | Every (full path, method, route) operation, raising when there are fewer than ``minimum``. |
| `api_mutation_operations` | `(application: Any = None, minimum: int = MUTATION_OPERATION_FLOOR) -> list[tuple[str, str, APIRoute]]` | — | Every non-read (full path, method, route) operation, raising when there are fewer than ``minimum``. |
