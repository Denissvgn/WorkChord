"""A run's owner declares harness sessions after begin and on resume; run reads return and match every one."""

from datetime import timedelta
import json

import pytest
from pydantic import ValidationError
from sqlalchemy import select

from app import mcp_agent_tools
from app.models.agent import AgentActor, AgentHarnessSession, AgentRun, AgentTaskAssignment
from app.models.task import Task
from app.schemas.agent import AgentRunResponse
from app.server_features import SERVER_FEATURES
from app.utils.time import utc_now
from tests.test_delivery_scenarios import delivery_store
from tests.test_managed_authority import client, managed_store
from tests.test_observer_sessions import local_store
from tests.test_review_harness_sessions import MALFORMED


FIRST = {"kind": "claude-code", "session_id": "7f3c2a10-5b6e-4d1a-9c2f-0e8b1a2c3d4e"}
RESUMED = {"kind": "claude-code", "session_id": "thread_01J9ZK"}
LEGACY = {"kind": "codex", "session_id": "legacy-begin"}
WORKER_SCOPES = ["runs:write", "work:execute", "tasks:read", "planning:read", "assignments:read"]


async def seed_run(factory, scenario, *, harness=None, status="running", lease=timedelta(minutes=30),
                   task_key="planned"):
    """An assignment-bound run of the worker, holding a live claim unless ``lease`` is negative."""
    async with factory() as db:
        worker = await db.get(AgentActor, scenario.actors[0])
        worker.scopes = json.dumps(WORKER_SCOPES)
        task = await db.get(Task, scenario.tasks[task_key])
        assignment = AgentTaskAssignment(task_id=task.id, actor_id=worker.id, purpose="execution",
                                         state="accepted", task_version=task.version)
        db.add(assignment)
        await db.flush()
        task.claimed_by, task.claim_id = worker.id, f"claim-{task.id}"
        task.claim_generation, task.claim_expires_at = 1, utc_now() + lease
        metadata = {"harness": harness} if harness else {}
        run = AgentRun(task_id=task.id, actor_id=worker.id, assignment_id=assignment.id, claim_generation=1,
                       status=status, started_at=utc_now(), run_metadata=json.dumps(metadata),
                       harness_kind=harness["kind"] if harness else None,
                       harness_session_id=harness["session_id"] if harness else None)
        db.add(run)
        await db.commit()
        return run.id


def declare(agent, run_id, body):
    return agent.post(f"/api/agent/me/runs/{run_id}/harness-sessions", json=body)


def worker(scenario):
    return client(**{"X-Agent-API-Key": scenario.actor_keys[0]})


def other_actor(scenario):
    return client(**{"X-Agent-API-Key": scenario.actor_keys[1]})


async def stored(factory):
    async with factory() as db:
        rows = (await db.scalars(select(AgentHarnessSession).order_by(AgentHarnessSession.id))).all()
        runs = (await db.scalars(select(AgentRun).order_by(AgentRun.id))).all()
        return ([(row.run_id, row.position, row.harness_kind, row.harness_session_id) for row in rows],
                [(run.id, run.harness_kind, run.harness_session_id) for run in runs])


async def test_a_run_without_a_session_declares_its_first_and_a_resumed_one_in_order(local_store):
    factory, scenario, _ = local_store
    run_id = await seed_run(factory, scenario)
    async with worker(scenario) as agent:
        first = await declare(agent, run_id, FIRST)
        assert first.status_code == 200, first.text
        assert first.json() == {"run_id": run_id, "task_id": scenario.tasks["planned"], "recorded": True,
                                "harness": FIRST, "harness_sessions": [FIRST]}
        resumed = await declare(agent, run_id, RESUMED)
        assert resumed.status_code == 200, resumed.text
        assert resumed.json()["harness"] == FIRST
        assert resumed.json()["harness_sessions"] == [FIRST, RESUMED]
        for pair in (FIRST, RESUMED):
            repeated = await declare(agent, run_id, pair)
            assert repeated.status_code == 200, repeated.text
            assert repeated.json()["recorded"] is False
            assert repeated.json()["harness_sessions"] == [FIRST, RESUMED]
        own = {run["id"]: run for run in (await agent.get("/api/agent/me/runs")).json()}[run_id]
        assert own["harness"] == FIRST and own["harness_sessions"] == [FIRST, RESUMED]
        detail = await agent.get(f"/api/agent/runs/{run_id}")
        assert detail.status_code == 200, detail.text
        assert detail.json()["harness"] == FIRST and detail.json()["harness_sessions"] == [FIRST, RESUMED]
        # The begin payload is not rewritten: metadata stays what the worker sent.
        assert "harness" not in detail.json()["metadata"]
    # The first session is the run's own column pair; the resumed one is a row after it.
    rows, runs = await stored(factory)
    assert rows == [(run_id, 2, RESUMED["kind"], RESUMED["session_id"])]
    assert runs == [(run_id, FIRST["kind"], FIRST["session_id"])]


async def test_a_begin_time_session_stays_first_and_lists_and_filters_match_any_declared_pair(local_store):
    factory, scenario, _ = local_store
    legacy = await seed_run(factory, scenario, harness=LEGACY, task_key="active")
    run_id = await seed_run(factory, scenario, harness=FIRST)
    async with worker(scenario) as agent:
        assert (await declare(agent, run_id, FIRST)).json()["recorded"] is False
        assert (await declare(agent, run_id, RESUMED)).json()["harness_sessions"] == [FIRST, RESUMED]
    async with client() as browser:
        async def found(**params):
            response = await browser.get("/api/agent/runs", params=params)
            assert response.status_code == 200, response.text
            return {row["id"]: row for row in response.json()}

        rows = await found()
        assert rows[run_id]["harness"] == FIRST and rows[run_id]["harness_sessions"] == [FIRST, RESUMED]
        # A persisted begin-only run reads its single session as both fields.
        assert rows[legacy]["harness"] == LEGACY and rows[legacy]["harness_sessions"] == [LEGACY]
        assert set(await found(harness_session_id=FIRST["session_id"])) == {run_id}
        assert set(await found(harness_session_id=RESUMED["session_id"])) == {run_id}
        assert set(await found(harness_session_id=LEGACY["session_id"])) == {legacy}
        assert set(await found(harness_kind="claude-code")) == {run_id}
        assert set(await found(harness_kind="codex")) == {legacy}
        assert set(await found(harness_kind="claude-code", harness_session_id=RESUMED["session_id"])) == {run_id}
        assert set(await found(harness_kind="codex", harness_session_id=LEGACY["session_id"])) == {legacy}
        # A kind and session id from different declarations do not match.
        assert await found(harness_kind="codex", harness_session_id=RESUMED["session_id"]) == {}
        assert await found(harness_kind="claude-code", harness_session_id=LEGACY["session_id"]) == {}
        assert await found(harness_session_id="unknown") == {}


async def test_other_actors_terminal_runs_stale_claims_and_malformed_pairs_are_refused(local_store):
    factory, scenario, _ = local_store
    run_id = await seed_run(factory, scenario, harness=FIRST)
    async with factory() as db:
        (await db.get(AgentActor, scenario.actors[1])).scopes = json.dumps(["runs:write", "admin"])
        await db.commit()
    before = await stored(factory)
    async with other_actor(scenario) as other:
        refused = await declare(other, run_id, RESUMED)
        assert refused.status_code == 403, refused.text
        assert refused.json()["detail"]["code"] == "agent_permission_denied"
    async with client() as anonymous:
        assert (await declare(anonymous, run_id, RESUMED)).status_code == 401
    async with worker(scenario) as agent:
        assert (await declare(agent, 999_999, RESUMED)).status_code == 404
        for body in MALFORMED:
            response = await declare(agent, run_id, body)
            assert response.status_code == 422, (body, response.text)
    assert await stored(factory) == before

    async with factory() as db:
        (await db.get(Task, scenario.tasks["planned"])).claim_expires_at = utc_now() - timedelta(minutes=1)
        await db.commit()
    async with worker(scenario) as agent:
        stale = await declare(agent, run_id, RESUMED)
        assert stale.status_code == 409, stale.text
    async with factory() as db:
        task = await db.get(Task, scenario.tasks["planned"])
        task.claim_expires_at = utc_now() + timedelta(minutes=30)
        (await db.get(AgentRun, run_id)).status = "succeeded"
        await db.commit()
    async with worker(scenario) as agent:
        terminal = await declare(agent, run_id, RESUMED)
        assert terminal.status_code == 409, terminal.text
        assert terminal.json()["detail"]["code"] == "agent_state_conflict"
    assert await stored(factory) == before


async def test_declaring_needs_runs_write(local_store):
    factory, scenario, _ = local_store
    run_id = await seed_run(factory, scenario)
    async with factory() as db:
        (await db.get(AgentActor, scenario.actors[0])).scopes = json.dumps(["work:execute", "tasks:read"])
        await db.commit()
    async with worker(scenario) as agent:
        response = await declare(agent, run_id, FIRST)
    assert response.status_code == 403, response.text
    assert (await stored(factory))[0] == []


async def test_a_run_keeps_a_bounded_number_of_sessions(local_store, monkeypatch):
    from app.services import agent_service

    factory, scenario, _ = local_store
    run_id = await seed_run(factory, scenario, harness=FIRST)
    monkeypatch.setattr(agent_service, "MAX_RUN_HARNESS_SESSIONS", 2)
    async with worker(scenario) as agent:
        assert (await declare(agent, run_id, RESUMED)).status_code == 200
        full = await declare(agent, run_id, {"kind": "codex", "session_id": "third"})
        assert full.status_code == 409, full.text
        # A pair already declared is still accepted once the bound is reached.
        assert (await declare(agent, run_id, RESUMED)).json()["recorded"] is False


async def test_the_mcp_tool_declares_and_run_detail_returns_the_sessions(local_store):
    factory, scenario, _ = local_store
    run_id = await seed_run(factory, scenario)
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[0])
        result = await mcp_agent_tools.declare_run_harness_session(db, actor, run_id, FIRST)
        assert result == {"run_id": run_id, "task_id": scenario.tasks["planned"], "recorded": True,
                          "harness": FIRST, "harness_sessions": [FIRST]}
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[0])
        result = await mcp_agent_tools.declare_run_harness_session(db, actor, run_id, RESUMED)
        assert result["harness_sessions"] == [FIRST, RESUMED]
        with pytest.raises(ValidationError):
            await mcp_agent_tools.declare_run_harness_session(db, actor, run_id, MALFORMED[4])
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[0])
        detail = await mcp_agent_tools.get_agent_run_detail(db, actor, run_id)
        assert detail["harness"] == FIRST and detail["harness_sessions"] == [FIRST, RESUMED]
        [own] = await mcp_agent_tools.list_my_runs(db, actor)
        assert own["harness_sessions"] == [FIRST, RESUMED]


async def test_an_assigned_worker_cannot_declare_on_a_legacy_unbound_run(local_store):
    from app.schemas.agent import AgentRunCreate
    from app.services.agent_service import AgentService

    factory, scenario, _ = local_store
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[0])
        actor.scopes = json.dumps(["runs:write", "tasks:read"])
        await db.commit()
        run = await AgentService(db).start_run(actor, AgentRunCreate(task_id=scenario.tasks["planned"]))
        run_id = run.id
        actor.scopes = json.dumps(WORKER_SCOPES)
        await db.commit()
    async with worker(scenario) as agent:
        refused = await declare(agent, run_id, FIRST)
    assert refused.status_code == 403, refused.text
    assert await stored(factory) == ([], [(run_id, None, None)])


async def test_a_managed_worker_declares_and_people_read_only_runs_of_their_projects(managed_store):
    factory, scenario, tokens, _ = managed_store
    run_id = await seed_run(factory, scenario, harness=FIRST)
    async with worker(scenario) as agent:
        accepted = await declare(agent, run_id, RESUMED)
    assert accepted.status_code == 200, accepted.text
    assert accepted.json()["harness_sessions"] == [FIRST, RESUMED]
    async with client(tokens[0]) as person:
        rows = await person.get("/api/agent/runs", params={"harness_session_id": RESUMED["session_id"]})
        assert rows.status_code == 200, rows.text
        [row] = rows.json()
        assert row["id"] == run_id and row["harness_sessions"] == [FIRST, RESUMED]
    async with client(tokens[1]) as other:
        response = await other.get("/api/agent/runs", params={"harness_session_id": RESUMED["session_id"]})
        assert response.status_code == 200, response.text
        assert response.json() == []
        assert RESUMED["session_id"] not in (await other.get("/api/agent/runs")).text


async def test_a_managed_worker_without_execute_role_is_refused(managed_store):
    from app.models.identity import Principal, ProjectMembership

    factory, scenario, _, _ = managed_store
    run_id = await seed_run(factory, scenario, harness=FIRST)
    async with factory() as db:
        principal = (await db.scalars(select(Principal).where(Principal.agent_actor_id == scenario.actors[0]))).one()
        membership = (await db.scalars(select(ProjectMembership).where(
            ProjectMembership.principal_id == principal.id))).one()
        membership.role = "viewer"
        await db.commit()
    async with worker(scenario) as agent:
        refused = await declare(agent, run_id, RESUMED)
    assert refused.status_code == 403, refused.text
    assert (await stored(factory))[0] == []


async def test_the_feature_is_listed_for_clients():
    assert "run-harness-sessions-v1" in SERVER_FEATURES


def test_a_run_response_that_did_not_read_declarations_omits_them():
    now = utc_now()
    legacy = AgentRunResponse(id=1, task_id=1, actor_id=1, status="running", metadata={}, artifact_links=[],
                              started_at=now)
    # Begin, finish and stored receipts do not read the declarations and report neither field.
    assert {"harness", "harness_sessions"}.isdisjoint(legacy.model_dump(mode="json"))
    assert AgentRunResponse.model_validate(legacy.model_dump(mode="json")) == legacy
