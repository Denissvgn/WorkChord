# test_projectless_agent_writes Module

**Path:** `backend/tests/test_projectless_agent_writes.py`

## Description

Agent writes to project-less tables: the registered scope or command grant opens them, nothing else does.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `PROJECTLESS_WRITES`, `SUPPLIER_MEASUREMENT_GRANT`, `Authority`, `AuthorityError` |
| `app.database` | `Base` |
| `app.models.agent` | `AgentActor`, `AgentModelCatalogEntry`, `TaskEvent` |
| `app.models.identity` | `CommandAudit` |
| `app.models.model_card` | `ModelCard`, `ModelCardCatalogLink` |
| `app.models.supplier_quota` | `SupplierAccount`, `SupplierQuotaLedgerEntry`, `SupplierQuotaWindow`, `SupplierQuotaWindowState` |
| `app.schemas.agent_planning` | `AgentPlanningCommandContext` |
| `app.schemas.model_card` | `ModelCardCreate`, `ModelCardImportRequest`, `ModelCardRetire`, `ModelCardUpdate` |
| `app.services.model_card_service` | `ModelCardService` |
| `app.utils.time` | `utc_now` |
| `datetime` | `timedelta` |
| `decimal` | `Decimal` |
| `pytest` | `pytest` |
| `pytest_asyncio` | `pytest_asyncio` |
| `sqlalchemy` | `select`, `update` |
| `sqlalchemy.ext.asyncio` | `async_sessionmaker`, `create_async_engine` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/authority.py"]
    n1["backend/app/database.py"]
    n2["backend/app/models/agent.py"]
    n3["backend/app/models/identity.py"]
    n4["backend/app/models/model_card.py"]
    n5["backend/app/models/supplier_quota.py"]
    n6["backend/app/schemas/agent_planning.py"]
    n7["backend/app/schemas/model_card.py"]
    n8["backend/app/services/model_card_service.py"]
    n9["backend/app/utils/time.py"]
    n10["backend/tests/test_projectless_agent_writes.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n2 --> n1
    n2 --> n9
    n3 --> n1
    n3 --> n9
    n4 --> n1
    n4 --> n2
    n4 --> n9
    n5 --> n1
    n5 --> n9
    n8 --> n0
    n8 --> n2
    n8 --> n4
    n8 --> n6
    n8 --> n7
    n8 --> n9
    n10 --> n0
    n10 --> n1
    n10 --> n2
    n10 --> n3
    n10 --> n4
    n10 --> n5
    n10 --> n6
    n10 --> n7
    n10 --> n8
    n10 --> n9
    click n0 "../modules/app_authority.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models_agent.md"
    click n3 "../modules/models_identity.md"
    click n4 "../modules/models_model_card.md"
    click n5 "../modules/models_supplier_quota.md"
    click n6 "../modules/schemas_agent_planning.md"
    click n7 "../modules/schemas_model_card.md"
    click n8 "../modules/model_card_service.md"
    click n9 "../modules/time.md"
    click n10 "../modules/test_projectless_agent_writes.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [models_model_card](../modules/models_model_card.md) |
| Outbound | [models_supplier_quota](../modules/models_supplier_quota.md) |
| Outbound | [schemas_agent_planning](../modules/schemas_agent_planning.md) |
| Outbound | [schemas_model_card](../modules/schemas_model_card.md) |
| Outbound | [model_card_service](../modules/model_card_service.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 2 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `store` | *(async)* `(request, sqlite_engine)` | `@pytest_asyncio.fixture(params=[pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.allow_network])])` | — |
| `_agent` | `(actor_id, scopes = frozenset(), *, source = 'mcp', local = False)` | — | — |
| `_change` | *(async)* `(factory, table, authority, *, grant = None, delete = False)` | — | Write the stored row of ``table`` as ``authority``; return the refusal, or None when the write passed. |
| `test_the_registry_names_the_card_and_supplier_measurement_tables` | `()` | — | — |
| `test_an_agent_without_the_scope_or_grant_is_refused_on_every_registered_table` | *(async)* `(store, table)` | `@pytest.mark.asyncio`, `@pytest.mark.parametrize('table', sorted(CHANGES))` | — |
| `test_the_registered_scope_or_grant_passes_without_internal_authority` | *(async)* `(store, table)` | `@pytest.mark.asyncio`, `@pytest.mark.parametrize('table', sorted(CHANGES))` | — |
| `test_a_permitted_write_is_audited_and_only_card_links_may_be_removed` | *(async)* `(store)` | `@pytest.mark.asyncio` | — |
| `test_a_task_event_outside_the_card_audit_is_judged_by_project_roles` | *(async)* `(store)` | `@pytest.mark.asyncio` | — |
| `test_a_bulk_statement_on_a_registered_table_needs_the_scope_or_grant` | *(async)* `(store, table)` | `@pytest.mark.asyncio`, `@pytest.mark.parametrize('table', ['model_cards', 'model_card_catalog_links', *SUPPLIER_TABLES[:-1]])` | — |
| `test_a_catalog_author_writes_cards_with_the_layer_engaged_on_both_dialects` | *(async)* `(store)` | `@pytest.mark.asyncio` | — |
