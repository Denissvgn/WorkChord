"""An assigned verifier declares the runtime sessions of its review; assignment reads return them in order."""

import json

import pytest
from pydantic import ValidationError
from sqlalchemy import select

from app import mcp_agent_tools
from app.commands import command_transaction
from app.models.agent import AgentActor, AgentHarnessSession, AgentTaskAssignment
from app.models.identity import Principal, ProjectMembership
from app.models.task import Task
from app.schemas.agent import AgentHarnessSession as HarnessPair
from app.server_features import SERVER_FEATURES
from tests.test_delivery_scenarios import delivery_store
from tests.test_managed_authority import client, managed_store
from tests.test_observer_sessions import local_store


FIRST = {"kind": "claude-code", "session_id": "7f3c2a10-5b6e-4d1a-9c2f-0e8b1a2c3d4e"}
RESUMED = {"kind": "claude-code", "session_id": "thread_01J9ZK"}

MALFORMED = [
    {"kind": "claude-code"},
    {"kind": "claude-code", "session_id": "7f3c", "path": "/home/me/.claude"},
    {"kind": "Claude Code", "session_id": "7f3c"},
    {"kind": "claude-code", "session_id": ""},
    {"kind": "claude-code", "session_id": "/home/me/.claude/projects/x/7f3c.jsonl"},
    {"kind": "claude-code", "session_id": "C:\\Users\\me\\session"},
    {"kind": "claude-code", "session_id": "x" * 256},
    {"kind": "claude-code", "session_id": "pmag_" + "a" * 40},
]


async def seed_review(factory, scenario, *, scopes=("verification:read", "verification:write", "assignments:read")):
    """A live verification assignment for the verifier on the resolved task, and an execution one for the worker."""
    async with factory() as db:
        verifier = await db.get(AgentActor, scenario.actors[1])
        verifier.scopes = json.dumps(list(scopes))
        worker = await db.get(AgentActor, scenario.actors[0])
        worker.scopes = json.dumps(["work:execute", "verification:write", "assignments:read"])
        resolved = await db.get(Task, scenario.tasks["resolved"])
        planned = await db.get(Task, scenario.tasks["planned"])
        review = AgentTaskAssignment(task_id=resolved.id, actor_id=verifier.id, purpose="verification",
                                     state="queued", task_version=resolved.version)
        execution = AgentTaskAssignment(task_id=planned.id, actor_id=worker.id, purpose="execution",
                                        state="queued", task_version=planned.version)
        db.add_all([review, execution])
        await db.commit()
        return review.id, execution.id


def declare(agent, assignment_id, body):
    return agent.post(f"/api/agent/me/reviews/{assignment_id}/harness-sessions", json=body)


def verifier(scenario):
    return client(**{"X-Agent-API-Key": scenario.actor_keys[1]})


def worker(scenario):
    return client(**{"X-Agent-API-Key": scenario.actor_keys[0]})


@pytest.mark.parametrize("body", MALFORMED)
def test_a_malformed_path_like_or_credential_shaped_pair_is_refused(body):
    with pytest.raises(ValidationError):
        HarnessPair.model_validate(body)


async def test_the_assigned_verifier_declares_first_and_resumed_sessions_in_order(local_store):
    factory, scenario, _ = local_store
    review_id, execution_id = await seed_review(factory, scenario)
    async with verifier(scenario) as agent:
        first = await declare(agent, review_id, FIRST)
        assert first.status_code == 200, first.text
        assert first.json() == {"assignment_id": review_id, "task_id": scenario.tasks["resolved"], "recorded": True,
                                "harness": FIRST, "harness_sessions": [FIRST]}
        resumed = await declare(agent, review_id, RESUMED)
        assert resumed.json()["harness"] == FIRST
        assert resumed.json()["harness_sessions"] == [FIRST, RESUMED]
        repeated = await declare(agent, review_id, FIRST)
        assert repeated.status_code == 200, repeated.text
        assert repeated.json()["recorded"] is False
        assert repeated.json()["harness_sessions"] == [FIRST, RESUMED]

        rows = (await agent.get("/api/agent/assignments")).json()
        own = {row["id"]: row for row in rows}[review_id]
        assert own["harness"] == FIRST and own["harness_sessions"] == [FIRST, RESUMED]
        queue = await agent.get("/api/agent/me/reviews")
        assert queue.status_code == 200, queue.text
        [item] = queue.json()["items"]
        assert item["assignment"]["harness"] == FIRST
        assert item["assignment"]["harness_sessions"] == [FIRST, RESUMED]
    async with client() as browser:
        rows = {row["id"]: row for row in (await browser.get("/api/agent/assignments")).json()}
        assert rows[review_id]["harness"] == FIRST
        assert rows[review_id]["harness_sessions"] == [FIRST, RESUMED]
        # An assignment without a declaration reads as none, not as missing.
        assert rows[execution_id]["harness"] is None and rows[execution_id]["harness_sessions"] == []
        page = await browser.get("/api/agent/assignments/page")
        assert {row["id"]: row["harness_sessions"] for row in page.json()["items"]}[review_id] == [FIRST, RESUMED]
    async with factory() as db:
        stored = (await db.scalars(select(AgentHarnessSession).order_by(AgentHarnessSession.position))).all()
        assert [(row.position, row.harness_session_id, row.actor_id, row.task_id) for row in stored] == [
            (1, FIRST["session_id"], scenario.actors[1], scenario.tasks["resolved"]),
            (2, RESUMED["session_id"], scenario.actors[1], scenario.tasks["resolved"]),
        ]


async def test_other_actors_other_purposes_and_closed_reviews_are_refused(local_store):
    factory, scenario, _ = local_store
    review_id, execution_id = await seed_review(factory, scenario)
    async with worker(scenario) as other:
        refused = await declare(other, review_id, FIRST)
        assert refused.status_code == 403, refused.text
        assert refused.json()["detail"]["code"] == "agent_permission_denied"
        own_execution = await declare(other, execution_id, FIRST)
        assert own_execution.status_code == 409, own_execution.text
    async with client() as anonymous:
        assert (await declare(anonymous, review_id, FIRST)).status_code == 401
    async with verifier(scenario) as agent:
        assert (await declare(agent, 999_999, FIRST)).status_code == 404
        for body in MALFORMED:
            response = await declare(agent, review_id, body)
            assert response.status_code == 422, (body, response.text)
        async with factory() as db:
            (await db.get(AgentTaskAssignment, review_id)).state = "fulfilled"
            await db.commit()
        closed = await declare(agent, review_id, FIRST)
        assert closed.status_code == 409, closed.text
    async with factory() as db:
        assert (await db.scalars(select(AgentHarnessSession))).all() == []


async def test_a_verifier_without_verification_write_cannot_declare(local_store):
    factory, scenario, _ = local_store
    review_id, _ = await seed_review(factory, scenario, scopes=("verification:read", "assignments:read"))
    async with verifier(scenario) as agent:
        response = await declare(agent, review_id, FIRST)
    assert response.status_code == 403, response.text


async def test_an_assignment_keeps_a_bounded_number_of_sessions(local_store, monkeypatch):
    from app.services import agent_work_service

    factory, scenario, _ = local_store
    review_id, _ = await seed_review(factory, scenario)
    monkeypatch.setattr(agent_work_service, "MAX_ASSIGNMENT_HARNESS_SESSIONS", 2)
    async with verifier(scenario) as agent:
        assert (await declare(agent, review_id, FIRST)).status_code == 200
        assert (await declare(agent, review_id, RESUMED)).status_code == 200
        full = await declare(agent, review_id, {"kind": "codex", "session_id": "third"})
        assert full.status_code == 409, full.text
        # A pair already declared is still accepted once the bound is reached.
        assert (await declare(agent, review_id, RESUMED)).json()["recorded"] is False


async def test_the_mcp_tool_declares_through_the_same_command(local_store):
    factory, scenario, _ = local_store
    review_id, _ = await seed_review(factory, scenario)
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[1])
        async with command_transaction(db):
            result = await mcp_agent_tools.declare_review_harness_session(db, actor, review_id, FIRST)
    assert result["harness_sessions"] == [FIRST] and result["recorded"] is True
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[1])
        with pytest.raises(ValidationError):
            await mcp_agent_tools.declare_review_harness_session(db, actor, review_id, MALFORMED[4])


async def managed_verifier(factory, scenario, role):
    async with factory() as db:
        principal = Principal(kind="agent", display_name="Verifier", agent_actor_id=scenario.actors[1])
        db.add(principal)
        await db.flush()
        if role is not None:
            db.add(ProjectMembership(principal_id=principal.id, project_id=scenario.projects[0], role=role))
        await db.commit()


async def test_a_managed_verifier_needs_its_project_review_role_and_people_read_only_their_projects(managed_store):
    factory, scenario, tokens, _ = managed_store
    review_id, _ = await seed_review(factory, scenario)
    await managed_verifier(factory, scenario, None)
    async with verifier(scenario) as agent:
        # Outside its projects the assignment is not visible at all.
        hidden = await declare(agent, review_id, FIRST)
    assert hidden.status_code == 404, hidden.text
    async with factory() as db:
        principal = (await db.scalars(select(Principal).where(Principal.agent_actor_id == scenario.actors[1]))).one()
        membership = ProjectMembership(principal_id=principal.id, project_id=scenario.projects[0], role="viewer")
        db.add(membership)
        await db.commit()
    async with verifier(scenario) as agent:
        refused = await declare(agent, review_id, FIRST)
    assert refused.status_code == 403, refused.text
    assert refused.json()["detail"]["code"] == "permission_denied"
    async with factory() as db:
        membership = (await db.scalars(select(ProjectMembership).where(
            ProjectMembership.principal_id == principal.id))).one()
        membership.role = "reviewer"
        await db.commit()
    async with verifier(scenario) as agent:
        accepted = await declare(agent, review_id, FIRST)
    assert accepted.status_code == 200, accepted.text
    async with client(tokens[0]) as person:
        rows = {row["id"]: row for row in (await person.get("/api/agent/assignments")).json()}
        assert rows[review_id]["harness"] == FIRST and rows[review_id]["harness_sessions"] == [FIRST]
    async with client(tokens[1]) as other:
        response = await other.get("/api/agent/assignments")
        assert response.status_code == 200, response.text
        assert review_id not in {row["id"] for row in response.json()}
        assert FIRST["session_id"] not in response.text


async def test_the_feature_is_listed_for_clients():
    assert "verification-harness-sessions-v1" in SERVER_FEATURES


async def test_an_older_verdict_payload_and_responses_without_declarations_are_unchanged():
    from app.schemas.agent import AgentReviewVerdict, AgentTaskAssignmentResponse
    from app.utils.time import utc_now

    verdict = AgentReviewVerdict.model_validate({"assignment_id": 1, "verdict": "pass", "expected_task_version": 1,
                                                 "evidence": {"inspection": "Complete"}})
    assert "harness" not in verdict.model_dump()
    with pytest.raises(ValidationError):
        AgentReviewVerdict.model_validate({"assignment_id": 1, "verdict": "pass", "expected_task_version": 1,
                                           "evidence": {"inspection": "Complete"}, "harness": FIRST})
    now = utc_now()
    legacy = AgentTaskAssignmentResponse(id=1, task_id=1, actor_id=1, purpose="verification", queue_class="normal",
                                         state="queued", queue_rank=1, task_version=1, created_at=now, updated_at=now)
    # A response that did not read declarations, such as a stored receipt, omits both fields.
    assert {"harness", "harness_sessions"}.isdisjoint(legacy.model_dump(mode="json"))
    assert AgentTaskAssignmentResponse.model_validate(legacy.model_dump(mode="json")) == legacy


async def test_a_declared_review_still_records_its_verdict_and_then_takes_no_more_sessions(local_store):
    factory, scenario, _ = local_store
    review_id, _ = await seed_review(factory, scenario)
    async with factory() as db:
        version = (await db.get(Task, scenario.tasks["resolved"])).version
    headers = {"Idempotency-Key": "declared-review", "X-Agent-Rationale": "Independent inspection",
               "X-Correlation-ID": "declared-review"}
    async with verifier(scenario) as agent:
        assert (await declare(agent, review_id, FIRST)).status_code == 200
        verdict = await agent.post("/api/agent/me/reviews/verdict", headers=headers, json={
            "assignment_id": review_id, "verdict": "pass", "expected_task_version": version,
            "evidence": {"inspection": "Complete"}})
        assert verdict.status_code == 200, verdict.text
        assert verdict.json()["review_assignment"]["state"] == "fulfilled"
        late = await declare(agent, review_id, RESUMED)
        assert late.status_code == 409, late.text
    async with client() as browser:
        rows = {row["id"]: row for row in (await browser.get("/api/agent/assignments")).json()}
    assert rows[review_id]["state"] == "fulfilled" and rows[review_id]["harness_sessions"] == [FIRST]
