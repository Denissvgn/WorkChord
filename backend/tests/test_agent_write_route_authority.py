"""Every agent write route decides an agent's authority before it validates the request.

The scope check runs as a route dependency, so an agent without the scope gets
403 even when its request has no body or an invalid one, and an agent with the
scope still gets the route's own validation. People and the admin key pass the
dependency unchanged.
"""

import re

import pytest
from starlette.requests import Request

from app.authority import Authority
from app.config import get_settings
from app.routers.agent import refuse_agent_observers, require_agent_scopes, require_agent_write
from tests.support.authority import as_authority, http_authority_override  # noqa: F401  (fixture)
from tests.support.routes import api_mutation_operations
from tests.test_agent_admin_read import client, create_agent, key_client
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)
from tests.test_managed_authority import managed_store  # noqa: F401  (fixture)


# Agent write routes that no agent scope governs, so there is no scope set to
# check before the body. Giving them one would change which agents they accept.
AGENT_WRITE_ROUTES_WITHOUT_SCOPE = {
    ("POST", "/agent/team-setup/onboarding/acknowledge"):
        "the handler verifies the restricted onboarding credential; the server resolves no authority for it",
    ("POST", "/agent/me/maintenance-windows/{window_id}/acknowledge"):
        "any agent owning the live claim acknowledges; the service names no scope",
    ("POST", "/agent/me/maintenance-windows/{window_id}/notice-receipt"):
        "an active PM agent records its own receipt; the service names no scope and the route has no body",
}
# Write routes that refuse agents before reading any input without a scope dependency.
AGENT_WRITE_ROUTES_REFUSED_OTHERWISE = {
    ("POST", "/agent/observations/cleanup"): "no body; the operator check refuses every agent",
}
SCOPE_REFUSAL = "Missing required scope"


def agent_write_operations():
    """Every agent write operation as (method, path below the API prefix, route), from the shared walk."""
    prefix = get_settings().api_prefix
    operations = [(method, path[len(prefix):], route) for path, method, route in api_mutation_operations()
                  if path.startswith(prefix + "/agent/")]
    assert len(operations) > 80, "the walk found too few agent write routes"
    return operations


def concrete(path):
    return "/api" + re.sub(r"\{\w+\}", "1", path)


def scope_dependency(route):
    """The scope set a route checks before its body, or None."""
    for dependency in route.dependant.dependencies:
        scopes = getattr(dependency.call, "agent_scopes", None)
        if scopes is not None:
            return scopes
    return None


def test_every_agent_write_route_checks_authority_before_its_body():
    exempt = AGENT_WRITE_ROUTES_WITHOUT_SCOPE.keys() | AGENT_WRITE_ROUTES_REFUSED_OTHERWISE.keys()
    unchecked = []
    for method, path, route in agent_write_operations():
        observers = any(dependency.call is refuse_agent_observers for dependency in route.dependant.dependencies)
        if scope_dependency(route) is None and not observers and (method, path) not in exempt:
            unchecked.append((method, path))
    assert not unchecked, unchecked
    known = {(method, path) for method, path, _ in agent_write_operations()}
    assert exempt <= known, "an exemption names a route that no longer exists"


@pytest.mark.usefixtures("http_authority_override")
async def test_an_agent_without_the_scope_gets_403_on_every_agent_write_route_whatever_the_body(managed_store):
    checked = 0
    async with client() as plain:
        unscoped = as_authority(plain, "agent")
        for method, path, _route in agent_write_operations():
            if (method, path) in AGENT_WRITE_ROUTES_WITHOUT_SCOPE:
                continue
            for body in ({}, {"json": {}}, {"json": {"unexpected": [1, 2, 3]}}):
                result = await unscoped.request(method, concrete(path), **body)
                assert result.status_code == 403, (method, path, body, result.status_code, result.text[:300])
                assert isinstance(result.json()["detail"], (str, dict)), (method, path, "not a validation error")
            checked += 1
    assert checked >= len(agent_write_operations()) - len(AGENT_WRITE_ROUTES_WITHOUT_SCOPE)


async def test_an_agent_holding_the_scope_reaches_the_route_s_own_validation(managed_store):
    """With the declared scope the dependency lets the agent through; an empty request then fails validation as before."""
    keys = {}
    async with client() as plain:
        for method, path, route in agent_write_operations():
            scopes = scope_dependency(route)
            if scopes is None:
                continue
            scope = sorted(scopes)[0]
            if scope not in keys:
                keys[scope] = (await create_agent(f"scope-probe-{len(keys)}", [scope]))[1]
            result = await plain.request(method, concrete(path), headers={"X-Agent-API-Key": keys[scope]})
            case = (method, path, scope, result.status_code, result.text[:300])
            assert SCOPE_REFUSAL not in result.text, case
            assert result.status_code != 401, case


async def test_the_admin_key_keeps_its_behaviour_on_agent_write_routes(managed_store):
    async with key_client() as key:
        created = await key.post("/api/agent/actors", json={})
        assert created.status_code == 422, created.text
        for method, path, route in agent_write_operations():
            if scope_dependency(route) is not None:
                result = await key.request(method, concrete(path))
                assert SCOPE_REFUSAL not in result.text, (method, path, result.status_code, result.text[:300])


def _request_with(authority):
    request = Request({"type": "http", "method": "POST", "path": "/api/agent/tasks", "headers": [], "state": {}})
    request.state.authority = authority
    return request


@pytest.mark.parametrize("authority", [
    Authority(1, "human", workspace_role="member"),
    Authority(None, "local", local=True),
    Authority(2, "system", workspace_role="operator"),
    None,
], ids=["signed-in person", "trusted-local browser", "admin key", "no authority"])
async def test_only_an_agent_authority_is_checked(authority):
    dependency = require_agent_scopes("tasks:write")
    assert await dependency(_request_with(authority)) is None


async def test_admin_satisfies_every_scope_and_the_write_factory_takes_either_task_write_scope():
    dependency = require_agent_write()
    assert dependency.agent_scopes == frozenset({"tasks:write", "planning:write"})
    for scopes in ({"admin"}, {"tasks:write"}, {"planning:write"}):
        assert await dependency(_request_with(Authority(3, "agent", scopes=frozenset(scopes)))) is None
    with pytest.raises(Exception) as refused:
        await dependency(_request_with(Authority(3, "agent", scopes=frozenset({"tasks:read", "admin:read"}))))
    assert refused.value.status_code == 403
    assert refused.value.detail == "Missing required scope; expected one of: planning:write, tasks:write"
    with pytest.raises(ValueError):
        require_agent_scopes()
