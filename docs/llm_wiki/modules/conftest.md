# conftest Module

**Path:** `backend/tests/conftest.py`

## Description

Shared isolated SQLite and PostgreSQL lifecycle fixtures.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app` | `models` |
| `app.config` | `get_settings` |
| `app.database` | `Base` |
| `app.models.agent` | `AgentActor` |
| `app.models.calendar` | `Calendar` |
| `app.models.iteration` | `Iteration` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile` |
| `app.services.agent_routing_rollout` | `AgentRoutingTopologyReadiness`, `reset_agent_routing_topology_readiness`, `set_agent_routing_topology_readiness` |
| `app.services.agent_skill_bundle_service` | `AgentSkillBundleService` |
| `collections.abc` | `AsyncIterator`, `Awaitable`, `Callable`, `Iterator` |
| `datetime` | `date` |
| `gc` | `gc` |
| `itertools` | `count` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `pytest_asyncio` | `pytest_asyncio` |
| `shutil` | `shutil` |
| `socket` | `socket` |
| `sqlalchemy` | `create_engine`, `event` |
| `sqlalchemy.engine` | `make_url` |
| `sqlalchemy.ext.asyncio` | `AsyncEngine`, `AsyncSession`, `async_sessionmaker`, `create_async_engine` |
| `sqlalchemy.pool` | `NullPool` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tests.support` | `FailureInjector`, `FrozenClock`, `LegacySQLiteFactory`, `MappedModelFactory`, `PostgresTestDatabase`, `PostgresTestDatabaseManager`, `lock_order` |
| `tests.support.database` | `server_sqlite_connect_args` |
| `tests.support.host_names` | `searched_journals`, `tmp_path` |
| `tests.support.working_day` | `require_test_clock` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/conftest.py"]
    n1 --> n0
    click n1 "../modules/conftest.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (15) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 2 |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `rows_locked_in_order` | `() -> Iterator[None]` | `@pytest.fixture(autouse=True)` | Fail a test whose requests locked rows in an order that can deadlock on PostgreSQL. |
| `agent_skill_artifact_root` | `(tmp_path_factory: pytest.TempPathFactory) -> Path` | `@pytest.fixture(scope='session')` | Build the same integrity-indexed role release used in deployments. |
| `deployed_agent_skill_release` | `(agent_skill_artifact_root: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]` | `@pytest.fixture` | — |
| `no_unapproved_network` | `(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> None` | `@pytest.fixture(autouse=True)` | Fail unit tests that accidentally cross a network boundary. |
| `qualified_model_aware_routing_test_context` | `(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]` | `@pytest.fixture` | Run legacy routing suites behind an explicit server-owned test topology. |
| `mapped_model_factory` | `() -> MappedModelFactory` | `@pytest.fixture` | — |
| `legacy_sqlite_factory` | `() -> LegacySQLiteFactory` | `@pytest.fixture` | — |
| `frozen_clock` | `() -> FrozenClock` | `@pytest.fixture` | — |
| `failure_injector` | `() -> FailureInjector` | `@pytest.fixture` | — |
| `configure_database` | `(monkeypatch: pytest.MonkeyPatch)` | `@pytest.fixture` | Point shared database helpers at one test target and clear caches. |
| `sqlite_database_url` | `(tmp_path: Path) -> str` | `@pytest.fixture` | — |
| `sqlite_schema_template` | `(tmp_path_factory: pytest.TempPathFactory) -> Path` | `@pytest.fixture(scope='session')` | One SQLite file per test process that holds the mapped schema, copied by each test. |
| `sqlite_engine` | *(async)* `(sqlite_database_url: str, sqlite_schema_template: Path) -> AsyncIterator[AsyncEngine]` | `@pytest_asyncio.fixture` | — |
| `db_session_factory` | *(async)* `(sqlite_engine: AsyncEngine) -> AsyncIterator[async_sessionmaker[AsyncSession]]` | `@pytest_asyncio.fixture` | Yield a factory so concurrency tests can open independent transactions. |
| `db_session` | *(async)* `(db_session_factory: async_sessionmaker[AsyncSession]) -> AsyncIterator[AsyncSession]` | `@pytest_asyncio.fixture` | — |
| `profile_factory` | *(async)* `(db_session: AsyncSession) -> AsyncIterator[Callable[..., Awaitable[TeamMemberProfile]]]` | `@pytest_asyncio.fixture` | Persist deterministic reusable routing profiles. |
| `actor_factory` | *(async)* `(db_session: AsyncSession) -> AsyncIterator[Callable[..., Awaitable[AgentActor]]]` | `@pytest_asyncio.fixture` | Persist deterministic actors with optional profile bindings. |
| `team_member_factory` | *(async)* `(db_session: AsyncSession) -> AsyncIterator[Callable[..., Awaitable[TeamMember]]]` | `@pytest_asyncio.fixture` | Persist deterministic capacity owners with optional profile/iteration links. |
| `task_factory` | *(async)* `(db_session: AsyncSession) -> AsyncIterator[Callable[..., Awaitable[Task]]]` | `@pytest_asyncio.fixture` | Persist deterministic tasks with an isolated valid calendar/iteration graph. |
| `postgres_database` | `() -> Iterator[PostgresTestDatabase]` | `@pytest.fixture` | — |
| `postgres_schema_template` | `() -> Iterator[tuple[PostgresTestDatabaseManager, str]]` | `@pytest.fixture(scope='session')` | One database per test process holding the mapped schema, copied by each test. |
| `postgres_schema_database` | `(postgres_schema_template: tuple[PostgresTestDatabaseManager, str]) -> Iterator[PostgresTestDatabase]` | `@pytest.fixture` | A fresh PostgreSQL database that already has the ``Base.metadata`` schema. |
| `pytest_runtest_teardown` | `(item: pytest.Item) -> Iterator[None]` | `@pytest.hookimpl(wrapper=True)` | After every test, require that it left the one test clock as it was. |
| `pytest_terminal_summary` | `(terminalreporter: Any, exitstatus: int, config: pytest.Config) -> None` | — | Say how many PostgreSQL variants skipped when no PostgreSQL server was configured. |
