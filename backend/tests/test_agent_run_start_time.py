"""A run's start time comes from the service clock tests control, and the real clock by default."""

import json

import httpx
import pytest
from mcp.server.fastmcp.exceptions import ToolError
from sqlalchemy import func, select

from app import mcp_server
from app.commands import command_transaction
from app.main import app
from app.models.agent import AgentActor, AgentRun
from app.schemas.agent import AgentRunCreate
from app.services import agent_service
from app.services.agent_service import AgentService
from app.utils.time import as_utc, utc_now
from tests.test_delivery_scenarios import delivery_store  # noqa: F401

LEGACY_SCOPES = '["runs:write","tasks:read","tasks:write"]'


async def _start(factory, scenario, scopes=LEGACY_SCOPES):
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[0])
        actor.scopes = scopes
        await db.commit()
        async with command_transaction(db):
            run = await AgentService(db).start_run(actor, AgentRunCreate(task_id=scenario.tasks["planned"]))
        return as_utc(run.started_at), as_utc(run.heartbeat_at)


async def test_a_started_run_takes_its_start_time_from_the_patched_service_clock(
    delivery_store, frozen_clock, monkeypatch
):
    factory, scenario, _ = delivery_store
    monkeypatch.setattr(agent_service, "utc_now", frozen_clock.now)
    assert await _start(factory, scenario) == (frozen_clock.now(), frozen_clock.now())


async def test_a_started_run_without_a_patched_clock_is_stamped_by_the_real_one(delivery_store):
    factory, scenario, _ = delivery_store
    before = utc_now()
    started_at, heartbeat_at = await _start(factory, scenario)
    after = utc_now()
    assert before <= started_at <= after
    assert started_at == heartbeat_at


def assert_legacy_refusal(detail):
    assert detail["code"] == "legacy_run_start_disabled"
    assert "atomic begin" in detail["message"]
    step = detail["next_step"]
    assert step["kind"] == "use_atomic_begin"
    assert step["commands"] == {"rest": "POST /api/agent/me/work/begin", "mcp": "agent_begin_my_work"}


EXECUTING_SCOPES = '["runs:write","tasks:read","work:execute"]'


async def test_a_legacy_run_start_is_refused_with_one_coded_refusal_over_http_and_mcp(delivery_store):
    """Every agent that may not start a legacy run gets the same code and next step.

    An actor holding work:execute starts assigned work with the atomic begin. An actor without
    it would need the admin scope to write the run, so it is refused the same way before any
    row is added, instead of reaching the write guard's permission_denied.
    """
    factory, scenario, _ = delivery_store
    key = scenario.actor_keys[0]
    body = {"task_id": scenario.tasks["planned"]}
    mcp_server.set_mcp_session_factory(factory)
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            for scopes in (LEGACY_SCOPES, EXECUTING_SCOPES):
                async with factory() as db:
                    (await db.get(AgentActor, scenario.actors[0])).scopes = scopes
                    await db.commit()
                response = await client.post("/api/agent/runs", headers={"X-Agent-API-Key": key}, json=body)
                assert response.status_code == 403, response.text
                assert_legacy_refusal(response.json()["detail"])
                token = mcp_server._http_agent_key.set(key)
                try:
                    with pytest.raises(ToolError) as refused:
                        await mcp_server.mcp.call_tool("agent_start_run", {"payload": body})
                finally:
                    mcp_server._http_agent_key.reset(token)
                assert_legacy_refusal(json.loads(str(refused.value).partition(": ")[2]))
    finally:
        mcp_server.reset_mcp_session_factory()
    async with factory() as db:
        assert (await db.scalar(select(func.count()).select_from(AgentRun))) == 0


async def test_an_admin_caller_still_starts_a_legacy_run_over_http(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        (await db.get(AgentActor, scenario.actors[0])).scopes = '["admin"]'
        await db.commit()
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/agent/runs", headers={"X-Agent-API-Key": scenario.actor_keys[0]},
                                     json={"task_id": scenario.tasks["planned"]})
    assert response.status_code == 201, response.text
    assert response.json()["status"] == "running"
