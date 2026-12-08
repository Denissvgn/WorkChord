"""Agent writes to project-less tables: the registered scope or command grant opens them, nothing else does."""

from datetime import timedelta
from decimal import Decimal

import pytest
import pytest_asyncio
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.authority import (
    PROJECTLESS_WRITES,
    SUPPLIER_MEASUREMENT_GRANT,
    Authority,
    AuthorityError,
)
from app.database import Base
from app.models.agent import AgentActor, AgentModelCatalogEntry, TaskEvent
from app.models.identity import CommandAudit
from app.models.model_card import ModelCard, ModelCardCatalogLink
from app.models.supplier_quota import (
    SupplierAccount,
    SupplierQuotaLedgerEntry,
    SupplierQuotaWindow,
    SupplierQuotaWindowState,
)
from app.schemas.agent_planning import AgentPlanningCommandContext
from app.schemas.model_card import ModelCardCreate, ModelCardImportRequest, ModelCardRetire, ModelCardUpdate
from app.services.model_card_service import ModelCardService
from app.utils.time import utc_now

CARD_AUDIT = "agent.model_card_changed"
# One stored row per registered table, and a change an agent might make to it.
# The ledger is append-only, so its change is a new entry naming the same source.
CHANGES = {
    "model_cards": (ModelCard, "verdict", "Changed."),
    "model_card_catalog_links": (ModelCardCatalogLink, "active", False),
    "task_events": (TaskEvent, "payload", '{"changed":true}'),
    "supplier_accounts": (SupplierAccount, "name", "Changed"),
    "supplier_quota_windows": (SupplierQuotaWindow, "quota_limit", Decimal("50")),
    "supplier_quota_window_states": (SupplierQuotaWindowState, "used", Decimal("7")),
    "supplier_quota_ledger": (SupplierQuotaLedgerEntry, "source_ref", "changed"),
}
CARD_TABLES = ("model_cards", "model_card_catalog_links", "task_events")
SUPPLIER_TABLES = ("supplier_accounts", "supplier_quota_windows", "supplier_quota_window_states", "supplier_quota_ledger")
# Scopes that open project data but none of the registered tables.
PROJECT_WRITER = frozenset({"tasks:write", "planning:write", "team:write", "work:execute", "planning:read"})


@pytest_asyncio.fixture(params=[
    pytest.param("sqlite", marks=pytest.mark.sqlite),
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.allow_network]),
])
async def store(request, sqlite_engine):
    engine = sqlite_engine
    if request.param == "postgresql":
        engine = create_async_engine(request.getfixturevalue("postgres_database").url)
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as db:
        actor = AgentActor(name="projectless-agent", display_name="Projectless agent", role="worker",
                           api_key_hash="projectless-agent-hash", scopes="[]")
        entry = AgentModelCatalogEntry(key="example.large.high", provider="Example", configured_model_alias="large",
                                       reasoning_tier=3, effort="high", context_tier="large", cost_tier="high",
                                       latency_tier="balanced")
        card = ModelCard(key="example-large", name="Example Large", provider="Example", state="active", revision=1)
        account = SupplierAccount(key="example-subscription", name="Example", provider="Example", kind="subscription",
                                  quota_unit="percent", created_by="auto")
        db.add_all([actor, entry, card, account])
        await db.flush()
        window = SupplierQuotaWindow(account_id=account.id, key="weekly", applies_to=[], quota_limit=Decimal("100"))
        db.add_all([ModelCardCatalogLink(card_id=card.id, catalog_entry_id=entry.id, active=True), window,
                    TaskEvent(task_id=None, actor_type="agent", actor_id=actor.id, event_type=CARD_AUDIT, payload="{}")])
        await db.flush()
        now = utc_now()
        state = SupplierQuotaWindowState(window_id=window.id, starts_at=now, resets_at=now + timedelta(days=7),
                                         last_source="measured")
        db.add(state)
        await db.flush()
        db.add(SupplierQuotaLedgerEntry(account_id=account.id, window_state_id=state.id, kind="observation", amount=Decimal("1"),
                                        source_ref="measured", actor_id=actor.id))
        await db.commit()
        actor_id = actor.id
    yield factory, actor_id
    if engine is not sqlite_engine:
        await engine.dispose()


def _agent(actor_id, scopes=frozenset(), *, source="mcp", local=False):
    return Authority(None, "agent", actor_id=actor_id, actor_role="worker", source=source, local=local,
                     scopes=frozenset(scopes))


async def _change(factory, table, authority, *, grant=None, delete=False):
    """Write the stored row of ``table`` as ``authority``; return the refusal, or None when the write passed."""
    model, column, value = CHANGES[table]
    async with factory() as db:
        row = (await db.execute(select(model).limit(1))).scalar_one()
        db.info["authority"] = authority
        if grant is not None:
            db.info[SUPPLIER_MEASUREMENT_GRANT] = grant
        if delete:
            await db.delete(row)
        elif table == "supplier_quota_ledger":
            db.add(SupplierQuotaLedgerEntry(account_id=row.account_id, window_state_id=row.window_state_id,
                                            kind=row.kind, amount=row.amount, source_ref=value, actor_id=row.actor_id))
        else:
            setattr(row, column, value)
        try:
            await db.flush()
        except AuthorityError as refusal:
            return refusal
        finally:
            await db.rollback()
    return None


def test_the_registry_names_the_card_and_supplier_measurement_tables():
    assert set(PROJECTLESS_WRITES) == set(CHANGES)
    assert {PROJECTLESS_WRITES[table].scope for table in CARD_TABLES} == {"catalog:write"}
    assert {PROJECTLESS_WRITES[table].grant for table in SUPPLIER_TABLES} == {SUPPLIER_MEASUREMENT_GRANT}
    # Only a card's catalog links are removed by a scoped write.
    assert [table for table, entry in PROJECTLESS_WRITES.items() if entry.deletes] == ["model_card_catalog_links"]


@pytest.mark.asyncio
@pytest.mark.parametrize("table", sorted(CHANGES))
async def test_an_agent_without_the_scope_or_grant_is_refused_on_every_registered_table(store, table):
    factory, actor_id = store
    refusals = [
        # A protocol agent with no scope, or with every project write scope; managed or trusted-local.
        await _change(factory, table, _agent(actor_id)),
        await _change(factory, table, _agent(actor_id, PROJECT_WRITER)),
        await _change(factory, table, _agent(actor_id, PROJECT_WRITER, local=True)),
        # The grant names another agent.
        await _change(factory, table, _agent(actor_id, PROJECT_WRITER, local=True), grant=actor_id + 1),
        # The right scope (and the grant) outside the agent protocol.
        await _change(factory, table, _agent(actor_id, {"catalog:write"}, source="rest", local=True), grant=actor_id),
    ]
    if table in SUPPLIER_TABLES:
        # The card scope does not open the supplier tables.
        refusals.append(await _change(factory, table, _agent(actor_id, {"catalog:write"}, local=True)))
    else:
        # The supplier grant does not open the card tables.
        refusals.append(await _change(factory, table, _agent(actor_id, local=True), grant=actor_id))
    for refusal in refusals:
        assert isinstance(refusal, AuthorityError), (table, refusal)
        assert refusal.code == "agent_scope_required"


@pytest.mark.asyncio
@pytest.mark.parametrize("table", sorted(CHANGES))
async def test_the_registered_scope_or_grant_passes_without_internal_authority(store, table):
    factory, actor_id = store
    if table in CARD_TABLES:
        for scopes in ({"catalog:write"}, {"admin"}):
            assert await _change(factory, table, _agent(actor_id, scopes)) is None
            assert await _change(factory, table, _agent(actor_id, scopes, source="agent_rest", local=True)) is None
    else:
        assert await _change(factory, table, _agent(actor_id), grant=actor_id) is None
        assert await _change(factory, table, _agent(actor_id, source="agent_rest", local=True), grant=actor_id) is None


@pytest.mark.asyncio
async def test_a_permitted_write_is_audited_and_only_card_links_may_be_removed(store):
    factory, actor_id = store
    async with factory() as db:
        db.info["authority"] = _agent(actor_id, {"catalog:write"})
        card = (await db.execute(select(ModelCard))).scalar_one()
        card.verdict = "Audited."
        await db.commit()
        db.info.pop("authority")
        audits = (await db.execute(select(CommandAudit.action, CommandAudit.source))).all()
    assert [tuple(audit) for audit in audits] == [("model_cards:edit", "mcp")]

    assert await _change(factory, "model_card_catalog_links", _agent(actor_id, {"catalog:write"}), delete=True) is None
    assert isinstance(await _change(factory, "model_cards", _agent(actor_id, {"catalog:write"}), delete=True), AuthorityError)
    for table in SUPPLIER_TABLES:
        refusal = await _change(factory, table, _agent(actor_id), grant=actor_id, delete=True)
        assert isinstance(refusal, AuthorityError), table


@pytest.mark.asyncio
async def test_a_task_event_outside_the_card_audit_is_judged_by_project_roles(store):
    factory, actor_id = store
    async with factory() as db:
        db.info["authority"] = _agent(actor_id, {"catalog:write"})
        db.add(TaskEvent(task_id=None, actor_type="agent", actor_id=actor_id, event_type="task.updated", payload="{}"))
        with pytest.raises(AuthorityError) as refused:
            await db.flush()
        await db.rollback()
    # The card scope covers only the card audit; the project rule refuses the rest.
    assert refused.value.code == "permission_denied"


@pytest.mark.asyncio
@pytest.mark.parametrize("table", ["model_cards", "model_card_catalog_links", *SUPPLIER_TABLES[:-1]])
async def test_a_bulk_statement_on_a_registered_table_needs_the_scope_or_grant(store, table):
    factory, actor_id = store
    model, column, value = CHANGES[table]
    statement = update(model).values({column: value}).execution_options(synchronize_session=False)
    allowed = ({"authority": _agent(actor_id, {"catalog:write"})} if table not in SUPPLIER_TABLES
               else {"authority": _agent(actor_id), SUPPLIER_MEASUREMENT_GRANT: actor_id})
    for info, permitted in (
        ({"authority": _agent(actor_id, PROJECT_WRITER)}, False),
        ({"authority": _agent(actor_id, PROJECT_WRITER, local=True)}, False),
        (allowed, True),
    ):
        async with factory() as db:
            db.info.update(info)
            if permitted:
                await db.execute(statement)
            else:
                with pytest.raises(AuthorityError) as refused:
                    await db.execute(statement)
                assert refused.value.code == "agent_scope_required"
            await db.rollback()


@pytest.mark.asyncio
async def test_a_catalog_author_writes_cards_with_the_layer_engaged_on_both_dialects(store):
    factory, _ = store
    async with factory() as db:
        author = AgentActor(name="card-author", display_name="Card author", role="pm",
                            api_key_hash="card-author-hash", scopes='["planning:read", "catalog:write"]')
        db.add(author)
        await db.commit()
    authority = _agent(author.id, {"planning:read", "catalog:write"}, source="agent_rest")
    body = {"name": "Example Small", "provider": "Example", "catalog_keys": []}

    def command(tag):
        return AgentPlanningCommandContext(idempotency_key=f"author-{tag}", rationale="Keep the cards current.",
                                           correlation_id=f"correlation-{tag}")

    async def run(write):
        async with factory() as db:
            db.info["authority"] = authority
            return await write(ModelCardService(db))

    await run(lambda cards: cards.create(author, ModelCardCreate(key="example-small", **body), command=command("create")))
    await run(lambda cards: cards.update("example-large", author, ModelCardUpdate(expected_revision=1, catalog_keys=[]),
                                         command=command("unlink")))
    report = await run(lambda cards: cards.import_cards(author, ModelCardImportRequest(
        cards=[{"key": "example-small", **body, "verdict": "Imported."}]), command=command("import")))
    assert report.updated == ["example-small"]
    await run(lambda cards: cards.retire("example-small", author, ModelCardRetire(expected_revision=2),
                                         command=command("retire")))
    async with factory() as db:
        cards = (await db.execute(select(ModelCard.key, ModelCard.state, ModelCard.revision).order_by(ModelCard.key))).all()
        links = (await db.execute(select(ModelCardCatalogLink))).scalars().all()
        audited = set((await db.execute(select(CommandAudit.action).where(CommandAudit.source == "agent_rest"))).scalars())
    assert [tuple(card) for card in cards] == [("example-large", "active", 2), ("example-small", "retired", 3)]
    assert links == []
    assert {action.split(":")[0] for action in audited} >= {"model_cards", "model_card_catalog_links", "task_events"}
