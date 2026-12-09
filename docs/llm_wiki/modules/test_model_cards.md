# test_model_cards Module

**Path:** `backend/tests/test_model_cards.py`

## Description

Model cards: the catalog of what each model is good at, costs and how fast it is.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `get_settings` |
| `app.database` | `get_db` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentModelCatalogEntry`, `TaskEvent` |
| `app.models.identity` | `CommandAudit`, `Principal`, `WorkspaceAuthorityState` |
| `app.models.model_card` | `ModelCard`, `ModelCardCatalogLink` |
| `app.services.agent_service` | `hash_api_key` |
| `copy` | `copy` |
| `fastapi` | `FastAPI` |
| `httpx` | `httpx` |
| `pytest` | `pytest` |
| `sqlalchemy` | `func`, `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/database.py"]
    n2["backend/app/main.py"]
    n3["backend/app/models/agent.py"]
    n4["backend/app/models/identity.py"]
    n5["backend/app/models/model_card.py"]
    n6["backend/app/services/agent_service.py"]
    n7["backend/tests/test_model_cards.py"]
    n8["backend/tests/test_model_cards_rules.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    n3 --> n1
    n4 --> n1
    n5 --> n1
    n5 --> n3
    n6 --> n0
    n6 --> n3
    n6 --> n4
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n6
    n8 --> n1
    n8 --> n2
    n8 --> n7
    click n0 "../modules/config.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/app_main.md"
    click n3 "../modules/models_agent.md"
    click n4 "../modules/models_identity.md"
    click n5 "../modules/models_model_card.md"
    click n6 "../modules/agent_service.md"
    click n7 "../modules/test_model_cards.md"
    click n8 "../modules/test_model_cards_rules.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_model_cards_rules](../modules/test_model_cards_rules.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [models_model_card](../modules/models_model_card.md) |
| Outbound | [agent_service](../modules/agent_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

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
| `test_patch_needs_the_current_revision_and_retire_keeps_the_card_readable` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_a_stored_agent_command_replays_its_receipt` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_list_filters_by_provider_domain_modality_price_and_catalog_key` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_cards_link_to_catalog_keys_that_exist_and_appear_on_the_catalog_read` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_import_dry_run_reports_without_writing_and_a_real_import_applies_the_same_outcome` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_prices_are_exact_decimals` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_at_most_one_active_card_describes_a_catalog_entry` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_undated_benchmarks_price_ends_and_domain_titles_save_and_read_back` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
