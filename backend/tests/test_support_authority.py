"""The test authority helper sends requests as a real Authority and leaves credential requests to the real resolver."""

import httpx
import pytest

from app.config import get_settings
from app.main import app
from app.models.agent import AgentActor
from tests.support.authority import (  # noqa: F401
    TEST_AUTHORITY_HEADER, as_authority, http_authority_override, mint_agent_key,
)
from tests.test_delivery_scenarios import delivery_store

__all__ = ["delivery_store"]


def _client():
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")


@pytest.fixture
def managed_workspace(monkeypatch):
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "managed")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.mark.usefixtures("http_authority_override", "managed_workspace")
async def test_one_client_switches_authority_per_call_and_the_real_checks_decide(delivery_store):
    _factory, scenario, _ = delivery_store
    project_id, task_id = scenario.projects[0], scenario.tasks["planned"]
    async with _client() as client:
        unscoped = as_authority(client, "agent", project_roles={project_id: "manager"})
        reader = as_authority(client, "agent", scopes={"tasks:read"}, project_roles={project_id: "viewer"})
        member = as_authority(client, "human", workspace_role="member")
        refused = await unscoped.get(f"/api/tasks/{task_id}")
        assert refused.status_code == 403 and refused.json()["detail"]["code"] == "agent_scope_required"
        assert (await reader.get(f"/api/tasks/{task_id}")).status_code == 200, "the same client, another authority"
        assert (await reader.post("/api/labels", json={"name": "Read only"})).status_code == 403
        operator_only = await member.get("/api/maintenance-windows")
        assert operator_only.status_code == 403 and operator_only.json()["detail"]["code"] == "operator_required"
        assert reader.authority.scopes == frozenset({"tasks:read"}) and reader.authority.projects == {project_id: "viewer"}


@pytest.mark.usefixtures("http_authority_override", "managed_workspace")
async def test_requests_without_the_header_go_through_the_real_resolver(delivery_store):
    _factory, scenario, _ = delivery_store
    task = f"/api/tasks/{scenario.tasks['planned']}"
    async with _client() as client:
        assert (await client.get(task)).status_code == 401
        invalid = await client.get(task, headers={"X-Admin-API-Key": "not-the-key"})
        assert invalid.status_code == 401 and invalid.json()["detail"]["code"] == "authentication_required"
        with pytest.raises(LookupError, match="no test authority"):
            await client.get(task, headers={TEST_AUTHORITY_HEADER: "unregistered"})


async def test_the_helper_refuses_to_run_without_its_fixture():
    async with _client() as client:
        with pytest.raises(RuntimeError, match="http_authority_override"):
            as_authority(client, "human")


@pytest.mark.usefixtures("http_authority_override", "managed_workspace")
async def test_an_agent_key_reaches_a_route_that_authenticates_it_in_a_dependency(delivery_store):
    factory, scenario, _ = delivery_store
    actor_id = scenario.actors[0]
    async with factory() as db:
        key = await mint_agent_key(db, actor_id)
    async with _client() as client:
        without_key = as_authority(client, "agent", scopes={"assignments:read"})
        missing = await without_key.get("/api/agent/me/runs")
        assert missing.status_code == 401 and missing.json()["detail"] == "Missing X-Agent-API-Key header"

        # The key authenticates the stored actor, whose own scopes decide in the service.
        keyed = as_authority(client, "agent", scopes={"assignments:read"}, actor_id=actor_id, agent_key=key)
        assert keyed.headers["X-Agent-API-Key"] == key
        refused = await keyed.get("/api/agent/me/runs")
        assert refused.status_code == 403, refused.text
        assert refused.json()["detail"]["message"] == "Missing required scope; expected one of: assignments:read, runs:write"
        async with factory() as db:
            (await db.get(AgentActor, actor_id)).scopes = '["assignments:read"]'
            await db.commit()
        runs = await keyed.get("/api/agent/me/runs")
        assert runs.status_code == 200 and runs.json() == []

        wrong = as_authority(client, "agent", scopes={"assignments:read"}, agent_key="not-a-key")
        rejected = await wrong.get("/api/agent/me/runs")
        assert rejected.status_code == 401 and rejected.json()["detail"] == "Invalid or disabled agent API key"


@pytest.mark.usefixtures("http_authority_override")
async def test_an_agent_key_is_only_for_an_agent_and_minting_needs_an_actor(delivery_store):
    factory, _scenario, _ = delivery_store
    async with _client() as client:
        with pytest.raises(TypeError, match="agent_key is for an agent authority"):
            as_authority(client, "human", agent_key="key")
        assert "X-Agent-API-Key" not in as_authority(client, "agent").headers
    async with factory() as db:
        with pytest.raises(LookupError, match="no agent actor"):
            await mint_agent_key(db, 987654)
