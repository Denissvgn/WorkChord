"""Enumerate every API route of the application for tests.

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
"""

from __future__ import annotations

from typing import Any

from fastapi.routing import APIRoute

API_ROUTE_FLOOR = 100
"""Minimum routes and operations (all methods) the application must expose to the walk."""

MUTATION_OPERATION_FLOOR = 50
"""Minimum non-read operations (POST, PUT, PATCH, DELETE, ...) the application must expose."""

READ_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


class RouteEnumerationError(AssertionError):
    """The route walk found fewer entries than the minimum it was asked for."""


def _application(application: Any = None) -> Any:
    if application is not None:
        return application
    from app.main import app

    return app


def _walk_routes(routes: Any, prefix: str, found: list[tuple[str, APIRoute]]) -> None:
    for item in routes:
        original_router = getattr(item, "original_router", None)
        if original_router is not None:
            _walk_routes(original_router.routes, prefix + item.include_context.prefix, found)
        elif isinstance(item, APIRoute):
            found.append((f"{prefix}{item.path}", item))


def _walk(application: Any) -> list[tuple[str, APIRoute]]:
    found: list[tuple[str, APIRoute]] = []
    _walk_routes(application.routes, "", found)
    return found


def api_routes(application: Any = None, minimum: int = API_ROUTE_FLOOR) -> list[tuple[str, APIRoute]]:
    """Every route as (full path, route), raising when there are fewer than ``minimum``."""
    routes = _walk(_application(application))
    if len(routes) < minimum:
        raise RouteEnumerationError(f"found {len(routes)} API routes, expected at least {minimum}")
    return routes


def api_operations(application: Any = None, minimum: int = API_ROUTE_FLOOR) -> list[tuple[str, str, APIRoute]]:
    """Every (full path, method, route) operation, raising when there are fewer than ``minimum``."""
    operations = [
        (path, method, route)
        for path, route in _walk(_application(application))
        for method in sorted(route.methods)
    ]
    if len(operations) < minimum:
        raise RouteEnumerationError(f"found {len(operations)} API operations, expected at least {minimum}")
    return operations


def api_mutation_operations(
    application: Any = None, minimum: int = MUTATION_OPERATION_FLOOR
) -> list[tuple[str, str, APIRoute]]:
    """Every non-read (full path, method, route) operation, raising when there are fewer than ``minimum``."""
    mutations = [
        (path, method, route)
        for path, method, route in api_operations(application, minimum=0)
        if method not in READ_METHODS
    ]
    if len(mutations) < minimum:
        raise RouteEnumerationError(f"found {len(mutations)} mutation operations, expected at least {minimum}")
    return mutations
