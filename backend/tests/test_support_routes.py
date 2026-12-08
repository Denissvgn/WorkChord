"""The route enumeration helper finds included-router routes and refuses a thin walk."""

import pytest
from fastapi import APIRouter, FastAPI

from app.config import get_settings
from app.main import app
from tests.support.routes import (
    API_ROUTE_FLOOR,
    MUTATION_OPERATION_FLOOR,
    RouteEnumerationError,
    api_mutation_operations,
    api_operations,
    api_routes,
)


def test_helper_finds_a_route_of_an_included_router_with_its_prefix():
    prefix = get_settings().api_prefix
    paths = {(path, method) for path, route in api_routes(app, minimum=API_ROUTE_FLOOR) for method in route.methods}
    assert (prefix + "/session/rotate", "POST") in paths


def test_operations_list_each_method_of_a_route():
    operations = api_operations(app, minimum=API_ROUTE_FLOOR)
    methods = {method for path, method, _route in operations if path.endswith("/session/rotate")}
    assert methods == {"POST"}
    assert len(operations) >= len(api_routes(app, minimum=API_ROUTE_FLOOR))


def test_walk_below_the_minimum_raises():
    with pytest.raises(RouteEnumerationError, match="expected at least 10000"):
        api_routes(app, minimum=10_000)
    with pytest.raises(RouteEnumerationError, match="expected at least 10000"):
        api_operations(app, minimum=10_000)


def test_a_thin_application_is_refused_by_the_default_floor():
    tiny = FastAPI()
    router = APIRouter()

    @router.get("/only")
    def only() -> dict[str, str]:
        return {}

    tiny.include_router(router, prefix="/tiny")
    assert [path for path, _route in api_routes(tiny, minimum=1)] == ["/tiny/only"]
    with pytest.raises(RouteEnumerationError):
        api_routes(tiny)


def test_helper_descends_into_a_router_included_in_another_router():
    child = APIRouter()

    @child.post("/leaf")
    def leaf() -> dict[str, str]:
        return {}

    parent = APIRouter()

    @parent.get("/top")
    def top() -> dict[str, str]:
        return {}

    parent.include_router(child, prefix="/child")
    nested = FastAPI()
    nested.include_router(parent, prefix="/api")
    paths = {(path, method) for path, route in api_routes(nested, minimum=1) for method in route.methods}
    assert paths == {("/api/top", "GET"), ("/api/child/leaf", "POST")}


def test_mutation_operations_keep_a_floor_of_non_read_operations():
    mutations = api_mutation_operations(app)
    assert len(mutations) >= MUTATION_OPERATION_FLOOR
    assert all(method not in {"GET", "HEAD", "OPTIONS"} for _path, method, _route in mutations)
    with pytest.raises(RouteEnumerationError, match="expected at least 10000"):
        api_mutation_operations(app, minimum=10_000)


def test_a_read_only_application_has_no_mutation_operations():
    readonly = FastAPI()

    @readonly.get("/only")
    def only() -> dict[str, str]:
        return {}

    with pytest.raises(RouteEnumerationError, match="mutation operations"):
        api_mutation_operations(readonly)
