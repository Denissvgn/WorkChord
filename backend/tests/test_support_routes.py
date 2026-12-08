"""The route enumeration helper finds included-router routes and refuses a thin walk."""

import pytest
from fastapi import APIRouter, FastAPI

from app.config import get_settings
from app.main import app
from tests.support.routes import API_ROUTE_FLOOR, RouteEnumerationError, api_operations, api_routes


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
