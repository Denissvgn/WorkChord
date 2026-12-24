"""Model cards: the catalog of what each model is good at, costs and how fast it is."""

from __future__ import annotations

import copy
import gc
from typing import Any

import httpx
import pytest
from fastapi import FastAPI
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.authority import CATALOG_WRITE_SCOPE, Authority
from app.commands import command_transaction
from app.config import get_settings
from app.database import get_db
from app.main import app as main_app
from app.models.agent import AgentActor, AgentIdempotencyRecord, AgentModelCatalogEntry, TaskEvent
from app.models.identity import CommandAudit, Principal, WorkspaceAuthorityState
from app.models.model_card import ModelCard, ModelCardCatalogLink
from app.services.agent_service import hash_api_key
from app.services.model_card_service import ModelCardService
from tests.support.both_databases import both_databases, both_databases_session_factory  # noqa: F401

ADMIN_KEY = "cards-admin-key"
AUTHOR_KEY = "cards-author-key"
READER_KEY = "cards-reader-key"
PLANNER_KEY = "cards-planner-key"
CARDS = "/api/agent/model-cards"


def _headers(api_key: str, command_key: str | None = None) -> dict[str, str]:
    headers = {"X-Agent-API-Key": api_key}
    if command_key is not None:
        headers.update(
            {
                "Idempotency-Key": command_key,
                "X-Agent-Rationale": "Keep the model reference current.",
                "X-Correlation-ID": f"correlation-{command_key}",
            }
        )
    return headers


def _card(key: str = "example-large", **overrides: Any) -> dict[str, Any]:
    body: dict[str, Any] = {
        "key": key,
        "name": "Example Large",
        "provider": "Example",
        "tier_label": "Frontier",
        "api_model_ids": ["example-large-2026-11"],
        "weights": "closed",
        "pricing": {
            "currency": "USD",
            "input_per_million": 5.0,
            "output_per_million": 25.0,
            "cached_input_per_million": 0.5,
            "effective_date": "2026-11-01",
            "cliffs": [
                {"threshold_tokens": 200000, "input_per_million": 10.0, "output_per_million": 37.5},
            ],
        },
        "context_window": 1000000,
        "max_output_tokens": 128000,
        "knowledge_cutoff": "2026-06-01",
        "modalities": ["text", "image"],
        "speed": {"output_tokens_per_second": 70.0, "typical_task_seconds": 95.0},
        "benchmarks": [
            {
                "name": "Agentic coding suite",
                "score": 81.5,
                "unit": "percent",
                "rank": 2,
                "source_kind": "independent",
                "as_of": "2026-11-20",
            }
        ],
        "domain_strengths": [
            {"domain": "coding", "role": "ceiling", "note": "Best on long refactors."},
            {"domain": "review", "role": "default"},
        ],
        "highlights": ["Strong long-horizon planning"],
        "verdict": "Use for the hardest tasks.",
        "sources": [{"title": "Vendor model page", "url": "https://example.com/models/large"}],
        "verified_on": "2026-12-01",
        "catalog_keys": [],
    }
    body.update(overrides)
    return body


async def _client(app: FastAPI, db: AsyncSession) -> httpx.AsyncClient:
    async def override_db():
        async with command_transaction(db):
            yield db

    app.dependency_overrides[get_db] = override_db
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://workchord.test")


async def _setup(db: AsyncSession, *entry_keys: str) -> None:
    for name, key, scopes in (
        ("cards-admin", ADMIN_KEY, '["admin"]'),
        ("cards-author", AUTHOR_KEY, '["planning:read", "catalog:write"]'),
        ("cards-reader", READER_KEY, '["planning:read"]'),
    ):
        db.add(
            AgentActor(
                name=name,
                display_name=name,
                api_key_hash=hash_api_key(key),
                scopes=scopes,
                enabled=True,
                role="pm",
            )
        )
    for key in entry_keys:
        db.add(
            AgentModelCatalogEntry(
                key=key,
                provider="configured-provider",
                configured_model_alias=f"{key}-alias",
                reasoning_tier=2,
                context_tier="medium",
                modality_tags=["text"],
                cost_tier="medium",
                latency_tier="balanced",
                enabled=True,
                revision=1,
            )
        )
    await db.commit()


async def _create(client: httpx.AsyncClient, body: dict[str, Any], command: str, key: str = ADMIN_KEY):
    return await client.post(CARDS, headers=_headers(key, command), json=body)


@pytest.mark.sqlite
@pytest.mark.asyncio
async def test_create_returns_revision_one_and_refuses_duplicates_and_invalid_bodies(db_session: AsyncSession) -> None:
    await _setup(db_session)
    client = await _client(main_app, db_session)
    try:
        created = await _create(client, _card(), "create-large")
        assert created.status_code == 201, created.text
        receipt = created.json()
        assert receipt["target_type"] == "model_card"
        assert receipt["authoritative_revision"] == 1
        assert receipt["result"]["revision"] == 1
        assert receipt["result"]["state"] == "active"
        assert receipt["result"]["pricing"]["cliffs"][0]["threshold_tokens"] == 200000
        assert receipt["result"]["pricing"]["cliffs"][0]["output_per_million"] == "37.5"
        assert len(receipt["audit_event_ids"]) == 1

        duplicate = await _create(client, _card(), "create-large-again")
        assert duplicate.status_code == 409
        assert duplicate.json()["detail"]["code"] == "model_card_exists"

        invalid = _card(
            "bad-card",
            name="",
            weights="open",
            pricing={"input_per_million": -1, "output_per_million": 2},
            modalities=["Text", "Text"],
            context_window=100,
            max_output_tokens=200,
            sources=[{"title": "x", "url": "ftp://example.com"}],
            catalog_keys=["Not A Key!"],
        )
        refused = await _create(client, invalid, "create-bad")
        assert refused.status_code == 422
        fields = {".".join(str(part) for part in item["loc"][1:]) for item in refused.json()["detail"]}
        assert {"name", "pricing.input_per_million", "modalities", "sources.0.url"} <= fields
        assert "catalog_keys.0" in fields
        # Cross-field refusals: open weights need a licence; output must fit the context.
        cross = await _create(client, _card("cross", weights="open", context_window=100, max_output_tokens=200), "create-cross")
        assert cross.status_code == 422
        messages = " ".join(item["msg"] for item in cross.json()["detail"])
        assert "license is required" in messages or "max_output_tokens must not exceed" in messages
        stored = (await db_session.execute(select(func.count()).select_from(ModelCard))).scalar_one()
        assert stored == 1
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        await client.aclose()


@pytest.mark.sqlite
@pytest.mark.asyncio
async def test_authority_reads_for_planning_readers_writes_for_admin_or_catalog_scope(db_session: AsyncSession) -> None:
    await _setup(db_session)
    client = await _client(main_app, db_session)
    try:
        authored = await _create(client, _card("by-author"), "author-create", AUTHOR_KEY)
        assert authored.status_code == 201, authored.text
        denied = await _create(client, _card("by-reader"), "reader-create", READER_KEY)
        assert denied.status_code == 403
        for method, path, body in (
            ("PATCH", f"{CARDS}/by-author", {"expected_revision": 1, "verdict": "x"}),
            ("POST", f"{CARDS}/by-author/retire", {"expected_revision": 1}),
            ("POST", f"{CARDS}/import", {"dry_run": True, "cards": [_card("by-reader")]}),
        ):
            probe = await client.request(method, path, headers=_headers(READER_KEY, f"probe-{method}-{len(path)}"), json=body)
            assert probe.status_code == 403, (method, path, probe.text)
        # Reads need only a planning read scope; an unauthenticated call is refused.
        assert (await client.get(CARDS, headers=_headers(READER_KEY))).status_code == 200
        assert (await client.get(f"{CARDS}/by-author", headers=_headers(READER_KEY))).json()["key"] == "by-author"
        assert (await client.get(CARDS)).status_code in {401, 403}
        assert (await client.get(f"{CARDS}/absent", headers=_headers(READER_KEY))).status_code == 404
        events = (
            await db_session.execute(select(TaskEvent).where(TaskEvent.event_type == "agent.model_card_changed"))
        ).scalars().all()
        assert [event.actor_type for event in events] == ["agent"]
        assert '"key":"by-author"' in events[0].payload
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        await client.aclose()


@pytest.mark.sqlite
@pytest.mark.asyncio
@pytest.mark.parametrize("auth_mode", ["managed", "trusted_local"])
async def test_a_catalog_author_writes_cards_through_the_authority_layer(
    db_session: AsyncSession, monkeypatch: pytest.MonkeyPatch, auth_mode: str
) -> None:
    """The author holds no workspace or project role; its scope alone opens the card tables, and each write is audited."""

    await _setup(db_session, "example.large.high", "example.large.low")
    db_session.add(
        AgentActor(
            name="cards-planner",
            display_name="cards-planner",
            api_key_hash=hash_api_key(PLANNER_KEY),
            scopes='["planning:read", "planning:write", "tasks:write", "team:write"]',
            enabled=True,
            role="pm",
        )
    )
    operator = Principal(kind="system", display_name="Operator API")
    db_session.add(operator)
    await db_session.flush()
    db_session.add(WorkspaceAuthorityState(id=1, operator_principal_id=operator.id))
    await db_session.commit()
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", auth_mode)
    get_settings.cache_clear()
    client = await _client(main_app, db_session)
    try:
        created = await _create(client, _card(catalog_keys=["example.large.high"]), "author-create", AUTHOR_KEY)
        assert created.status_code == 201, created.text
        author_list = await client.get(CARDS, headers=_headers(AUTHOR_KEY))
        assert author_list.status_code == 200 and author_list.json()[0]["revision"] == 1
        relinked = await client.patch(
            f"{CARDS}/example-large",
            headers=_headers(AUTHOR_KEY, "author-relink"),
            json={"expected_revision": 1, "catalog_keys": ["example.large.low"]},
        )
        assert relinked.status_code == 200, relinked.text
        assert relinked.json()["result"]["catalog_keys"] == ["example.large.low"]
        imported = await client.post(
            f"{CARDS}/import",
            headers=_headers(AUTHOR_KEY, "author-import"),
            json={"cards": [_card("example-small", name="Small")]},
        )
        assert imported.status_code == 200, imported.text
        assert imported.json()["created"] == ["example-small"]
        retired = await client.post(
            f"{CARDS}/example-large/retire", headers=_headers(AUTHOR_KEY, "author-retire"), json={"expected_revision": 2}
        )
        assert retired.status_code == 200, retired.text

        catalog = await client.get("/api/agent/model-catalog/example.large.low", headers=_headers(AUTHOR_KEY))
        assert catalog.status_code == 200, catalog.text
        model_changes = await client.patch(
            f"/api/agent/model-catalog/{catalog.json()['id']}",
            headers=_headers(AUTHOR_KEY, "author-model-patch"),
            json={"expected_revision": 1, "provider": "Changed"},
        )
        assert model_changes.status_code == 403, model_changes.text

        # Project write scopes do not open the card tables.
        for key in (PLANNER_KEY, READER_KEY):
            refused = await _create(client, _card(f"by-{key}"), f"refused-{key}", key)
            assert refused.status_code == 403, refused.text
            stale = await client.patch(
                f"{CARDS}/example-small", headers=_headers(key, f"refused-patch-{key}"), json={"expected_revision": 1, "verdict": "x"}
            )
            assert stale.status_code == 403, stale.text
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        db_session.info.pop("authority", None)
        await client.aclose()
        monkeypatch.undo()
        get_settings.cache_clear()

    cards = (await db_session.execute(select(ModelCard).order_by(ModelCard.key))).scalars().all()
    assert [(card.key, card.state) for card in cards] == [("example-large", "retired"), ("example-small", "active")]
    links = (await db_session.execute(select(ModelCardCatalogLink))).scalars().all()
    assert [(link.card_id, link.active) for link in links] == [(cards[0].id, False)]
    author = await db_session.scalar(select(AgentActor).where(AgentActor.name == "cards-author"))
    principal = await db_session.scalar(select(Principal).where(Principal.agent_actor_id == author.id))
    audits = (
        await db_session.execute(select(CommandAudit).where(CommandAudit.principal_id == principal.id))
    ).scalars().all()
    rows: dict[str, list[tuple[str, int]]] = {}
    for audit in audits:
        rows.setdefault(audit.correlation_id, []).append((audit.action.split(":")[0], audit.details["entity_id"]))
    events = {
        event.correlation_id: event.id
        for event in (await db_session.execute(select(TaskEvent))).scalars().all()
    }
    receipts = {
        record.idempotency_key: record.id
        for record in (await db_session.execute(select(AgentIdempotencyRecord))).scalars().all()
    }
    large, small = cards
    # The relink removed the first link and added the one that stayed; retiring wrote that one.
    first_link = next(entity for table, entity in rows["correlation-author-create"] if table == "model_card_catalog_links")
    second_link = links[0].id
    assert first_link != second_link

    def command(key: str, card: ModelCard, *written: int, receipt: bool = True) -> list[tuple[str, int]]:
        expected = [("model_cards", card.id), ("task_events", events[f"correlation-{key}"])]
        expected += [("model_card_catalog_links", link) for link in written]
        if receipt:
            expected.append(("agent_idempotency_records", receipts[key]))
        return sorted(expected)

    assert {correlation: sorted(written) for correlation, written in rows.items()} == {
        "correlation-author-create": command("author-create", large, first_link),
        "correlation-author-relink": command("author-relink", large, first_link, second_link),
        "correlation-author-import": command("author-import", small, receipt=False),
        "correlation-author-retire": command("author-retire", large, second_link),
    }
    assert {audit.reason for audit in audits} == {"Keep the model reference current."}


@both_databases
@pytest.mark.asyncio
async def test_every_write_is_audited_even_when_an_earlier_written_object_was_freed(db_session: AsyncSession) -> None:
    """A new object can take the memory, and so the id(), of one written and freed earlier in the transaction."""

    principal = Principal(kind="agent", display_name="cards-author")
    db_session.add(principal)
    await db_session.commit()
    principal_id = principal.id
    db_session.info["authority"] = Authority(
        principal_id, "agent", source="agent_rest", scopes=frozenset({CATALOG_WRITE_SCOPE})
    )
    # Set everything that exists already aside, so that each collection below
    # looks only at the objects of this test and not at the whole test process.
    gc.collect()
    gc.freeze()
    try:
        for round_ in range(2):
            for index in range(20):
                card = ModelCard(key=f"freed-{round_}-{index}", name="Freed", provider="Example")
                db_session.add(card)
                await db_session.flush()
                # Nothing else holds the card, so its memory can be reused by the next one.
                db_session.expunge(card)
                del card
                gc.collect()
            await db_session.commit()
    finally:
        gc.unfreeze()
        db_session.info.pop("authority", None)

    actions = (
        await db_session.execute(select(CommandAudit.action).where(CommandAudit.principal_id == principal_id))
    ).scalars().all()
    assert [action.split(":")[0] for action in actions].count("model_cards") == 40, actions


@pytest.mark.sqlite
@pytest.mark.asyncio
async def test_patch_needs_the_current_revision_and_retire_keeps_the_card_readable(db_session: AsyncSession) -> None:
    await _setup(db_session)
    client = await _client(main_app, db_session)
    try:
        await _create(client, _card(), "create-large")
        stale = await client.patch(
            f"{CARDS}/example-large", headers=_headers(ADMIN_KEY, "patch-stale"), json={"expected_revision": 4, "verdict": "New."}
        )
        assert stale.status_code == 409
        assert stale.json()["detail"]["code"] == "model_card_revision_conflict"
        assert stale.json()["detail"]["current_revision"] == 1
        missing = await client.patch(f"{CARDS}/example-large", headers=_headers(ADMIN_KEY, "patch-nothing"), json={"verdict": "New."})
        assert missing.status_code == 422 and missing.json()["detail"][0]["loc"][-1] == "expected_revision"
        nulled = await client.patch(
            f"{CARDS}/example-large", headers=_headers(ADMIN_KEY, "patch-null"), json={"expected_revision": 1, "name": None}
        )
        assert nulled.status_code == 422
        same = await client.patch(
            f"{CARDS}/example-large", headers=_headers(ADMIN_KEY, "patch-same"), json={"expected_revision": 1, "verdict": "Use for the hardest tasks."}
        )
        assert same.status_code == 409 and same.json()["detail"]["code"] == "model_card_no_change"

        patched = await client.patch(
            f"{CARDS}/example-large",
            headers=_headers(ADMIN_KEY, "patch-ok"),
            json={"expected_revision": 1, "verdict": "Use for the hardest tasks only.", "speed": None, "highlights": ["One", "Two"]},
        )
        assert patched.status_code == 200, patched.text
        assert patched.json()["authoritative_revision"] == 2
        assert patched.json()["result"]["speed"] is None
        assert patched.json()["result"]["highlights"] == ["One", "Two"]
        assert patched.json()["result"]["pricing"]["input_per_million"] == "5"

        retired = await client.post(
            f"{CARDS}/example-large/retire", headers=_headers(ADMIN_KEY, "retire-1"), json={"expected_revision": 2}
        )
        assert retired.status_code == 200, retired.text
        assert retired.json()["result"]["state"] == "retired"
        assert retired.json()["result"]["retired_at"] is not None
        readable = await client.get(f"{CARDS}/example-large", headers=_headers(READER_KEY))
        assert readable.status_code == 200 and readable.json()["state"] == "retired"
        assert (await client.get(CARDS, headers=_headers(READER_KEY))).json() == []
        listed = (await client.get(CARDS, params={"include_retired": True}, headers=_headers(READER_KEY))).json()
        assert [item["key"] for item in listed] == ["example-large"]

        again = await client.post(
            f"{CARDS}/example-large/retire", headers=_headers(ADMIN_KEY, "retire-2"), json={"expected_revision": 3}
        )
        assert again.status_code == 409 and again.json()["detail"]["code"] == "model_card_retired"
        edit = await client.patch(
            f"{CARDS}/example-large", headers=_headers(ADMIN_KEY, "patch-retired"), json={"expected_revision": 3, "verdict": "Back."}
        )
        assert edit.status_code == 409 and edit.json()["detail"]["code"] == "model_card_retired"
        # A retry with the same command key replays the stored receipt (agent actors only).
        replay_first = await client.patch(
            f"{CARDS}/by-author", headers=_headers(AUTHOR_KEY, "patch-missing"), json={"expected_revision": 1, "verdict": "x"}
        )
        assert replay_first.status_code == 404
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        await client.aclose()


@pytest.mark.sqlite
@pytest.mark.asyncio
async def test_a_stored_agent_command_replays_its_receipt(db_session: AsyncSession) -> None:
    await _setup(db_session)
    client = await _client(main_app, db_session)
    try:
        first = await _create(client, _card(), "same-command", AUTHOR_KEY)
        replay = await _create(client, _card(), "same-command", AUTHOR_KEY)
        assert first.status_code == replay.status_code == 201
        assert replay.json() == first.json()
        different = await _create(client, _card(name="Other"), "same-command", AUTHOR_KEY)
        assert different.status_code == 409
        assert different.json()["detail"]["code"] == "agent_model_idempotency_conflict"
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        await client.aclose()


@pytest.mark.sqlite
@pytest.mark.asyncio
async def test_list_filters_by_provider_domain_modality_price_and_catalog_key(db_session: AsyncSession) -> None:
    await _setup(db_session, "example.large.high", "other.small.low")
    client = await _client(main_app, db_session)
    try:
        cheap = _card(
            "other-small",
            name="Other Small",
            provider="Other",
            pricing={"input_per_million": 0.25, "output_per_million": 1.25},
            modalities=["text"],
            domain_strengths=[{"domain": "extraction", "role": "subagent"}],
            catalog_keys=["other.small.low"],
        )
        large = _card(catalog_keys=["example.large.high"])
        unpriced = _card("unpriced", name="Unpriced", provider="Example", pricing=None, modalities=["audio"], domain_strengths=[])
        for index, body in enumerate((large, cheap, unpriced)):
            assert (await _create(client, body, f"seed-{index}")).status_code == 201

        async def keys(**params: Any) -> list[str]:
            response = await client.get(CARDS, params=params, headers=_headers(READER_KEY))
            assert response.status_code == 200, response.text
            return [item["key"] for item in response.json()]

        assert await keys() == ["example-large", "other-small", "unpriced"]
        assert await keys(provider="example") == ["example-large", "unpriced"]
        assert await keys(domain="Coding") == ["example-large"]
        assert await keys(domain="extraction") == ["other-small"]
        assert await keys(modality="image") == ["example-large"]
        assert await keys(modality="audio") == ["unpriced"]
        assert await keys(max_input_price=1) == ["other-small"]
        assert await keys(max_output_price=30) == ["example-large", "other-small"]
        assert await keys(catalog_key="other.small.low") == ["other-small"]
        assert await keys(catalog_key="no.such.key") == []
        assert await keys(provider="Example", modality="text", max_input_price=10) == ["example-large"]
        assert (await client.get(CARDS, params={"max_input_price": -1}, headers=_headers(READER_KEY))).status_code == 422
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        await client.aclose()


@pytest.mark.sqlite
@pytest.mark.asyncio
async def test_cards_link_to_catalog_keys_that_exist_and_appear_on_the_catalog_read(db_session: AsyncSession) -> None:
    await _setup(db_session, "example.large.high", "example.large.low", "example.large.mid")
    client = await _client(main_app, db_session)
    try:
        refused = await _create(client, _card(catalog_keys=["example.large.high", "no.such.entry"]), "link-missing")
        assert refused.status_code == 422
        detail = refused.json()["detail"][0]
        assert detail["loc"] == ["body", "catalog_keys"] and "no.such.entry" in detail["msg"]
        assert (await db_session.execute(select(func.count()).select_from(ModelCard))).scalar_one() == 0

        assert (await _create(client, _card(catalog_keys=["example.large.high", "example.large.low"]), "link-ok")).status_code == 201
        assert (await _create(client, _card("example-small", name="Small", catalog_keys=["example.large.mid"]), "link-two")).status_code == 201

        entry = await client.get("/api/agent/model-catalog/example.large.high", headers=_headers(READER_KEY))
        assert entry.status_code == 200
        assert [(card["key"], card["state"]) for card in entry.json()["model_cards"]] == [("example-large", "active")]
        listed = await client.get("/api/agent/model-catalog", headers=_headers(ADMIN_KEY))
        by_key = {item["key"]: [card["key"] for card in item["model_cards"]] for item in listed.json()}
        assert by_key == {"example.large.high": ["example-large"], "example.large.low": ["example-large"], "example.large.mid": ["example-small"]}

        bad_patch = await client.patch(
            f"{CARDS}/example-large", headers=_headers(ADMIN_KEY, "relink-bad"), json={"expected_revision": 1, "catalog_keys": ["nope"]}
        )
        assert bad_patch.status_code == 422
        relinked = await client.patch(
            f"{CARDS}/example-large", headers=_headers(ADMIN_KEY, "relink-ok"), json={"expected_revision": 1, "catalog_keys": ["example.large.low"]}
        )
        assert relinked.status_code == 200 and relinked.json()["result"]["catalog_keys"] == ["example.large.low"]
        entry = await client.get("/api/agent/model-catalog/example.large.high", headers=_headers(READER_KEY))
        assert entry.json()["model_cards"] == []
        # A card that is retired is still named, marked retired.
        await client.post(f"{CARDS}/example-small/retire", headers=_headers(ADMIN_KEY, "retire-small"), json={"expected_revision": 1})
        entry = await client.get("/api/agent/model-catalog/example.large.mid", headers=_headers(READER_KEY))
        assert [(card["key"], card["state"]) for card in entry.json()["model_cards"]] == [("example-small", "retired")]
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        await client.aclose()


@pytest.mark.sqlite
@pytest.mark.asyncio
async def test_import_dry_run_reports_without_writing_and_a_real_import_applies_the_same_outcome(db_session: AsyncSession) -> None:
    await _setup(db_session, "example.large.high")
    client = await _client(main_app, db_session)
    try:
        existing = _card("existing", name="Existing")
        assert (await _create(client, existing, "seed-existing")).status_code == 201
        changed = copy.deepcopy(existing) | {"verdict": "Changed in the batch."}
        batch = [
            _card("fresh", name="Fresh", catalog_keys=["example.large.high"]),
            changed,
            _card("bad-link", name="Bad link", catalog_keys=["no.such.entry"]),
            {"key": "broken", "name": "Broken", "provider": "Example", "weights": "sideways"},
            _card("fresh", name="Fresh again"),
            _card("stale", name="Stale") | {"expected_revision": 3},
        ]

        before = (await db_session.execute(select(func.count()).select_from(ModelCard))).scalar_one()
        events_before = (await db_session.execute(select(func.count()).select_from(TaskEvent))).scalar_one()
        dry = await client.post(f"{CARDS}/import", headers=_headers(ADMIN_KEY, "dry-1"), json={"dry_run": True, "cards": batch})
        assert dry.status_code == 200, dry.text
        report = dry.json()
        assert report["dry_run"] is True
        assert report["created"] == ["fresh"]
        assert report["updated"] == ["existing"]
        refused = {item["index"]: item for item in report["refused"]}
        assert sorted(refused) == [2, 3, 4, 5]
        assert refused[2]["code"] == "model_card_unknown_catalog_key"
        assert refused[3]["code"] == "model_card_invalid"
        assert {error["field"] for error in refused[3]["errors"]} >= {"weights"}
        assert refused[4]["code"] == "model_card_duplicate_in_batch"
        assert refused[5]["code"] == "model_card_not_found"
        assert (await db_session.execute(select(func.count()).select_from(ModelCard))).scalar_one() == before
        assert (await db_session.execute(select(func.count()).select_from(TaskEvent))).scalar_one() == events_before
        assert (await client.get(f"{CARDS}/existing", headers=_headers(READER_KEY))).json()["revision"] == 1

        applied = await client.post(f"{CARDS}/import", headers=_headers(ADMIN_KEY, "real-1"), json={"cards": batch})
        assert applied.status_code == 200, applied.text
        done = applied.json()
        assert done["dry_run"] is False
        assert (done["created"], done["updated"], [item["index"] for item in done["refused"]]) == (["fresh"], ["existing"], [2, 3, 4, 5])
        assert len(done["audit_event_ids"]) == 1
        assert (await client.get(f"{CARDS}/fresh", headers=_headers(READER_KEY))).json()["catalog_keys"] == ["example.large.high"]
        updated = (await client.get(f"{CARDS}/existing", headers=_headers(READER_KEY))).json()
        assert (updated["revision"], updated["verdict"]) == (2, "Changed in the batch.")
        assert (await client.get(f"{CARDS}/bad-link", headers=_headers(READER_KEY))).status_code == 404

        # Repeating the batch changes nothing: matching cards are reported as unchanged.
        repeat = (await client.post(f"{CARDS}/import", headers=_headers(ADMIN_KEY, "real-2"), json={"cards": batch[:2]})).json()
        assert (repeat["created"], repeat["updated"], repeat["unchanged"]) == ([], [], ["fresh", "existing"])
        assert (await client.get(f"{CARDS}/existing", headers=_headers(READER_KEY))).json()["revision"] == 2

        # A batch carrying the revision it was prepared against refuses a stale one and accepts the current one.
        stale = await client.post(
            f"{CARDS}/import",
            headers=_headers(ADMIN_KEY, "real-3"),
            json={"cards": [changed | {"verdict": "Third.", "expected_revision": 1}]},
        )
        assert stale.json()["refused"][0]["code"] == "model_card_revision_conflict"
        current = await client.post(
            f"{CARDS}/import",
            headers=_headers(ADMIN_KEY, "real-4"),
            json={"cards": [changed | {"verdict": "Third.", "expected_revision": 2}]},
        )
        assert current.json()["updated"] == ["existing"]

        # The batch itself is bounded and must be a non-empty list.
        assert (await client.post(f"{CARDS}/import", headers=_headers(ADMIN_KEY, "empty"), json={"cards": []})).status_code == 422
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        await client.aclose()


@both_databases
@pytest.mark.asyncio
async def test_import_create_only_refuses_a_key_claimed_since_preview(db_session: AsyncSession) -> None:
    await _setup(db_session)
    client = await _client(main_app, db_session)
    try:
        batch = [
            _card("contested", name="Reviewed") | {"create_only": True},
            _card("independent") | {"create_only": True},
            _card("ambiguous") | {"create_only": True, "expected_revision": 1},
            _card("string-flag") | {"create_only": "false"},
            _card("number-flag") | {"create_only": 0},
        ]
        preview = await client.post(
            f"{CARDS}/import", headers=_headers(AUTHOR_KEY, "guard-preview"), json={"dry_run": True, "cards": batch}
        )
        assert preview.status_code == 200, preview.text
        assert preview.json()["created"] == ["contested", "independent"]
        assert preview.json()["audit_event_ids"] == []
        assert preview.json()["refused"][0]["errors"][0]["field"] == "expected_revision"

        assert (await _create(client, _card("contested", name="Competing card"), "guard-competing")).status_code == 201
        applied = await client.post(
            f"{CARDS}/import", headers=_headers(AUTHOR_KEY, "guard-apply"), json={"dry_run": False, "cards": batch}
        )
        assert applied.status_code == 200, applied.text
        assert applied.json()["created"] == ["independent"]
        assert applied.json()["updated"] == []
        assert len(applied.json()["audit_event_ids"]) == 1
        assert [(item["index"], item["code"]) for item in applied.json()["refused"]] == [
            (0, "model_card_exists"), (2, "model_card_invalid"),
            (3, "model_card_invalid"), (4, "model_card_invalid"),
        ]
        stored = (await client.get(f"{CARDS}/contested", headers=_headers(READER_KEY))).json()
        assert (stored["name"], stored["revision"]) == ("Competing card", 1)

        stale = await client.post(
            f"{CARDS}/contested/retire",
            headers=_headers(AUTHOR_KEY, "guard-retire-stale"),
            json={"expected_revision": 2},
        )
        assert stale.status_code == 409, stale.text
        assert stale.json()["detail"]["code"] == "model_card_revision_conflict"
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        await client.aclose()


@both_databases
@pytest.mark.asyncio
async def test_concurrent_insert_only_refuses_the_contested_import_item(
    db_session: AsyncSession,
    db_session_factory: async_sessionmaker[AsyncSession],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    await _setup(db_session)
    operator = Principal(kind="system", display_name="Operator API")
    db_session.add(operator)
    await db_session.flush()
    db_session.add(WorkspaceAuthorityState(id=1, operator_principal_id=operator.id))
    await db_session.commit()
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "managed")
    get_settings.cache_clear()
    client = await _client(main_app, db_session)
    lookup = ModelCardService._card
    sqlite = db_session.get_bind().dialect.name == "sqlite"
    if sqlite:
        # SQLite takes a write lock before looking up the key. Simulate a missed
        # lookup to exercise the savepoint and audit recovery on both databases.
        async with db_session_factory.begin() as competing:
            competing.add(ModelCard(key="contested", name="Competing card", provider="Example"))
    missed = False

    async def lookup_with_competitor(self: ModelCardService, key: str, *, for_update: bool = False):
        nonlocal missed
        found = await lookup(self, key, for_update=for_update)
        if key == "contested" and not missed:
            missed = True
            if not sqlite:
                assert found is None
                async with db_session_factory.begin() as competing:
                    competing.add(ModelCard(key=key, name="Competing card", provider="Example"))
            return None
        return found

    monkeypatch.setattr(ModelCardService, "_card", lookup_with_competitor)
    try:
        applied = await client.post(
            f"{CARDS}/import",
            headers=_headers(AUTHOR_KEY, "in-flight-apply"),
            json={"cards": [
                _card("before") | {"create_only": True},
                _card("contested") | {"create_only": True},
                _card("after") | {"create_only": True},
            ]},
        )
        assert applied.status_code == 200, applied.text
        assert applied.json()["created"] == ["before", "after"]
        assert applied.json()["refused"][0]["code"] == "model_card_exists"
        assert len(applied.json()["audit_event_ids"]) == 1
        stored = (await client.get(CARDS, headers=_headers(READER_KEY))).json()
        assert [(card["key"], card["name"]) for card in stored] == [
            ("after", "Example Large"), ("before", "Example Large"), ("contested", "Competing card"),
        ]
        db_session.info.pop("authority", None)
        audited_cards = (
            await db_session.execute(select(CommandAudit.details).where(CommandAudit.action.like("model_cards:%")))
        ).scalars().all()
        assert {audit["entity_id"] for audit in audited_cards} == {
            card["id"] for card in stored if card["key"] != "contested"
        }
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        db_session.info.pop("authority", None)
        monkeypatch.undo()
        get_settings.cache_clear()
        await client.aclose()


@pytest.mark.sqlite
@pytest.mark.asyncio
async def test_prices_are_exact_decimals(db_session: AsyncSession) -> None:
    await _setup(db_session)
    client = await _client(main_app, db_session)
    try:
        pricing = {"input_per_million": 0.1234567891, "output_per_million": "1.000000000001", "cached_input_per_million": 0}
        created = await _create(client, _card(pricing=pricing), "decimal-1")
        assert created.status_code == 201, created.text
        stored = created.json()["result"]["pricing"]
        assert (stored["input_per_million"], stored["output_per_million"], stored["cached_input_per_million"]) == (
            "0.1234567891",
            "1.000000000001",
            "0",
        )
        too_fine = await _create(client, _card("too-fine", pricing={"input_per_million": "0.0000000000001", "output_per_million": 1}), "decimal-2")
        assert too_fine.status_code == 422
        assert any(item["loc"][-1] == "input_per_million" for item in too_fine.json()["detail"])
        ceiling = await client.get(CARDS, params={"max_output_price": "1.000000000001"}, headers=_headers(READER_KEY))
        assert [item["key"] for item in ceiling.json()] == ["example-large"]
        below = await client.get(CARDS, params={"max_output_price": "1.000000000000"}, headers=_headers(READER_KEY))
        assert below.json() == []
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        await client.aclose()


@pytest.mark.sqlite
@pytest.mark.asyncio
async def test_at_most_one_active_card_describes_a_catalog_entry(db_session: AsyncSession) -> None:
    await _setup(db_session, "example.large.high", "example.large.low")
    client = await _client(main_app, db_session)
    try:
        assert (await _create(client, _card(catalog_keys=["example.large.high"]), "own-1")).status_code == 201
        second = _card("rival", name="Rival", catalog_keys=["example.large.high", "example.large.low"])
        refused = await _create(client, second, "own-2")
        assert refused.status_code == 409
        detail = refused.json()["detail"]
        assert detail["code"] == "model_card_catalog_key_in_use" and detail["catalog_keys"] == ["example.large.high"]
        assert (await client.get(f"{CARDS}/rival", headers=_headers(READER_KEY))).status_code == 404

        assert (await _create(client, _card("rival", name="Rival", catalog_keys=["example.large.low"]), "own-3")).status_code == 201
        taken = await client.patch(
            f"{CARDS}/rival", headers=_headers(ADMIN_KEY, "own-4"), json={"expected_revision": 1, "catalog_keys": ["example.large.high"]}
        )
        assert taken.status_code == 409 and taken.json()["detail"]["code"] == "model_card_catalog_key_in_use"
        # A card keeps its own links when it restates them.
        own = await client.patch(
            f"{CARDS}/rival",
            headers=_headers(ADMIN_KEY, "own-5"),
            json={"expected_revision": 1, "catalog_keys": ["example.large.low"], "verdict": "Same link."},
        )
        assert own.status_code == 200, own.text

        batch = [
            _card("newcomer", name="Newcomer", catalog_keys=["example.large.high"]),
            _card("pair-a", name="A", catalog_keys=[]),
        ]
        report = (await client.post(f"{CARDS}/import", headers=_headers(ADMIN_KEY, "own-6"), json={"dry_run": True, "cards": batch})).json()
        assert report["created"] == ["pair-a"]
        assert report["refused"][0]["code"] == "model_card_catalog_key_in_use"
        two_in_batch = [
            _card("first", name="First", catalog_keys=[]) | {"catalog_keys": []},
        ]
        assert (await client.post(f"{CARDS}/import", headers=_headers(ADMIN_KEY, "own-7"), json={"cards": two_in_batch})).json()["created"] == ["first"]

        # Retiring the holder releases its entries to another card.
        await client.post(f"{CARDS}/example-large/retire", headers=_headers(ADMIN_KEY, "own-8"), json={"expected_revision": 1})
        assert (await _create(client, second, "own-9")).status_code == 409  # low is still held by rival
        taken_now = await client.patch(
            f"{CARDS}/rival", headers=_headers(ADMIN_KEY, "own-10"), json={"expected_revision": 2, "catalog_keys": ["example.large.high"]}
        )
        assert taken_now.status_code == 200, taken_now.text
        entry = (await client.get("/api/agent/model-catalog/example.large.high", headers=_headers(READER_KEY))).json()
        assert [(card["key"], card["state"]) for card in entry["model_cards"]] == [("example-large", "retired"), ("rival", "active")]
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        await client.aclose()


@pytest.mark.sqlite
@pytest.mark.asyncio
async def test_undated_benchmarks_price_ends_and_domain_titles_save_and_read_back(db_session: AsyncSession) -> None:
    await _setup(db_session)
    client = await _client(main_app, db_session)
    try:
        undated = {"name": "Leaderboard snapshot", "score": 64.0, "unit": "percent", "source_kind": "vendor"}
        body = _card(
            benchmarks=[*_card()["benchmarks"], undated, {**undated, "source_kind": "independent", "as_of": None}],
            domain_strengths=[
                {"domain": "coding", "title": " Coding and refactoring ", "role": "ceiling"},
                {"domain": "review", "role": "default"},
            ],
        )
        body["pricing"] = {**body["pricing"], "effective_date": "2026-12-01", "effective_until": "2026-12-31"}
        created = await _create(client, body, "dates-1")
        assert created.status_code == 201, created.text
        card = (await client.get(f"{CARDS}/example-large", headers=_headers(READER_KEY))).json()
        assert [item["as_of"] for item in card["benchmarks"]] == ["2026-11-20", None, None]
        assert card["pricing"]["effective_date"] == "2026-12-01"
        assert card["pricing"]["effective_until"] == "2026-12-31"
        assert [(item["domain"], item["title"]) for item in card["domain_strengths"]] == [
            ("coding", "Coding and refactoring"),
            ("review", None),
        ]
        # The domain key stays the filter value; the title is display text only.
        by_key = await client.get(CARDS, params={"domain": "coding"}, headers=_headers(READER_KEY))
        assert [item["key"] for item in by_key.json()] == ["example-large"]
        by_title = await client.get(CARDS, params={"domain": "Coding and refactoring"}, headers=_headers(READER_KEY))
        assert by_title.json() == []

        # Two undated scores for one benchmark and source repeat an entry.
        repeated = await _create(client, _card("repeated", benchmarks=[undated, {**undated, "as_of": None}]), "dates-2")
        assert repeated.status_code == 422
        assert "benchmarks must not repeat an entry" in repeated.text

        # A price cannot end before it starts, on create or on update.
        backwards = _card("backwards")
        backwards["pricing"] = {**backwards["pricing"], "effective_date": "2026-12-10", "effective_until": "2026-12-09"}
        refused = await _create(client, backwards, "dates-3")
        assert refused.status_code == 422
        assert "effective_until must not be before effective_date" in refused.text
        patched = await client.patch(
            f"{CARDS}/example-large",
            headers=_headers(ADMIN_KEY, "dates-4"),
            json={"expected_revision": 1, "pricing": {**card["pricing"], "effective_until": "2026-11-30"}},
        )
        assert patched.status_code == 422
        assert "effective_until must not be before effective_date" in patched.text
        same_day = await client.patch(
            f"{CARDS}/example-large",
            headers=_headers(ADMIN_KEY, "dates-5"),
            json={"expected_revision": 1, "pricing": {**card["pricing"], "effective_until": "2026-12-01"}},
        )
        assert same_day.status_code == 200, same_day.text
        assert same_day.json()["result"]["pricing"]["effective_until"] == "2026-12-01"
        row = (await db_session.execute(select(ModelCard).where(ModelCard.key == "example-large"))).scalar_one()
        await db_session.refresh(row)
        assert str(row.price_effective_until) == "2026-12-01"
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        await client.aclose()


@both_databases
@pytest.mark.asyncio
async def test_importing_an_unchanged_card_writes_nothing_to_it(db_session: AsyncSession) -> None:
    await _setup(db_session)
    client = await _client(main_app, db_session)

    async def stored() -> list[tuple[Any, ...]]:
        return [tuple(row) for row in await db_session.execute(select(ModelCard.__table__))]

    try:
        assert (await _create(client, _card(), "create-large")).status_code == 201
        before = await stored()
        repeated = await client.post(
            f"{CARDS}/import", headers=_headers(ADMIN_KEY, "import-same"), json={"cards": [_card()]}
        )
        assert repeated.json()["unchanged"] == ["example-large"]
        assert await stored() == before
    finally:
        main_app.dependency_overrides.pop(get_db, None)
        await client.aclose()
