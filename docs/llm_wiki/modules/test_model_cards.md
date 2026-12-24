# test_model_cards Module

**Path:** `backend/tests/test_model_cards.py`

## Description

Model cards: the catalog of what each model is good at, costs and how fast it is.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `CATALOG_WRITE_SCOPE`, `Authority` |
| `app.commands` | `command_transaction` |
| `app.config` | `get_settings` |
| `app.database` | `get_db` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentIdempotencyRecord`, `AgentModelCatalogEntry`, `TaskEvent` |
| `app.models.identity` | `CommandAudit`, `Principal`, `WorkspaceAuthorityState` |
| `app.models.model_card` | `ModelCard`, `ModelCardCatalogLink` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.model_card_service` | `ModelCardService` |
| `copy` | `copy` |
| `fastapi` | `FastAPI` |
| `gc` | `gc` |
| `httpx` | `httpx` |
| `pytest` | `pytest` |
| `sqlalchemy` | `func`, `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession`, `async_sessionmaker` |
| `tests.support.both_databases` | `both_databases`, `both_databases_session_factory` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_model_cards.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_model_cards.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (2) |
| Outbound | `backend` (11) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_headers` | `(api_key: str, command_key: str \| None = None) -> dict[str, str]` | — | — |
| `_card` | `(key: str = 'example-large', **overrides: Any) -> dict[str, Any]` | — | — |
| `_client` | *(async)* `(app: FastAPI, db: AsyncSession) -> httpx.AsyncClient` | — | — |
| `_setup` | *(async)* `(db: AsyncSession, *entry_keys: str) -> None` | — | — |
| `_create` | *(async)* `(client: httpx.AsyncClient, body: dict[str, Any], command: str, key: str = ADMIN_KEY)` | — | — |
| `test_create_returns_revision_one_and_refuses_duplicates_and_invalid_bodies` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_authority_reads_for_planning_readers_writes_for_admin_or_catalog_scope` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_a_catalog_author_writes_cards_through_the_authority_layer` | *(async)* `(db_session: AsyncSession, monkeypatch: pytest.MonkeyPatch, auth_mode: str) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio`, `@pytest.mark.parametrize('auth_mode', ['managed', 'trusted_local'])` | The author holds no workspace or project role; its scope alone opens the card tables, and each write is audited. |
| `test_every_write_is_audited_even_when_an_earlier_written_object_was_freed` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | A new object can take the memory, and so the id(), of one written and freed earlier in the transaction. |
| `test_patch_needs_the_current_revision_and_retire_keeps_the_card_readable` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_a_stored_agent_command_replays_its_receipt` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_list_filters_by_provider_domain_modality_price_and_catalog_key` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_cards_link_to_catalog_keys_that_exist_and_appear_on_the_catalog_read` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_import_dry_run_reports_without_writing_and_a_real_import_applies_the_same_outcome` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_import_create_only_refuses_a_key_claimed_since_preview` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_concurrent_insert_only_refuses_the_contested_import_item` | *(async)* `(db_session: AsyncSession, db_session_factory: async_sessionmaker[AsyncSession], monkeypatch: pytest.MonkeyPatch) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_prices_are_exact_decimals` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_at_most_one_active_card_describes_a_catalog_entry` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_undated_benchmarks_price_ends_and_domain_titles_save_and_read_back` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_importing_an_unchanged_card_writes_nothing_to_it` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
