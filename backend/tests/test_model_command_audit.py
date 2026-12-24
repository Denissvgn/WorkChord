"""Model commands: one transaction, one receipt and an exact audit trail for each."""

from __future__ import annotations

import asyncio
import json
from collections import Counter
from contextlib import asynccontextmanager
from typing import Any

import httpx
import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app import mcp_agent_tools, mcp_server
from app.authority import Authority
from app.commands import command_transaction
from app.config import get_settings
from app.database import get_db
from app.main import app as main_app
from app.models.agent import (
    AgentActor,
    AgentIdempotencyRecord,
    AgentModelBinding,
    AgentModelCatalogEntry,
    AgentTaskAssignment,
    TaskEvent,
)
from app.models.identity import CommandAudit, Principal, WorkspaceAuthorityState
from app.models.model_card import ModelCard, ModelCardCatalogLink
from app.models.routing_qualification import RoutingQualificationKey, RoutingQualificationKeyRevision
from app.schemas.agent_planning import AgentPlanningCommandContext
from app.schemas.agent_routing import (
    AgentModelBindingCreate,
    AgentModelBindingUpdate,
    AgentModelCatalogCreate,
    AgentModelCatalogUpdate,
)
from app.schemas.model_card import ModelCardCreate, ModelCardImportRequest, ModelCardUpdate
from app.schemas.routing_qualification import RoutingQualificationKeyDeclare, RoutingQualificationKeyRevise
from app.services.agent_model_catalog_service import AgentModelCatalogService, AgentModelConflictError
from app.services.agent_service import hash_api_key
from app.services.model_card_service import ModelCardRefusedError, ModelCardService
from app.services.routing_qualification_key_service import RoutingQualificationKeyService
from tests.support.both_databases import both_databases, both_databases_session_factory  # noqa: F401
from tests.test_model_cards import _card

API = "/api/agent"
ADMIN_KEY = "audit-admin-key"
SESSION_REASON = "The reason of the session, not of a command."
SESSION_CORRELATION = "session-correlation"
STATE_MODELS = (
    AgentModelCatalogEntry,
    AgentModelBinding,
    AgentTaskAssignment,
    ModelCard,
    ModelCardCatalogLink,
    RoutingQualificationKey,
    RoutingQualificationKeyRevision,
    TaskEvent,
    CommandAudit,
    AgentIdempotencyRecord,
)


def _entry(key: str, publisher: str) -> dict[str, Any]:
    return {
        "key": key,
        "provider": f"{publisher}-provider",
        "publisher_key": publisher,
        "configured_model_alias": f"{key}-alias",
        "reasoning_tier": 2,
        "context_tier": "medium",
        "modality_tags": ["text"],
        "cost_tier": "medium",
        "latency_tier": "balanced",
    }


def _command(key: str) -> AgentPlanningCommandContext:
    return AgentPlanningCommandContext(
        idempotency_key=key, rationale=f"Rationale of {key}.", correlation_id=f"corr-{key}"
    )


def _headers(key: str | None = None) -> dict[str, str]:
    headers = {"X-Agent-API-Key": ADMIN_KEY}
    if key is not None:
        command = _command(key)
        headers.update(
            {
                "Idempotency-Key": command.idempotency_key,
                "X-Agent-Rationale": command.rationale,
                "X-Correlation-ID": command.correlation_id,
            }
        )
    return headers


async def _seed(factory: async_sessionmaker[AsyncSession], *, admin_role: str = "pm") -> dict[str, int]:
    """An admin and two agent clients, each with its own stored actor."""

    async with factory() as db:
        actors = {
            name: AgentActor(
                name=name,
                display_name=name,
                api_key_hash=hash_api_key(key),
                scopes=scopes,
                enabled=True,
                role=role,
            )
            for name, key, scopes, role in (
                ("audit-admin", ADMIN_KEY, '["admin"]', admin_role),
                ("client-one", "client-one-key", '["work:execute"]', "worker"),
                ("client-two", "client-two-key", '["work:execute"]', "worker"),
            )
        }
        db.add_all(actors.values())
        await db.commit()
        return {name: actor.id for name, actor in actors.items()}


async def _assign(factory, actor_id: int, binding_id: int, task_factory, db_session) -> int:
    """One queued assignment bound to a model, so that a model change has live work to mark."""

    task = await task_factory()
    await db_session.commit()
    async with factory() as db:
        assignment = AgentTaskAssignment(
            task_id=task.id,
            actor_id=actor_id,
            purpose="execution",
            queue_class="normal",
            state="queued",
            queue_rank=1000,
            task_version=task.version,
            model_binding_id=binding_id,
            model_binding_revision=1,
            routing_snapshot="{}",
        )
        db.add(assignment)
        await db.commit()
        return assignment.id


@asynccontextmanager
async def _client(factory: async_sessionmaker[AsyncSession]):
    """The application with the production session ownership: one session and command per request."""

    async def override_db():
        async with factory() as db:
            async with command_transaction(db):
                yield db

    main_app.dependency_overrides[get_db] = override_db
    client = httpx.AsyncClient(transport=httpx.ASGITransport(app=main_app), base_url="http://workchord.test")
    try:
        yield client
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        await client.aclose()


async def _state(factory: async_sessionmaker[AsyncSession]) -> dict[str, list[tuple[Any, ...]]]:
    """Every stored row a model command can write, with every column."""

    async with factory() as db:
        state = {
            model.__tablename__: [tuple(row) for row in await db.execute(select(model.__table__).order_by(model.id))]
            for model in STATE_MODELS
        }
        state["queue_revisions"] = [
            tuple(row)
            for row in await db.execute(select(AgentActor.id, AgentActor.queue_revision).order_by(AgentActor.id))
        ]
    return state


def _new_ids(before: dict[str, list[tuple[Any, ...]]], after: dict[str, list[tuple[Any, ...]]]) -> dict[str, list[int]]:
    return {
        table: sorted({row[0] for row in after[table]} - {row[0] for row in before[table]})
        for table in after
        if table != "queue_revisions"
    }


async def _trail(factory, correlation: str) -> tuple[Counter, set[tuple[str | None, str]], list[TaskEvent]]:
    """The command audit rows and the events that carry one correlation id."""

    async with factory() as db:
        audits = list(await db.scalars(select(CommandAudit).where(CommandAudit.correlation_id == correlation)))
        events = list(
            await db.scalars(select(TaskEvent).where(TaskEvent.correlation_id == correlation).order_by(TaskEvent.id))
        )
    rows = Counter((audit.action.split(":")[0], audit.details["entity_id"]) for audit in audits)
    return rows, {(audit.reason, audit.correlation_id) for audit in audits}, events


async def _receipt_id(factory, key: str) -> int:
    async with factory() as db:
        return (
            await db.scalars(select(AgentIdempotencyRecord.id).where(AgentIdempotencyRecord.idempotency_key == key))
        ).one()


async def _expect_trail(
    factory,
    key: str,
    rows: dict[str, list[int]],
    *,
    event_types: list[str],
    receipt: bool = True,
) -> None:
    """Exactly these audit rows, one per object, all with this command's reason and correlation."""

    command = _command(key)
    actual, attribution, events = await _trail(factory, command.correlation_id)
    expected = Counter((table, entity_id) for table, ids in rows.items() for entity_id in ids)
    expected.update(("task_events", event.id) for event in events)
    if receipt:
        expected[("agent_idempotency_records", await _receipt_id(factory, key))] += 1
    assert actual == expected, key
    assert attribution == {(command.rationale, command.correlation_id)}, key
    assert sorted(event.event_type for event in events) == sorted(event_types), key
    assert {json.loads(event.payload)["rationale"] for event in events} == {command.rationale}, key
    assert {event.idempotency_key for event in events} == {key}, key


CONFIGURED = "agent.model_configuration_changed"
INVALIDATED = "agent.model_binding_invalidated"
CARD_CHANGED = "agent.model_card_changed"
KEY_CHANGED = "agent.routing_qualification_key_changed"


@both_databases
@pytest.mark.asyncio
async def test_every_http_command_writes_one_exact_trail_and_replays_without_writing(
    db_session_factory, db_session, task_factory
) -> None:
    actors = await _seed(db_session_factory)
    sent: list[tuple[str, str, str, dict[str, Any], dict[str, Any], int]] = []

    async with _client(db_session_factory) as client:

        async def run(key: str, method: str, path: str, body: dict[str, Any]) -> dict[str, Any]:
            response = await client.request(method, API + path, headers=_headers(key), json=body)
            assert response.status_code in {200, 201}, (key, response.text)
            stored = await _state(db_session_factory)
            replay = await client.request(method, API + path, headers=_headers(key), json=body)
            # A stored receipt is read back with sorted keys, so the values are compared, not the bytes.
            assert (replay.status_code, replay.json()) == (response.status_code, response.json()), key
            assert await _state(db_session_factory) == stored, key
            sent.append((key, method, path, body, response.json(), response.status_code))
            return response.json()

        # Two publishers' entries.
        anthropic = await run("entry-anthropic", "POST", "/model-catalog", _entry("anthropic.model.high", "anthropic"))
        openai = await run("entry-openai", "POST", "/model-catalog", _entry("openai.model.medium", "openai"))
        first, second = anthropic["target_id"], openai["target_id"]
        for key, entry_id in (("entry-anthropic", first), ("entry-openai", second)):
            await _expect_trail(db_session_factory, key, {"agent_model_catalog_entries": [entry_id]}, event_types=[CONFIGURED])

        # One model reachable through two agent clients, and one client with a second model.
        bindings = {}
        for key, client_name, entry_id in (
            ("bind-one", "client-one", first),
            ("bind-two", "client-two", first),
            ("bind-other", "client-one", second),
        ):
            receipt = await run(key, "POST", "/model-bindings", {"actor_id": actors[client_name], "model_catalog_id": entry_id})
            bindings[key] = receipt["target_id"]
            await _expect_trail(db_session_factory, key, {"agent_model_bindings": [bindings[key]]}, event_types=[CONFIGURED])
        one, two, other = bindings["bind-one"], bindings["bind-two"], bindings["bind-other"]
        await _assign(db_session_factory, actors["client-one"], one, task_factory, db_session)
        await _assign(db_session_factory, actors["client-two"], two, task_factory, db_session)
        clients = [actors["client-one"], actors["client-two"]]

        card = await run("card-create", "POST", "/model-cards", _card(catalog_keys=["anthropic.model.high", "openai.model.medium"]))
        card_id = card["target_id"]
        async with db_session_factory() as db:
            links = {
                entry_id: link_id
                for link_id, entry_id in await db.execute(
                    select(ModelCardCatalogLink.id, ModelCardCatalogLink.catalog_entry_id)
                )
            }
        await _expect_trail(
            db_session_factory,
            "card-create",
            {"model_cards": [card_id], "model_card_catalog_links": [links[first], links[second]]},
            event_types=[CARD_CHANGED],
        )
        await run("card-update", "PATCH", "/model-cards/example-large", {"expected_revision": 1, "verdict": "Second."})
        await _expect_trail(db_session_factory, "card-update", {"model_cards": [card_id]}, event_types=[CARD_CHANGED])
        await run(
            "card-relink",
            "PATCH",
            "/model-cards/example-large",
            {"expected_revision": 2, "catalog_keys": ["anthropic.model.high"]},
        )
        await _expect_trail(
            db_session_factory,
            "card-relink",
            {"model_cards": [card_id], "model_card_catalog_links": [links[second]]},
            event_types=[CARD_CHANGED],
        )

        await run(
            "binding-update",
            "PATCH",
            f"/model-bindings/{one}",
            {"expected_revision": 1, "tool_tags": ["shell"], "reconcile_live_assignments": True},
        )
        await _expect_trail(
            db_session_factory,
            "binding-update",
            {"agent_model_bindings": [one], "agent_actors": [actors["client-one"]]},
            event_types=[CONFIGURED, INVALIDATED],
        )
        await run(
            "catalog-update-anthropic",
            "PATCH",
            f"/model-catalog/{first}",
            {"expected_revision": 1, "cost_tier": "high", "reconcile_live_assignments": True},
        )
        await _expect_trail(
            db_session_factory,
            "catalog-update-anthropic",
            {"agent_model_catalog_entries": [first], "agent_model_bindings": [one, two], "agent_actors": clients},
            event_types=[CONFIGURED, INVALIDATED, INVALIDATED],
        )
        await run("catalog-update-openai", "PATCH", f"/model-catalog/{second}", {"expected_revision": 1, "cost_tier": "high"})
        await _expect_trail(
            db_session_factory,
            "catalog-update-openai",
            {"agent_model_catalog_entries": [second], "agent_model_bindings": [other]},
            event_types=[CONFIGURED],
        )
        await run(
            "binding-disable",
            "POST",
            f"/model-bindings/{one}/disable",
            {"expected_revision": 3, "reconcile_live_assignments": True},
        )
        await _expect_trail(
            db_session_factory,
            "binding-disable",
            {"agent_model_bindings": [one], "agent_actors": [actors["client-one"]]},
            event_types=[CONFIGURED, INVALIDATED],
        )
        await run(
            "catalog-disable",
            "POST",
            f"/model-catalog/{first}/disable",
            {"expected_revision": 2, "reconcile_live_assignments": True},
        )
        await _expect_trail(
            db_session_factory,
            "catalog-disable",
            {"agent_model_catalog_entries": [first], "agent_model_bindings": [one, two], "agent_actors": clients},
            event_types=[CONFIGURED, INVALIDATED, INVALIDATED],
        )

        await run("card-retire", "POST", "/model-cards/example-large/retire", {"expected_revision": 3})
        await _expect_trail(
            db_session_factory,
            "card-retire",
            {"model_cards": [card_id], "model_card_catalog_links": [links[first]]},
            event_types=[CARD_CHANGED],
        )

        declared = await run("key-declare", "POST", "/routing-qualification-keys", {"key": "audit-key", "label": "Audit"})
        revised = await run(
            "key-revise", "PATCH", "/routing-qualification-keys/audit-key", {"expected_revision": 1, "label": "Audit trail"}
        )
        retired = await run("key-retire", "POST", "/routing-qualification-keys/audit-key/retire", {"expected_revision": 2})
        async with db_session_factory() as db:
            revisions = list(
                await db.scalars(select(RoutingQualificationKeyRevision.id).order_by(RoutingQualificationKeyRevision.id))
            )
        for key, receipt, revision_id in zip(("key-declare", "key-revise", "key-retire"), (declared, revised, retired), revisions):
            await _expect_trail(
                db_session_factory,
                key,
                {"routing_qualification_keys": [receipt["target_id"]], "routing_qualification_key_revisions": [revision_id]},
                event_types=[KEY_CHANGED],
            )

        # A batch import has no receipt: repeating it finds its cards unchanged.
        batch = {
            "cards": [
                _card("imported-a", name="A", catalog_keys=["openai.model.medium"]),
                _card("imported-b", name="B"),
            ]
        }
        before = await _state(db_session_factory)
        imported = await client.post(f"{API}/model-cards/import", headers=_headers("card-import"), json=batch)
        assert imported.status_code == 200, imported.text
        new = _new_ids(before, await _state(db_session_factory))
        assert (len(new["model_cards"]), len(new["model_card_catalog_links"]), len(new["task_events"])) == (2, 1, 1)
        assert imported.json()["audit_event_ids"] == new["task_events"]
        await _expect_trail(
            db_session_factory,
            "card-import",
            {"model_cards": new["model_cards"], "model_card_catalog_links": new["model_card_catalog_links"]},
            event_types=[CARD_CHANGED],
            receipt=False,
        )
        stored = await _state(db_session_factory)
        repeated = await client.post(f"{API}/model-cards/import", headers=_headers("card-import"), json=batch)
        assert repeated.json()["unchanged"] == ["imported-a", "imported-b"]
        assert repeated.json()["audit_event_ids"] == []
        assert await _state(db_session_factory) == stored

    # A new engine stands for a restarted process: only the stored receipts answer.
    engine = create_async_engine(db_session_factory.kw["bind"].url)
    try:
        stored = await _state(db_session_factory)
        async with _client(async_sessionmaker(engine, expire_on_commit=False)) as client:
            for key, method, path, body, response, status_code in sent:
                replay = await client.request(method, API + path, headers=_headers(key), json=body)
                assert (replay.status_code, replay.json()) == (status_code, response), key
            changed = await client.post(f"{API}/model-cards", headers=_headers("card-create"), json=_card(name="Other"))
            assert changed.status_code == 409
            assert changed.json()["detail"]["code"] == "agent_model_idempotency_conflict"
        assert await _state(db_session_factory) == stored
    finally:
        await engine.dispose()


@both_databases
@pytest.mark.asyncio
async def test_a_repeated_operator_command_is_refused_without_writing(
    db_session_factory, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The operator has no stored actor and so no receipt: its keys and revisions refuse a repeat."""

    async with db_session_factory() as db:
        operator = Principal(kind="system", display_name="Operator API")
        db.add(operator)
        await db.flush()
        db.add(WorkspaceAuthorityState(id=1, operator_principal_id=operator.id))
        await db.commit()
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", "audit-operator-key")
    get_settings.cache_clear()

    def headers(key: str) -> dict[str, str]:
        command = {name: value for name, value in _headers(key).items() if name != "X-Agent-API-Key"}
        return {**command, "X-Admin-API-Key": "audit-operator-key"}

    try:
        async with _client(db_session_factory) as client:

            async def run(key: str, method: str, path: str, body: dict[str, Any], refusal: str) -> int:
                response = await client.request(method, API + path, headers=headers(key), json=body)
                assert response.status_code in {200, 201}, (key, response.text)
                stored = await _state(db_session_factory)
                repeated = await client.request(method, API + path, headers=headers(key), json=body)
                assert repeated.status_code == 409, (key, repeated.text)
                assert repeated.json()["detail"]["code"] == refusal
                assert await _state(db_session_factory) == stored, key
                return response.json()["target_id"]

            entry = await run(
                "op-entry",
                "POST",
                "/model-catalog",
                _entry("anthropic.model.high", "anthropic"),
                "agent_model_catalog_key_conflict",
            )
            await run(
                "op-entry-update",
                "PATCH",
                f"/model-catalog/{entry}",
                {"expected_revision": 1, "cost_tier": "high"},
                "agent_model_revision_conflict",
            )
            card = await run("op-card", "POST", "/model-cards", _card(), "model_card_exists")
            await run(
                "op-card-update",
                "PATCH",
                "/model-cards/example-large",
                {"expected_revision": 1, "verdict": "Second."},
                "model_card_revision_conflict",
            )
    finally:
        monkeypatch.undo()
        get_settings.cache_clear()
    for key, rows, event_type in (
        ("op-entry", {"agent_model_catalog_entries": [entry]}, CONFIGURED),
        ("op-entry-update", {"agent_model_catalog_entries": [entry]}, CONFIGURED),
        ("op-card", {"model_cards": [card]}, CARD_CHANGED),
        ("op-card-update", {"model_cards": [card]}, CARD_CHANGED),
    ):
        await _expect_trail(db_session_factory, key, rows, event_types=[event_type], receipt=False)


@both_databases
@pytest.mark.asyncio
async def test_an_mcp_command_records_its_own_reason_and_correlation(
    db_session_factory, monkeypatch: pytest.MonkeyPatch
) -> None:
    await _seed(db_session_factory)
    monkeypatch.setenv(mcp_server.MCP_AGENT_API_KEY_ENV, ADMIN_KEY)
    mcp_server.set_mcp_session_factory(db_session_factory)

    async def create(key: str, entry: dict[str, Any]) -> dict[str, Any]:
        command = _command(key)
        return await mcp_server._tool_call(
            "admin",
            lambda db, actor: mcp_agent_tools.create_agent_model_catalog_entry(
                db,
                actor,
                entry,
                idempotency_key=command.idempotency_key,
                rationale=command.rationale,
                correlation_id=command.correlation_id,
            ),
        )

    try:
        receipts = [
            await create(f"mcp-{publisher}", _entry(f"{publisher}.model.high", publisher))
            for publisher in ("anthropic", "openai")
        ]
        stored = await _state(db_session_factory)
        assert await create("mcp-anthropic", _entry("anthropic.model.high", "anthropic")) == receipts[0]
        assert await _state(db_session_factory) == stored
    finally:
        mcp_server.reset_mcp_session_factory()
    for publisher, receipt in zip(("anthropic", "openai"), receipts, strict=True):
        await _expect_trail(
            db_session_factory,
            f"mcp-{publisher}",
            {"agent_model_catalog_entries": [receipt["target_id"]]},
            event_types=[CONFIGURED],
        )


async def _direct(db: AsyncSession, actor_id: int) -> tuple[AgentActor, Authority]:
    """A session a caller keeps: its authority holds one reason and correlation for everything."""

    principal = Principal(kind="agent", display_name="audit-admin", agent_actor_id=actor_id)
    db.add(principal)
    await db.commit()
    authority = Authority(
        principal.id,
        "agent",
        actor_id=actor_id,
        source="agent_rest",
        scopes=frozenset({"admin"}),
        local=True,
        reason=SESSION_REASON,
        correlation_id=SESSION_CORRELATION,
    )
    db.info["authority"] = authority
    admin = await db.get(AgentActor, actor_id)
    return admin, authority


@both_databases
@pytest.mark.asyncio
async def test_commands_on_one_session_never_share_a_reason_or_correlation(db_session_factory) -> None:
    actors = await _seed(db_session_factory)
    async with db_session_factory() as db:
        admin, authority = await _direct(db, actors["audit-admin"])
        catalog = AgentModelCatalogService(db)
        cards = ModelCardService(db)
        keys = RoutingQualificationKeyService(db)

        entry = await catalog.create_catalog(
            admin, AgentModelCatalogCreate(**_entry("anthropic.model.high", "anthropic")), command=_command("s-entry")
        )
        await _expect_trail(
            db_session_factory, "s-entry", {"agent_model_catalog_entries": [entry.target_id]}, event_types=[CONFIGURED]
        )
        binding = await catalog.create_binding(
            admin,
            AgentModelBindingCreate(actor_id=actors["client-one"], model_catalog_id=entry.target_id),
            command=_command("s-bind"),
        )
        await catalog.update_binding(
            binding.target_id,
            admin,
            AgentModelBindingUpdate(expected_revision=1, tool_tags=["shell"]),
            command=_command("s-bind-update"),
        )
        for key in ("s-bind", "s-bind-update"):
            await _expect_trail(
                db_session_factory, key, {"agent_model_bindings": [binding.target_id]}, event_types=[CONFIGURED]
            )
        await catalog.update_catalog(
            entry.target_id,
            admin,
            AgentModelCatalogUpdate(expected_revision=1, cost_tier="high"),
            command=_command("s-entry-update"),
        )
        await _expect_trail(
            db_session_factory,
            "s-entry-update",
            {"agent_model_catalog_entries": [entry.target_id], "agent_model_bindings": [binding.target_id]},
            event_types=[CONFIGURED],
        )
        card = await cards.create(admin, ModelCardCreate.model_validate(_card()), command=_command("s-card"))
        await cards.update(
            "example-large", admin, ModelCardUpdate(expected_revision=1, verdict="Second."), command=_command("s-card-2")
        )
        await cards.update(
            "example-large", admin, ModelCardUpdate(expected_revision=2, verdict="Third."), command=_command("s-card-3")
        )
        for key in ("s-card", "s-card-2", "s-card-3"):
            await _expect_trail(db_session_factory, key, {"model_cards": [card.target_id]}, event_types=[CARD_CHANGED])
        report = await cards.import_cards(
            admin,
            ModelCardImportRequest(cards=[_card("imported", name="Imported")]),
            command=_command("s-import"),
        )
        assert report.created == ["imported"]
        async with db_session_factory() as reader:
            imported_id = await reader.scalar(select(ModelCard.id).where(ModelCard.key == "imported"))
        await _expect_trail(
            db_session_factory, "s-import", {"model_cards": [imported_id]}, event_types=[CARD_CHANGED], receipt=False
        )
        declared = await keys.declare(
            admin, RoutingQualificationKeyDeclare(key="audit-key", label="Audit"), command=_command("s-key")
        )
        await keys.revise(
            "audit-key",
            admin,
            RoutingQualificationKeyRevise(expected_revision=1, label="Audit trail"),
            command=_command("s-key-2"),
        )
        async with db_session_factory() as reader:
            revisions = list(
                await reader.scalars(
                    select(RoutingQualificationKeyRevision.id).order_by(RoutingQualificationKeyRevision.id)
                )
            )
        for key, revision_id in zip(("s-key", "s-key-2"), revisions, strict=True):
            await _expect_trail(
                db_session_factory,
                key,
                {"routing_qualification_keys": [declared.target_id], "routing_qualification_key_revisions": [revision_id]},
                event_types=[KEY_CHANGED],
            )

        # No command wrote under the session's attribution, and the caller has its own again.
        assert await _trail(db_session_factory, SESSION_CORRELATION) == (Counter(), set(), [])
        assert db.info["authority"] is authority
        own = ModelCard(key="own", name="Own", provider="Example")
        db.add(own)
        await db.commit()
        rows, attribution, _ = await _trail(db_session_factory, SESSION_CORRELATION)
        assert rows == Counter({("model_cards", own.id): 1})
        assert attribution == {(SESSION_REASON, SESSION_CORRELATION)}


@both_databases
@pytest.mark.asyncio
async def test_an_outer_command_keeps_every_inner_trail_and_alone_commits(db_session_factory) -> None:
    actors = await _seed(db_session_factory)
    async with db_session_factory() as db:
        admin, authority = await _direct(db, actors["audit-admin"])
        cards = ModelCardService(db)
        empty = await _state(db_session_factory)

        async def two_commands() -> int:
            created = await cards.create(admin, ModelCardCreate.model_validate(_card()), command=_command("o-one"))
            await cards.update(
                "example-large", admin, ModelCardUpdate(expected_revision=1, verdict="Second."), command=_command("o-two")
            )
            await cards.update(
                "example-large", admin, ModelCardUpdate(expected_revision=2, verdict="Third."), command=_command("o-three")
            )
            return created.target_id

        with pytest.raises(LookupError):
            async with command_transaction(db):
                await two_commands()
                raise LookupError("The caller refuses its own unit of work")
        assert await _state(db_session_factory) == empty
        db.info["authority"] = authority
        admin = await db.get(AgentActor, actors["audit-admin"])

        async with command_transaction(db):
            own = ModelCard(key="own", name="Own", provider="Example")
            db.add(own)
            card_id = await two_commands()
            # Nothing may be visible to anyone else before the owner commits.
            assert await _state(db_session_factory) == empty
            # A write still pending when a command starts is the caller's, not the command's.
            pending = ModelCard(key="pending", name="Pending", provider="Example")
            db.add(pending)
            await cards.import_cards(
                admin, ModelCardImportRequest(cards=[_card("imported", name="Imported")]), command=_command("o-import")
            )
            # The caller's later write of an object a command wrote is the caller's own.
            (await db.get(ModelCard, card_id)).tier_label = "Caller"

        for key in ("o-one", "o-two", "o-three"):
            await _expect_trail(db_session_factory, key, {"model_cards": [card_id]}, event_types=[CARD_CHANGED])
        async with db_session_factory() as reader:
            imported_id = await reader.scalar(select(ModelCard.id).where(ModelCard.key == "imported"))
        await _expect_trail(
            db_session_factory, "o-import", {"model_cards": [imported_id]}, event_types=[CARD_CHANGED], receipt=False
        )
        rows, attribution, _ = await _trail(db_session_factory, SESSION_CORRELATION)
        assert rows == Counter({("model_cards", own.id): 1, ("model_cards", pending.id): 1, ("model_cards", card_id): 1})
        assert attribution == {(SESSION_REASON, SESSION_CORRELATION)}


@both_databases
@pytest.mark.asyncio
@pytest.mark.parametrize("refused", ["card", "import"])
async def test_a_refusal_inside_an_outer_command_lets_nothing_commit(
    db_session_factory, monkeypatch: pytest.MonkeyPatch, refused: str
) -> None:
    actors = await _seed(db_session_factory)
    async with db_session_factory() as db:
        admin, _ = await _direct(db, actors["audit-admin"])
        cards = ModelCardService(db)
        empty = await _state(db_session_factory)

        with pytest.raises(RuntimeError, match="A failed nested command cannot commit"):
            async with command_transaction(db):
                await cards.create(admin, ModelCardCreate.model_validate(_card()), command=_command("r-one"))
                if refused == "card":
                    with pytest.raises(AgentModelConflictError):
                        await cards.create(admin, ModelCardCreate.model_validate(_card()), command=_command("r-two"))
                else:
                    with monkeypatch.context() as patch:

                        def stop(*_args: Any, **_kwargs: Any):
                            raise _Stop

                        patch.setattr(ModelCardService, "_audit", stop)
                        with pytest.raises(_Stop):
                            await cards.import_cards(
                                admin,
                                ModelCardImportRequest(cards=[_card("imported", name="Imported")]),
                                command=_command("r-two"),
                            )
                db.add(ModelCard(key="after", name="After the refusal", provider="Example"))
        assert await _state(db_session_factory) == empty


class _Stop(Exception):
    pass


def _raise_after(monkeypatch: pytest.MonkeyPatch, owner: type, name: str) -> None:
    async def stop(*_args: Any, **_kwargs: Any):
        raise _Stop

    monkeypatch.setattr(owner, name, stop)


@both_databases
@pytest.mark.asyncio
@pytest.mark.parametrize(
    "refusal",
    [
        "before-any-write",
        "dirty-object",
        "binding-after-flush",
        "card-after-flush",
        "receipt-integrity-error",
        "unique-key",
        "import-after-flush",
        "commit",
    ],
)
async def test_a_rejected_command_leaves_nothing_and_its_key_stays_free(
    db_session_factory, monkeypatch: pytest.MonkeyPatch, refusal: str
) -> None:
    actors = await _seed(db_session_factory)
    async with db_session_factory() as db:
        admin, authority = await _direct(db, actors["audit-admin"])
        catalog = AgentModelCatalogService(db)
        cards = ModelCardService(db)
        entry = await catalog.create_catalog(
            admin, AgentModelCatalogCreate(**_entry("anthropic.model.high", "anthropic")), command=_command("x-entry")
        )
        await cards.create(admin, ModelCardCreate.model_validate(_card("existing")), command=_command("x-card"))
        before = await _state(db_session_factory)

        async def bind() -> None:
            await catalog.create_binding(
                admin,
                AgentModelBindingCreate(actor_id=actors["client-one"], model_catalog_id=entry.target_id),
                command=_command("x-retry"),
            )

        async def create() -> None:
            await cards.create(
                admin,
                ModelCardCreate.model_validate(_card(catalog_keys=["anthropic.model.high"])),
                command=_command("x-retry"),
            )

        async def update(**changes: Any) -> None:
            await cards.update(
                "existing", admin, ModelCardUpdate(expected_revision=1, **changes), command=_command("x-retry")
            )

        async def import_batch() -> None:
            await cards.import_cards(
                admin,
                ModelCardImportRequest(cards=[_card("imported", name="Imported", catalog_keys=["anthropic.model.high"])]),
                command=_command("x-retry"),
            )

        operation, error, code = create, _Stop, None
        with monkeypatch.context() as patch:
            if refusal == "before-any-write":

                async def operation() -> None:
                    await catalog.update_catalog(
                        entry.target_id,
                        admin,
                        AgentModelCatalogUpdate(expected_revision=7, cost_tier="high"),
                        command=_command("x-retry"),
                    )

                error, code = AgentModelConflictError, "agent_model_revision_conflict"
            elif refusal == "dirty-object":

                async def operation() -> None:
                    await update(context_window=10, max_output_tokens=20)

                error = ModelCardRefusedError
            elif refusal == "binding-after-flush":
                operation = bind
                _raise_after(patch, AgentModelCatalogService, "_binding_reference_counts")
            elif refusal == "card-after-flush":
                _raise_after(patch, ModelCardService, "_result")
            elif refusal == "receipt-integrity-error":
                # The receipt is the last row of the command: the database refuses it.
                patch.setattr(AgentModelCatalogService, "_request_hash", staticmethod(lambda _payload: None))
                operation = bind
                error, code = AgentModelConflictError, "agent_model_uniqueness_conflict"
            elif refusal == "unique-key":
                # The command misses the existing card, as when another creates it meanwhile.
                patch.setattr(ModelCardService, "_card", lambda self, key, **kwargs: _nothing())

                async def operation() -> None:
                    await cards.create(
                        admin, ModelCardCreate.model_validate(_card("existing")), command=_command("x-retry")
                    )

                error, code = AgentModelConflictError, "model_card_exists"
            elif refusal == "import-after-flush":
                operation = import_batch
                flushed = db.flush

                async def stop_after_event(*args: Any, **kwargs: Any) -> None:
                    wrote_event = any(isinstance(item, TaskEvent) for item in db.new)
                    await flushed(*args, **kwargs)
                    if wrote_event:
                        raise _Stop

                patch.setattr(db, "flush", stop_after_event)
            else:

                async def refuse_commit() -> None:
                    raise _Stop

                patch.setattr(db, "commit", refuse_commit)

            with pytest.raises(error) as raised:
                await operation()
        if code is not None:
            assert raised.value.detail()["code"] == code

        assert await _state(db_session_factory) == before
        assert not db.new and not db.dirty and not db.deleted
        assert db.info["authority"] is authority
        assert "command" not in db.info
        # Nothing of the refused command waits in the session for the next commit.
        await db.commit()
        assert await _state(db_session_factory) == before

        # The corrected request takes the same key and writes its trail once.
        admin = await db.get(AgentActor, actors["audit-admin"])
        if refusal in {"before-any-write", "dirty-object", "unique-key"}:
            if refusal == "before-any-write":
                await catalog.update_catalog(
                    entry.target_id,
                    admin,
                    AgentModelCatalogUpdate(expected_revision=1, cost_tier="high"),
                    command=_command("x-retry"),
                )
            elif refusal == "dirty-object":
                await update(verdict="Corrected.")
            else:
                await create()
        else:
            await operation()
        rows, attribution, events = await _trail(db_session_factory, "corr-x-retry")
        assert attribution == {("Rationale of x-retry.", "corr-x-retry")}
        assert len(events) == 1
        assert set(rows.values()) == {1}
        new = _new_ids(before, await _state(db_session_factory))
        assert new["task_events"] == [events[0].id]
        assert len(new["agent_idempotency_records"]) == (0 if refusal == "import-after-flush" else 1)


async def _nothing() -> None:
    return None


def _meet_before_writing(monkeypatch: pytest.MonkeyPatch) -> None:
    """Both commands find no receipt before either one writes, as racing requests do."""

    replay = AgentModelCatalogService._replay
    barrier = asyncio.Barrier(2)
    arrived = 0

    async def meet(self: AgentModelCatalogService, **kwargs: Any):
        nonlocal arrived
        found = await replay(self, **kwargs)
        if arrived < 2:
            arrived += 1
            await asyncio.wait_for(barrier.wait(), 10)
        return found

    monkeypatch.setattr(AgentModelCatalogService, "_replay", meet)


@both_databases
@pytest.mark.asyncio
@pytest.mark.parametrize("operation", ["create", "update"])
async def test_racing_requests_with_one_key_both_get_the_one_receipt(
    db_session_factory, monkeypatch: pytest.MonkeyPatch, operation: str
) -> None:
    # A PM's own command lock would serialize the two before they could meet.
    await _seed(db_session_factory, admin_role="worker")
    async with _client(db_session_factory) as client:
        # The first request provisions the principal; neither racing one should.
        assert (await client.get(f"{API}/model-cards", headers=_headers())).status_code == 200
        if operation == "create":
            method, path, body = "POST", "/model-cards", _card()
        else:
            assert (await client.post(f"{API}/model-cards", headers=_headers("seed"), json=_card())).status_code == 201
            method, path, body = "PATCH", "/model-cards/example-large", {"expected_revision": 1, "verdict": "Once."}
        before = await _state(db_session_factory)
        _meet_before_writing(monkeypatch)
        responses = await asyncio.gather(
            *(client.request(method, API + path, headers=_headers("race"), json=body) for _ in range(2))
        )
    assert [response.status_code for response in responses] == [201 if operation == "create" else 200] * 2, [
        response.text for response in responses
    ]
    assert responses[0].json() == responses[1].json()
    new = _new_ids(before, await _state(db_session_factory))
    assert (len(new["task_events"]), len(new["agent_idempotency_records"])) == (1, 1)
    rows, _, _ = await _trail(db_session_factory, "corr-race")
    assert rows == Counter(
        {
            ("model_cards", responses[0].json()["target_id"]): 1,
            ("task_events", new["task_events"][0]): 1,
            ("agent_idempotency_records", new["agent_idempotency_records"][0]): 1,
        }
    )


@both_databases
@pytest.mark.asyncio
@pytest.mark.parametrize("cards", [1, 2])
async def test_racing_commands_keep_their_own_trails(
    db_session_factory, monkeypatch: pytest.MonkeyPatch, cards: int
) -> None:
    await _seed(db_session_factory, admin_role="worker")
    async with _client(db_session_factory) as client:
        ids = []
        for key in ("example-large", "example-small")[:cards]:
            created = await client.post(f"{API}/model-cards", headers=_headers(key), json=_card(key))
            assert created.status_code == 201, created.text
            ids.append(created.json()["target_id"])
        _meet_before_writing(monkeypatch)
        targets = ["example-large", "example-large" if cards == 1 else "example-small"]
        responses = await asyncio.gather(
            *(
                client.patch(
                    f"{API}/model-cards/{target}",
                    headers=_headers(f"race-{index}"),
                    json={"expected_revision": 1, "verdict": f"Writer {index}."},
                )
                for index, target in enumerate(targets)
            )
        )
    statuses = [response.status_code for response in responses]
    assert sorted(statuses) == ([200, 409] if cards == 1 else [200, 200]), [response.text for response in responses]
    for index, response in enumerate(responses):
        rows, attribution, events = await _trail(db_session_factory, f"corr-race-{index}")
        if response.status_code == 409:
            assert response.json()["detail"]["code"] == "model_card_revision_conflict"
            assert (rows, events) == (Counter(), [])
            continue
        await _expect_trail(
            db_session_factory, f"race-{index}", {"model_cards": [response.json()["target_id"]]}, event_types=[CARD_CHANGED]
        )
        assert response.json()["target_id"] == ids[0 if cards == 1 else index]
