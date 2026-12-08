"""Enumerate every API route of the application for tests.

Interface::

    from tests.support.routes import api_operations, api_routes

    api_routes()        -> list[tuple[str, APIRoute]]
        One entry per route, as (full path, route). The full path includes the
        prefix of the included router, so ``/api/...`` paths come back as the
        client sees them. Walks ``app.routes`` and descends into included routers
        (``original_router`` / ``include_context``), the same way the application
        mounts them.

    api_operations()    -> list[tuple[str, str, APIRoute]]
        One entry per (full path, HTTP method, route), including GET and HEAD.
        Callers filter by method themselves, for example to pick the mutating
        operations.

    RouteEnumerationError
        Raised when the walk finds fewer entries than the requested minimum.

Both functions take ``application`` (defaults to ``app.main.app``) and
``minimum`` (defaults to ``API_ROUTE_FLOOR``). The floor guards against a walk
that silently finds almost nothing, for example after a router is restructured.
Tests that need the OpenAPI document must not use this helper.
"""

from __future__ import annotations

from typing import Any

from fastapi.routing import APIRoute

API_ROUTE_FLOOR = 100
"""Minimum routes and operations the application must expose to the walk."""


class RouteEnumerationError(AssertionError):
    """The route walk found fewer entries than the minimum it was asked for."""


def _application(application: Any = None) -> Any:
    if application is not None:
        return application
    from app.main import app

    return app


def _walk(application: Any) -> list[tuple[str, APIRoute]]:
    found: list[tuple[str, APIRoute]] = []
    for included in application.routes:
        original_router = getattr(included, "original_router", None)
        candidates = [included] if original_router is None else original_router.routes
        prefix = "" if original_router is None else included.include_context.prefix
        for route in candidates:
            if isinstance(route, APIRoute):
                found.append((f"{prefix}{route.path}", route))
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
