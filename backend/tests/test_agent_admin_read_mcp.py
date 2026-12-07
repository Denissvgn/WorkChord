"""The admin:read MCP tools: the same authority, redaction and audit as the REST admin reads."""

import json

import pytest
from mcp.server.fastmcp.exceptions import ToolError
from sqlalchemy import select

from app import mcp_server
from app.admin_read import ADMIN_READ_AUDIT_ACTION, ADMIN_READ_SCOPE
from app.models.identity import CommandAudit
from app.routers.agent_connect import ADMIN_READ_MCP_TOOLS
from tests.test_agent_admin_read import (
    SEEDED_SECRETS,
    agent_client,
    create_agent,
    key_client,
    seed_reads,
    seeded_secret_settings,  # noqa: F401  (fixture)
)
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)
from tests.test_managed_authority import managed_store  # noqa: F401  (fixture)


TOOLS = {
    "system_get_admin_settings": {},
    "system_get_admin_team_setup_status": {},
    "system_get_admin_model_catalog": {},
}
TOOL_ROUTES = {
    "system_get_admin_settings": ["/system-settings"],
    "system_get_admin_team_setup_status": ["/agent/team-setup/status"],
    "system_get_admin_model_catalog": ["/agent/model-catalog", "/agent/model-bindings"],
}


@pytest.fixture
def mcp_store(managed_store):
    factory = managed_store[0]
    mcp_server.set_mcp_session_factory(factory)
    yield managed_store
    mcp_server.reset_mcp_session_factory()


async def call(name, key, **arguments):
    token = mcp_server._http_agent_key.set(key)
    try:
        result = await mcp_server.mcp.call_tool(name, arguments)
    finally:
        mcp_server._http_agent_key.reset(token)
    if isinstance(result, tuple):
        return result[1]
    return json.loads(result[0].text)


async def http_read(key, path):
    async with agent_client(key) as client:
        response = await client.get(path)
    assert response.status_code == 200, response.text
    return response.json()


async def audited_reads(factory):
    async with factory() as db:
        rows = (await db.scalars(select(CommandAudit).where(CommandAudit.action == ADMIN_READ_AUDIT_ACTION).order_by(CommandAudit.id))).all()
        return [(row.source, row.details["route"], row.details["method"], row.details["actor_id"]) for row in rows]


async def test_the_tools_are_listed_read_only_and_describe_what_is_redacted():
    tools = {tool.name: tool for tool in await mcp_server.mcp.list_tools()}
    assert sorted(ADMIN_READ_MCP_TOOLS) == sorted(TOOLS)
    for name in TOOLS:
        tool = tools[name]
        assert tool.annotations.readOnlyHint is True and tool.annotations.openWorldHint is False
        assert ADMIN_READ_SCOPE in tool.description
        assert "Redacted" in tool.description
    assert "host" in tools["system_get_admin_settings"].description


async def test_an_agent_with_the_scope_gets_the_same_redacted_content_as_the_http_reads(mcp_store, seeded_secret_settings):
    factory, scenario, _, _ = mcp_store
    actor_id, key = await create_agent("mcp-admin-reader", [ADMIN_READ_SCOPE])
    await seed_reads(factory, scenario, actor_id)

    settings = await call("system_get_admin_settings", key)
    assert settings == await http_read(key, "/api/system-settings")
    status = await call("system_get_admin_team_setup_status", key)
    assert status == await http_read(key, "/api/agent/team-setup/status")
    assert status["can_mutate"] is False
    catalog = await call("system_get_admin_model_catalog", key)
    assert catalog == {
        "catalog": await http_read(key, "/api/agent/model-catalog"),
        "bindings": await http_read(key, "/api/agent/model-bindings"),
    }
    disabled = await call("system_get_admin_model_catalog", key, include_disabled=True)
    assert disabled == {
        "catalog": await http_read(key, "/api/agent/model-catalog?include_disabled=true"),
        "bindings": await http_read(key, "/api/agent/model-bindings?include_disabled=true"),
    }
    # The unredacted view is still what the admin key sees, so the equality above is not vacuous.
    async with key_client() as admin:
        assert SEEDED_SECRETS["llm"] not in (await admin.get("/api/system-settings")).text
        assert (await admin.get("/api/system-settings")).json() != settings


async def test_a_seeded_secret_never_appears_in_a_tool_result(mcp_store, seeded_secret_settings):
    factory, scenario, _, _ = mcp_store
    actor_id, key = await create_agent("mcp-secret-reader", [ADMIN_READ_SCOPE])
    await seed_reads(factory, scenario, actor_id)
    from app.models.agent import AgentActor
    async with factory() as db:
        actor = await db.get(AgentActor, actor_id)
        stored_hash = actor.api_key_hash
    bodies = [json.dumps(await call(name, key, **arguments)) for name, arguments in TOOLS.items()]
    text = "\n".join(bodies)
    for name, value in SEEDED_SECRETS.items():
        assert value not in text, name
    assert key not in text and stored_hash not in text
    assert "sink/secret-path" not in text


async def test_a_tool_without_the_scope_is_refused_naming_it(mcp_store):
    _, _, _, _ = mcp_store
    _, plain_key = await create_agent("mcp-plain", [])
    _, planner_key = await create_agent("mcp-planner", ["planning:read", "assignments:read"])
    for key in (plain_key, planner_key):
        for name, arguments in TOOLS.items():
            with pytest.raises(ToolError) as refused:
                await call(name, key, **arguments)
            assert "agent_permission_denied" in str(refused.value)
            assert f"Missing required scope: {ADMIN_READ_SCOPE}" in str(refused.value)


async def test_an_invalid_key_is_refused(mcp_store):
    with pytest.raises(ToolError):
        await call("system_get_admin_settings", "pmag_not-a-real-key")


async def test_each_call_is_audited_by_route_and_a_refusal_is_not(mcp_store):
    factory, _, _, _ = mcp_store
    actor_id, key = await create_agent("mcp-audited-reader", [ADMIN_READ_SCOPE])
    _, plain_key = await create_agent("mcp-unaudited", [])
    before = await audited_reads(factory)
    with pytest.raises(ToolError):
        await call("system_get_admin_settings", plain_key)
    assert await audited_reads(factory) == before
    for name, arguments in TOOLS.items():
        await call(name, key, **arguments)
    added = (await audited_reads(factory))[len(before):]
    assert added == [("mcp", route, "GET", actor_id) for name in TOOLS for route in TOOL_ROUTES[name]]


async def test_the_scope_is_checked_on_every_call(mcp_store):
    actor_id, key = await create_agent("mcp-revoked-reader", [ADMIN_READ_SCOPE])
    assert await call("system_get_admin_settings", key)
    async with key_client() as admin:
        revoked = await admin.patch(f"/api/agent/actors/{actor_id}", json={"scopes": ["planning:read"]})
        assert revoked.status_code == 200, revoked.text
    with pytest.raises(ToolError) as refused:
        await call("system_get_admin_settings", key)
    assert ADMIN_READ_SCOPE in str(refused.value)


async def test_the_tools_change_nothing(mcp_store):
    factory, _, _, _ = mcp_store
    actor_id, key = await create_agent("mcp-readonly-reader", [ADMIN_READ_SCOPE])
    from app.models.agent import AgentActor
    async with factory() as db:
        before = (await db.get(AgentActor, actor_id)).scopes
    for name, arguments in TOOLS.items():
        await call(name, key, **arguments)
    async with factory() as db:
        assert (await db.get(AgentActor, actor_id)).scopes == before


async def test_the_connect_document_lists_the_scope_and_its_tools():
    import httpx
    from app.main import app
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test") as client:
        document = (await client.get("/.well-known/workchord/agent-connect.json")).json()
    assert document["admin_read"]["scope"] == ADMIN_READ_SCOPE
    assert sorted(document["admin_read"]["mcp_tools"]) == sorted(TOOLS)
    assert set(document["admin_read"]["mcp_tools"]) <= {tool.name for tool in await mcp_server.mcp.list_tools()}
