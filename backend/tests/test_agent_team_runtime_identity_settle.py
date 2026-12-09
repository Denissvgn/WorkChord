"""A changed runtime identity settles on an operator's acknowledgement, and a refused instance is not contact."""

from __future__ import annotations

import json
from datetime import timedelta

import httpx
import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.main import app
from app.models.agent import AgentActor, TaskEvent
from app.models.identity import CommandAudit, Principal, WorkspaceMembership
from app.models.user_session import UserSession
from app.schemas.agent_planning import AgentPlanningCommandContext
from app.schemas.agent_team_setup import AgentTeamRuntimeIdentityChangeAcknowledgement
from app.services.agent_service import AgentService, hash_api_key
from app.services.agent_team_setup_service import AgentTeamSetupConflictError, AgentTeamSetupService
from app.services.identity_service import digest
from app.utils.time import utc_now
from tests.test_agent_team_runtime_identity import (
    WORKER,
    acknowledgement_for,
    stored,
    team,
    worker_status,
)
from tests.test_agent_team_setup import operator
from tests.test_agent_team_setup_stored_contract import TOPOLOGY_KEY, operator_client
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)
from tests.test_managed_authority import managed_store  # noqa: F401  (fixture)

pytestmark = pytest.mark.usefixtures("deployed_agent_skill_release")
EVENT = "agent.team_runtime_identity_change_acknowledged"
SETTLE_PATH = f"/api/agent/team-setup/members/{WORKER}/runtime-identity/acknowledge-change"
MANAGED_ADMIN_KEY = "managed-operator-fixture"
ADMIN_AGENT_KEY = "settle-identity-admin-agent-key"


def command(key: str = "settle-identity-1") -> AgentPlanningCommandContext:
    return AgentPlanningCommandContext(
        idempotency_key=key,
        rationale="The new runtime instance is ours",
        correlation_id="settle-identity",
    )


def settle_request(previous: str, acknowledged: str | None) -> AgentTeamRuntimeIdentityChangeAcknowledgement:
    return AgentTeamRuntimeIdentityChangeAcknowledgement(
        topology_key=TOPOLOGY_KEY, previous_instance_id=previous, acknowledged_instance_id=acknowledged
    )


async def changed_team(db: AsyncSession):
    """A worker whose seat was taken by a runtime without an identity after the genuine one acknowledged."""

    service, sink, handoff = await team(db)
    db.info.pop("authority", None)
    first = await service.acknowledge_runtime(
        sink.keys[WORKER], acknowledgement_for(handoff, identity=handoff.runtime_instance_id)
    )
    second = acknowledgement_for(handoff, expected_previous_acknowledgement_digest=first.acknowledgement_digest)
    await service.acknowledge_runtime(sink.keys[WORKER], second)
    member = await worker_status(service)
    assert member.runtime_identity.state == "changed"
    return service, sink, handoff, second


async def backdate_contact(db: AsyncSession, actor_id: int, days: int = 30) -> None:
    actor = await db.get(AgentActor, actor_id)
    assert actor is not None
    actor.last_seen_at = utc_now() - timedelta(days=days)
    await db.commit()


async def last_seen(db: AsyncSession, actor_id: int):
    return await db.scalar(
        select(AgentActor.last_seen_at).where(AgentActor.id == actor_id).execution_options(populate_existing=True)
    )


async def test_a_change_stays_until_an_operator_names_both_identities(db_session: AsyncSession) -> None:
    service, sink, handoff, second = await changed_team(db_session)
    previous = handoff.runtime_instance_id

    # Nothing the runtime sends settles the change: the same acknowledgement again is a replay.
    await service.acknowledge_runtime(sink.keys[WORKER], second)
    assert (await worker_status(service)).runtime_identity.state == "changed"

    # The operator must name the change on record; another pair is refused and changes nothing.
    for wrong in (settle_request("rti-" + "1" * 32, None), settle_request(previous, "rti-" + "2" * 32)):
        with pytest.raises(AgentTeamSetupConflictError) as refused:
            await service.acknowledge_runtime_identity_change(operator(), WORKER, wrong, command=command("wrong"))
        assert refused.value.code == "agent_team_runtime_identity_change_mismatch"
        assert refused.value.context["previous_instance_id"] == previous
        assert refused.value.context["acknowledged_instance_id"] is None
        await db_session.rollback()
    assert (await worker_status(service)).runtime_identity.state == "changed"

    receipt = await service.acknowledge_runtime_identity_change(
        operator(), WORKER, settle_request(previous, None), command=command()
    )
    assert receipt.actor_key == WORKER
    assert receipt.previous_instance_id == previous and receipt.acknowledged_instance_id is None
    settled = (await worker_status(service)).runtime_identity
    # The acknowledgement carried no identity, so the settled member reads as identity unknown, not changed.
    assert settled.state == "unknown"
    assert settled.changed_at is None and settled.previous_instance_id is None
    record = await stored(db_session)
    assert record.runtime_identity_changed_at is None and record.previous_runtime_instance_id is None

    # The audit event names the member and both identities.
    events = (await db_session.scalars(select(TaskEvent).where(TaskEvent.event_type == EVENT))).all()
    assert len(events) == 1
    payload = json.loads(events[0].payload)
    assert payload["actor_key"] == WORKER and payload["topology_key"] == TOPOLOGY_KEY
    assert payload["previous_instance_id"] == previous
    assert "acknowledged_instance_id" in payload and payload["acknowledged_instance_id"] is None
    assert payload["rationale"] == "The new runtime instance is ours"
    assert events[0].idempotency_key == "settle-identity-1"

    # A retry with the same key returns the same receipt; the key cannot settle anything else.
    again = await service.acknowledge_runtime_identity_change(
        operator(), WORKER, settle_request(previous, None), command=command()
    )
    assert again == receipt
    with pytest.raises(AgentTeamSetupConflictError) as reused:
        await service.acknowledge_runtime_identity_change(
            operator(), WORKER, settle_request(previous, "rti-" + "3" * 32), command=command()
        )
    assert reused.value.code == "agent_team_idempotency_key_reused"
    # With nothing left to settle, a new command says so.
    with pytest.raises(AgentTeamSetupConflictError) as nothing:
        await service.acknowledge_runtime_identity_change(
            operator(), WORKER, settle_request(previous, None), command=command("settle-identity-2")
        )
    assert nothing.value.code == "agent_team_runtime_identity_not_changed"


async def test_a_new_change_after_settling_is_recorded_again(db_session: AsyncSession) -> None:
    service, sink, handoff, _ = await changed_team(db_session)
    await service.acknowledge_runtime_identity_change(
        operator(), WORKER, settle_request(handoff.runtime_instance_id, None), command=command()
    )
    db_session.info.pop("authority", None)
    # The genuine runtime returns with its identity: that is a change from the identity-less one only when
    # one had an identity before, so returning from none is an adoption and reads as current.
    current_digest = (await stored(db_session)).runtime_acknowledgement_digest
    await service.acknowledge_runtime(
        sink.keys[WORKER],
        acknowledgement_for(
            handoff, identity=handoff.runtime_instance_id, expected_previous_acknowledgement_digest=current_digest
        ),
    )
    assert (await worker_status(service)).runtime_identity.state == "current"
    # A runtime without the identity takes the seat again: a fresh change, which stays until settled.
    digest = (await stored(db_session)).runtime_acknowledgement_digest
    await service.acknowledge_runtime(
        sink.keys[WORKER], acknowledgement_for(handoff, expected_previous_acknowledgement_digest=digest)
    )
    again = (await worker_status(service)).runtime_identity
    assert again.state == "changed" and again.previous_instance_id == handoff.runtime_instance_id


async def test_only_an_operator_settles_a_change(db_session: AsyncSession) -> None:
    service, _, handoff, _ = await changed_team(db_session)
    worker = await db_session.get(AgentActor, (await stored(db_session)).actor_id)
    from app.services.agent_service import AgentPermissionError

    with pytest.raises(AgentPermissionError):
        await service.acknowledge_runtime_identity_change(
            worker, WORKER, settle_request(handoff.runtime_instance_id, None), command=command()
        )
    assert (await worker_status(service)).runtime_identity.state == "changed"


async def test_a_member_cannot_settle_a_change_of_its_own_identity(db_session: AsyncSession) -> None:
    from fastapi import HTTPException

    from app.routers.agent import _handle_agent_error
    from app.services.agent_team_setup_service import AgentTeamSetupPermissionError

    service, _, handoff, _ = await changed_team(db_session)
    record = await stored(db_session)
    member = await db_session.get(AgentActor, record.actor_id)
    # Even with operator scope, the member whose seat changed cannot vouch for the instance that took it.
    member_as_admin = AgentActor(
        id=member.id, name=member.name, display_name=member.display_name, api_key_hash="x",
        scopes='["admin"]', enabled=True, lifecycle_state="active", role=member.role, created_at=utc_now(),
    )
    with pytest.raises(AgentTeamSetupPermissionError) as refused:
        await service.acknowledge_runtime_identity_change(
            member_as_admin, WORKER, settle_request(handoff.runtime_instance_id, None), command=command()
        )
    assert refused.value.code == "agent_team_runtime_identity_self_acknowledgement"
    with pytest.raises(HTTPException) as http:
        _handle_agent_error(refused.value, structured=True)
    assert http.value.status_code == 403
    assert http.value.detail["code"] == "agent_team_runtime_identity_self_acknowledgement"
    await db_session.rollback()
    assert (await worker_status(service)).runtime_identity.state == "changed"
    assert not (await db_session.scalars(select(TaskEvent).where(TaskEvent.event_type == EVENT))).all()


async def test_the_operator_command_over_http_is_audited(
    db_session: AsyncSession, monkeypatch: pytest.MonkeyPatch
) -> None:
    service, _, handoff, _ = await changed_team(db_session)
    path = f"/api/agent/team-setup/members/{WORKER}/runtime-identity/acknowledge-change"
    headers = {"Idempotency-Key": "settle-http", "X-Agent-Rationale": "Seen", "X-Correlation-ID": "settle-http"}
    body = {"topology_key": TOPOLOGY_KEY, "previous_instance_id": handoff.runtime_instance_id,
            "acknowledged_instance_id": None}
    async with operator_client(db_session, monkeypatch) as client:
        # Both identities must be named: leaving the new one out is not the same as naming none.
        missing = await client.post(
            path, headers=headers, json={key: value for key, value in body.items() if key != "acknowledged_instance_id"}
        )
        assert missing.status_code == 422, missing.text
        response = await client.post(path, headers=headers, json=body)
        assert response.status_code == 200, response.text
        assert response.json()["previous_instance_id"] == handoff.runtime_instance_id
        unknown = await client.post(path.replace(WORKER, "nobody"), headers={**headers, "Idempotency-Key": "x"}, json=body)
        assert unknown.status_code == 409 and unknown.json()["detail"]["code"] == "agent_team_member_not_found"
    assert (await worker_status(service)).runtime_identity.state == "unknown"
    audits = (
        await db_session.scalars(select(CommandAudit).where(CommandAudit.action == "agent_team_topology_members:edit"))
    ).all()
    settled = [a for a in audits if "runtime_identity_changed_at" in a.details["changed_fields"]]
    assert settled and settled[-1].principal_id is not None


async def test_a_refused_instance_is_not_contact_and_the_member_stays_stale(db_session: AsyncSession) -> None:
    service, sink, handoff = await team(db_session)
    db_session.info.pop("authority", None)
    await service.acknowledge_runtime(sink.keys[WORKER], acknowledgement_for(handoff, identity=handoff.runtime_instance_id))
    actor_id = (await stored(db_session)).actor_id
    assert (await worker_status(service)).connection_state == "observed"
    await backdate_contact(db_session, actor_id)
    assert (await worker_status(service)).connection_state == "stale"
    before = await last_seen(db_session, actor_id)

    with pytest.raises(AgentTeamSetupConflictError):
        await service.acknowledge_runtime(sink.keys[WORKER], acknowledgement_for(handoff, identity="rti-" + "7" * 32))
    # The refused instance goes on using the member's key, and nothing else arrives.
    for _ in range(3):
        assert await AgentService(db_session).authenticate(sink.keys[WORKER]) is not None
    assert await last_seen(db_session, actor_id) == before
    member = await worker_status(service)
    assert member.connection_state == "stale"
    assert "runtime_stale" in member.blocker_codes
    assert member.runtime_identity.refused_instance_id is not None


async def test_after_a_refusal_the_accepted_instance_is_contact_again(db_session: AsyncSession) -> None:
    service, sink, handoff = await team(db_session)
    genuine = acknowledgement_for(handoff, identity=handoff.runtime_instance_id)
    db_session.info.pop("authority", None)
    await service.acknowledge_runtime(sink.keys[WORKER], genuine)
    actor_id = (await stored(db_session)).actor_id
    await backdate_contact(db_session, actor_id)
    with pytest.raises(AgentTeamSetupConflictError):
        await service.acknowledge_runtime(sink.keys[WORKER], acknowledgement_for(handoff, identity="rti-" + "6" * 32))
    await AgentService(db_session).authenticate(sink.keys[WORKER])
    assert (await worker_status(service)).connection_state == "stale"

    # The accepted instance acknowledges again: the refusal ends and that acknowledgement is contact.
    await service.acknowledge_runtime(sink.keys[WORKER], genuine)
    member = await worker_status(service)
    assert member.runtime_identity.refused_instance_id is None
    assert member.connection_state == "observed"
    # Later requests refresh the evidence as before.
    await backdate_contact(db_session, actor_id)
    await AgentService(db_session).authenticate(sink.keys[WORKER])
    assert (await worker_status(service)).connection_state == "observed"


async def test_a_refusal_before_the_first_acknowledgement_leaves_the_member_unobserved(db_session: AsyncSession) -> None:
    service, sink, handoff = await team(db_session)
    db_session.info.pop("authority", None)
    with pytest.raises(AgentTeamSetupConflictError):
        await service.acknowledge_runtime(sink.keys[WORKER], acknowledgement_for(handoff, identity="rti-" + "5" * 32))
    assert (await worker_status(service)).connection_state == "unobserved"
    await service.acknowledge_runtime(sink.keys[WORKER], acknowledgement_for(handoff, identity=handoff.runtime_instance_id))
    member = await worker_status(service)
    assert member.connection_state == "observed" and member.runtime_identity.refused_instance_id is None


async def test_settling_and_refused_contact_on_each_database(delivery_store) -> None:
    factory, _, _ = delivery_store
    async with factory() as db:
        service, sink, handoff, _ = await changed_team(db)
        actor_id = (await stored(db)).actor_id
        await backdate_contact(db, actor_id)
        with pytest.raises(AgentTeamSetupConflictError):
            await service.acknowledge_runtime(sink.keys[WORKER], acknowledgement_for(handoff, identity="rti-" + "4" * 32))
        await AgentService(db).authenticate(sink.keys[WORKER])
        member = await worker_status(service)
        assert member.connection_state == "stale" and member.runtime_identity.state == "changed"

        await service.acknowledge_runtime_identity_change(
            operator(), WORKER, settle_request(handoff.runtime_instance_id, None), command=command("each-db")
        )
        member = await worker_status(service)
        assert member.runtime_identity.state == "unknown" and member.runtime_identity.changed_at is None
        # Settling the change is not contact either: the refusal still stands.
        assert member.connection_state == "stale"
        assert member.runtime_identity.refused_instance_id is not None


def settle_headers(key: str) -> dict[str, str]:
    return {"Idempotency-Key": key, "X-Agent-Rationale": "Seen", "X-Correlation-ID": key}


def settle_body(previous: str) -> dict[str, str | None]:
    return {"topology_key": TOPOLOGY_KEY, "previous_instance_id": previous, "acknowledged_instance_id": None}


def managed_client(token: str | None = None, **headers: str) -> httpx.AsyncClient:
    if token is not None:
        headers.update({"X-CSRF-Token": "csrf-0", "Origin": "https://test"})
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test",
                             cookies={"workchord_session": token} if token else {}, headers=headers)


async def changed_member_state(factory) -> str:
    async with factory() as db:
        return (await worker_status(AgentTeamSetupService(db))).runtime_identity.state


async def test_an_admin_session_confirms_admin_access_before_settling_a_change(managed_store) -> None:
    factory, _, tokens, ids = managed_store
    async with factory() as db:
        _, _, handoff, _ = await changed_team(db)
        db.add(WorkspaceMembership(principal_id=ids[0], role="operator"))
        await db.commit()
    previous = handoff.runtime_instance_id
    async with managed_client(tokens[0]) as admin:
        refused = await admin.post(SETTLE_PATH, headers=settle_headers("settle-session"), json=settle_body(previous))
        assert refused.status_code == 403, refused.text
        assert refused.json()["detail"]["code"] == "step_up_required"
        assert "elevate_url" in refused.json()["detail"]
        assert await changed_member_state(factory) == "changed"

        async with factory() as db:
            session = await db.scalar(select(UserSession).where(UserSession.session_token_hash == digest(tokens[0])))
            session.elevated_until = utc_now() + timedelta(minutes=10)
            await db.commit()
        # The same command, sent again once the session holds a live elevation, settles the change.
        settled = await admin.post(SETTLE_PATH, headers=settle_headers("settle-session"), json=settle_body(previous))
        assert settled.status_code == 200, settled.text
        assert settled.json()["previous_instance_id"] == previous
    assert await changed_member_state(factory) == "unknown"
    async with factory() as db:
        events = (await db.scalars(select(TaskEvent).where(TaskEvent.event_type == EVENT))).all()
        assert [event.idempotency_key for event in events] == ["settle-session"]


async def admin_agent(db: AsyncSession, workspace_role: str | None) -> int:
    """An agent holding the admin scope, with the given workspace role or none; returns its principal ID."""

    agent = AgentActor(name="settle-identity-admin", display_name="Settle Identity Admin",
                       api_key_hash=hash_api_key(ADMIN_AGENT_KEY), scopes='["admin"]', enabled=True, role="pm")
    db.add(agent)
    await db.flush()
    principal = Principal(kind="agent", display_name=agent.display_name, agent_actor_id=agent.id)
    db.add(principal)
    await db.flush()
    if workspace_role is not None:
        db.add(WorkspaceMembership(principal_id=principal.id, role=workspace_role))
    await db.commit()
    return principal.id


@pytest.mark.parametrize("credential", ["admin_key", "agent_key"])
async def test_the_admin_key_and_an_admin_agent_key_settle_without_confirming(managed_store, credential) -> None:
    factory, _, _, _ = managed_store
    async with factory() as db:
        _, _, handoff, _ = await changed_team(db)
        # An admin agent that is also a workspace operator: the strongest agent key there is, and still not a session.
        await admin_agent(db, "operator")
    header = {"X-Admin-API-Key": MANAGED_ADMIN_KEY} if credential == "admin_key" else {"X-Agent-API-Key": ADMIN_AGENT_KEY}
    async with managed_client(**header) as caller:
        settled = await caller.post(
            SETTLE_PATH, headers=settle_headers(f"settle-{credential}"), json=settle_body(handoff.runtime_instance_id)
        )
        assert settled.status_code == 200, settled.text
    assert await changed_member_state(factory) == "unknown"


def assert_workspace_role_refusal(response: httpx.Response, principal_id: int, workspace_role: str | None) -> None:
    assert response.status_code == 403, response.text
    detail = response.json()["detail"]
    assert detail["code"] == "workspace_role_required"
    assert detail["principal_id"] == principal_id and detail["workspace_role"] == workspace_role
    assert "operator role" in detail["message"]
    step = detail["next_step"]
    assert (step["kind"], step["authority"]) == ("grant_agent_workspace_role", "workspace_owner")
    assert step["commands"] == {"rest": "PUT /api/auth/workspace-members/{principal_id}"}


@pytest.mark.parametrize("workspace_role", [None, "member"])
async def test_an_admin_agent_key_without_the_operator_role_is_told_to_get_it(managed_store, workspace_role) -> None:
    factory, _, _, _ = managed_store
    async with factory() as db:
        _, _, handoff, _ = await changed_team(db)
        principal_id = await admin_agent(db, workspace_role)
    previous = handoff.runtime_instance_id
    async with managed_client(**{"X-Agent-API-Key": ADMIN_AGENT_KEY}) as caller:
        # Refused before the member lookup: a member the key cannot see and one that does not exist read the same.
        for path in (SETTLE_PATH, SETTLE_PATH.replace(WORKER, "nobody")):
            refused = await caller.post(path, headers=settle_headers("settle-no-role"), json=settle_body(previous))
            assert_workspace_role_refusal(refused, principal_id, workspace_role)
        assert await changed_member_state(factory) == "changed"
        async with factory() as db:
            assert not (await db.scalars(select(TaskEvent).where(TaskEvent.event_type == EVENT))).all()
            # The next step: the owner gives the agent the operator role, and the same command then settles.
            membership = await db.get(WorkspaceMembership, principal_id)
            if membership is None:
                db.add(WorkspaceMembership(principal_id=principal_id, role="operator"))
            else:
                membership.role = "operator"
            await db.commit()
        settled = await caller.post(SETTLE_PATH, headers=settle_headers("settle-no-role"), json=settle_body(previous))
        assert settled.status_code == 200, settled.text
    assert await changed_member_state(factory) == "unknown"


async def test_an_admin_agent_key_without_a_workspace_role_cannot_apply_a_team(managed_store) -> None:
    from tests.test_agent_team_setup import example_payload

    factory, _, _, _ = managed_store
    async with factory() as db:
        principal_id = await admin_agent(db, None)
    body = {"manifest": example_payload(), "expected_topology_revision": 0, "plan_digest": "0" * 64,
            "approved_action_ids": ["create-member"]}
    async with managed_client(**{"X-Agent-API-Key": ADMIN_AGENT_KEY}) as caller:
        refused = await caller.post("/api/agent/team-setup/apply", headers=settle_headers("apply-no-role"), json=body)
    assert_workspace_role_refusal(refused, principal_id, None)


async def test_an_admin_agent_key_without_a_workspace_role_cannot_plan_a_team(managed_store, monkeypatch) -> None:
    from app.config import get_settings
    from tests.test_agent_team_setup import example_payload

    factory, _, _, _ = managed_store
    async with factory() as db:
        principal_id = await admin_agent(db, None)
    body = {"manifest": example_payload(), "expected_topology_revision": 0}
    async with managed_client(**{"X-Agent-API-Key": ADMIN_AGENT_KEY}) as caller:
        # A plan from the rows the key can see would list hidden members as missing: refused instead.
        refused = await caller.post("/api/agent/team-setup/plan", json=body)
        assert_workspace_role_refusal(refused, principal_id, None)
        # A trusted-local admin agent is an operator without a workspace role.
        monkeypatch.setenv("WORKCHORD_AUTH_MODE", "trusted_local")
        get_settings.cache_clear()
        local = await caller.post("/api/agent/team-setup/plan", json=body)
        assert local.status_code == 200, local.text
        monkeypatch.setenv("WORKCHORD_AUTH_MODE", "managed")
        get_settings.cache_clear()
        async with factory() as db:
            db.add(WorkspaceMembership(principal_id=principal_id, role="operator"))
            await db.commit()
        planned = await caller.post("/api/agent/team-setup/plan", json=body)
        assert planned.status_code == 200, planned.text
    async with managed_client(**{"X-Admin-API-Key": MANAGED_ADMIN_KEY}) as admin:
        by_admin_key = await admin.post("/api/agent/team-setup/plan", json=body)
        assert by_admin_key.status_code == 200, by_admin_key.text
    assert by_admin_key.json()["plan_digest"] == planned.json()["plan_digest"] == local.json()["plan_digest"]


@pytest.mark.postgresql
@pytest.mark.allow_network
async def test_a_concurrent_duplicate_replays_the_receipt(postgres_schema_database) -> None:
    """Two requests with one idempotency key: the second waits on the member lock and replays the first's receipt."""

    import asyncio

    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

    engine = create_async_engine(postgres_schema_database.url)
    try:
        factory = async_sessionmaker(engine, expire_on_commit=False)
        async with factory() as db:
            _, _, handoff, _ = await changed_team(db)
        request = settle_request(handoff.runtime_instance_id, None)

        async def settle():
            async with factory() as db:
                return await AgentTeamSetupService(db).acknowledge_runtime_identity_change(
                    operator(), WORKER, request, command=command("concurrent")
                )

        first, second = await asyncio.gather(settle(), settle())
        assert first == second
        async with factory() as db:
            events = (await db.scalars(select(TaskEvent).where(TaskEvent.event_type == EVENT))).all()
            assert len(events) == 1
    finally:
        await engine.dispose()
