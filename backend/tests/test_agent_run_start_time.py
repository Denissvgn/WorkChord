"""A run's start time comes from the service clock tests control, and the real clock by default."""

import httpx

from app.commands import command_transaction
from app.main import app
from app.models.agent import AgentActor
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


async def test_a_legacy_run_start_over_http_is_refused_for_two_different_reasons(delivery_store):
    """Both refusals answer 403, so the status alone does not say which rule applied.

    An actor holding work:execute is refused by the service: assigned work uses atomic begin.
    An actor without it passes that rule, but creating an agent run is an execute action for the
    request authority, and the execute action needs work:execute (or admin) and a project grant,
    so the ORM guard refuses the write with permission_denied. Legacy start therefore runs
    through the service directly, as the tests above do, with an actor lacking work:execute.
    """
    factory, scenario, _ = delivery_store
    headers = {"X-Agent-API-Key": scenario.actor_keys[0]}
    body = {"task_id": scenario.tasks["planned"]}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        refusals = []
        for scopes in (LEGACY_SCOPES, '["runs:write","tasks:read","work:execute"]'):
            async with factory() as db:
                (await db.get(AgentActor, scenario.actors[0])).scopes = scopes
                await db.commit()
            response = await client.post("/api/agent/runs", headers=headers, json=body)
            assert response.status_code == 403, response.text
            refusals.append(response.json()["detail"])
    assert refusals[0] == {"code": "permission_denied", "message": "You do not have permission for this action."}
    assert "atomic begin" in refusals[1]
