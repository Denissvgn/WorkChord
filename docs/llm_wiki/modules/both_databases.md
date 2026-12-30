# both_databases Module

**Path:** `backend/tests/support/both_databases.py`

## Description

Run a backend test on SQLite and on PostgreSQL through one shared fixture.

Opt in from a test module with one import line and one decorator per test::

    from tests.support.both_databases import both_databases, both_databases_session_factory  # noqa: F401

    @both_databases
    async def test_something(db_session): ...

The imported fixture is registered under the name ``db_session_factory``, so it
overrides the SQLite factory of ``tests/conftest.py`` for that module and every
fixture built on it (``db_session`` and friends) follows the selected database.
Tests that are not decorated keep running on SQLite only.

``@both_databases`` expands a test into two variants. The ``sqlite`` variant
carries the ``sqlite`` marker and uses the ordinary SQLite factory. The
``postgresql`` variant carries the ``postgresql`` and ``allow_network`` markers,
asks for the ``postgres_schema_database`` fixture (which skips the test when
``POSTGRES_ADMIN_URL`` is not set): a fresh database copied from a per-process
template that holds the ``Base.metadata`` schema. The engine is disposed
afterwards. ``db_session_factory`` yields an ``async_sessionmaker`` with
``expire_on_commit=False`` in both variants.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `collections.abc` | `AsyncIterator` |
| `pytest` | `pytest` |
| `pytest_asyncio` | `pytest_asyncio` |
| `sqlalchemy.ext.asyncio` | `AsyncSession`, `async_sessionmaker`, `create_async_engine` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/tests/support/both_databases.py"]
    n1["backend/tests/test_agent_model_catalog_api.py"]
    n2["backend/tests/test_agent_team_setup.py"]
    n3["backend/tests/test_catalog_read_scope.py"]
    n4["backend/tests/test_delivery_time_catch_up.py"]
    n5["backend/tests/test_delivery_time_records.py"]
    n6["backend/tests/test_lock_order.py"]
    n7["backend/tests/test_model_cards.py"]
    n8["backend/tests/test_model_command_audit.py"]
    n9["backend/tests/test_saved_view_service.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n8 --> n7
    n9 --> n0
    click n0 "../modules/both_databases.md"
    click n1 "../modules/test_agent_model_catalog_api.md"
    click n2 "../modules/test_agent_team_setup.md"
    click n3 "../modules/test_catalog_read_scope.md"
    click n4 "../modules/test_delivery_time_catch_up.md"
    click n5 "../modules/test_delivery_time_records.md"
    click n6 "../modules/test_lock_order.md"
    click n7 "../modules/test_model_cards.md"
    click n8 "../modules/test_model_command_audit.md"
    click n9 "../modules/test_saved_view_service.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_agent_model_catalog_api](../modules/test_agent_model_catalog_api.md) |
| Inbound | [test_agent_team_setup](../modules/test_agent_team_setup.md) |
| Inbound | [test_catalog_read_scope](../modules/test_catalog_read_scope.md) |
| Inbound | [test_delivery_time_catch_up](../modules/test_delivery_time_catch_up.md) |
| Inbound | [test_delivery_time_records](../modules/test_delivery_time_records.md) |
| Inbound | [test_lock_order](../modules/test_lock_order.md) |
| Inbound | [test_model_cards](../modules/test_model_cards.md) |
| Inbound | [test_model_command_audit](../modules/test_model_command_audit.md) |
| Inbound | [test_saved_view_service](../modules/test_saved_view_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 2 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `both_databases_session_factory` | *(async)* `(request: pytest.FixtureRequest, db_session_factory: async_sessionmaker[AsyncSession]) -> AsyncIterator[async_sessionmaker[AsyncSession]]` | `@pytest_asyncio.fixture(name='db_session_factory')` | The SQLite factory, or a factory on a fresh PostgreSQL database for a test run on both. |
