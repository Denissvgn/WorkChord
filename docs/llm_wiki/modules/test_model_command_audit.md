# test_model_command_audit Module

**Path:** `backend/tests/test_model_command_audit.py`

## Description

Model commands: one transaction, one receipt and an exact audit trail for each.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app` | `mcp_agent_tools`, `mcp_server` |
| `app.authority` | `Authority` |
| `app.commands` | `command_transaction` |
| `app.config` | `get_settings` |
| `app.database` | `get_db` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentIdempotencyRecord`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.identity` | `CommandAudit`, `Principal`, `WorkspaceAuthorityState` |
| `app.models.model_card` | `ModelCard`, `ModelCardCatalogLink` |
| `app.models.routing_qualification` | `RoutingQualificationKey`, `RoutingQualificationKeyRevision` |
| `app.schemas.agent_planning` | `AgentPlanningCommandContext` |
| `app.schemas.agent_routing` | `AgentModelBindingCreate`, `AgentModelBindingUpdate`, `AgentModelCatalogCreate`, `AgentModelCatalogUpdate` |
| `app.schemas.model_card` | `ModelCardCreate`, `ModelCardImportRequest`, `ModelCardUpdate` |
| `app.schemas.routing_qualification` | `RoutingQualificationKeyDeclare`, `RoutingQualificationKeyRevise` |
| `app.services.agent_model_catalog_service` | `AgentModelCatalogService`, `AgentModelConflictError` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.model_card_service` | `ModelCardRefusedError`, `ModelCardService` |
| `app.services.routing_qualification_key_service` | `RoutingQualificationKeyService` |
| `asyncio` | `asyncio` |
| `collections` | `Counter` |
| `contextlib` | `asynccontextmanager` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession`, `async_sessionmaker`, `create_async_engine` |
| `tests.support.both_databases` | `both_databases`, `both_databases_session_factory` |
| `tests.test_model_cards` | `_card` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_model_command_audit.py"]
    n1 --> n0
    click n1 "../modules/test_model_command_audit.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (21) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 21 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_Stop](../entities/test_model_command_audit_Stop.md) | 749 | `Exception` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_entry` | `(key: str, publisher: str) -> dict[str, Any]` | — | — |
| `_command` | `(key: str) -> AgentPlanningCommandContext` | — | — |
| `_headers` | `(key: str \| None = None) -> dict[str, str]` | — | — |
| `_seed` | *(async)* `(factory: async_sessionmaker[AsyncSession], *, admin_role: str = 'pm') -> dict[str, int]` | — | An admin and two agent clients, each with its own stored actor. |
| `_assign` | *(async)* `(factory, actor_id: int, binding_id: int, task_factory, db_session) -> int` | — | One queued assignment bound to a model, so that a model change has live work to mark. |
| `_client` | *(async)* `(factory: async_sessionmaker[AsyncSession])` | `@asynccontextmanager` | The application with the production session ownership: one session and command per request. |
| `_state` | *(async)* `(factory: async_sessionmaker[AsyncSession]) -> dict[str, list[tuple[Any, ...]]]` | — | Every stored row a model command can write, with every column. |
| `_new_ids` | `(before: dict[str, list[tuple[Any, ...]]], after: dict[str, list[tuple[Any, ...]]]) -> dict[str, list[int]]` | — | — |
| `_trail` | *(async)* `(factory, correlation: str) -> tuple[Counter, set[tuple[str \| None, str]], list[TaskEvent]]` | — | The command audit rows and the events that carry one correlation id. |
| `_receipt_id` | *(async)* `(factory, key: str) -> int` | — | — |
| `_expect_trail` | *(async)* `(factory, key: str, rows: dict[str, list[int]], *, event_types: list[str], receipt: bool = True) -> None` | — | Exactly these audit rows, one per object, all with this command's reason and correlation. |
| `test_every_http_command_writes_one_exact_trail_and_replays_without_writing` | *(async)* `(db_session_factory, db_session, task_factory) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_a_repeated_operator_command_is_refused_without_writing` | *(async)* `(db_session_factory, monkeypatch: pytest.MonkeyPatch) -> None` | `@both_databases`, `@pytest.mark.asyncio` | The operator has no stored actor and so no receipt: its keys and revisions refuse a repeat. |
| `test_an_mcp_command_records_its_own_reason_and_correlation` | *(async)* `(db_session_factory, monkeypatch: pytest.MonkeyPatch) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `_direct` | *(async)* `(db: AsyncSession, actor_id: int) -> tuple[AgentActor, Authority]` | — | A session a caller keeps: its authority holds one reason and correlation for everything. |
| `test_commands_on_one_session_never_share_a_reason_or_correlation` | *(async)* `(db_session_factory) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_an_outer_command_keeps_every_inner_trail_and_alone_commits` | *(async)* `(db_session_factory) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_a_refusal_inside_an_outer_command_lets_nothing_commit` | *(async)* `(db_session_factory, monkeypatch: pytest.MonkeyPatch, refused: str) -> None` | `@both_databases`, `@pytest.mark.asyncio`, `@pytest.mark.parametrize('refused', ['card', 'import'])` | — |
| `_raise_after` | `(monkeypatch: pytest.MonkeyPatch, owner: type, name: str) -> None` | — | — |
| `test_a_rejected_command_leaves_nothing_and_its_key_stays_free` | *(async)* `(db_session_factory, monkeypatch: pytest.MonkeyPatch, refusal: str) -> None` | `@both_databases`, `@pytest.mark.asyncio`, `@pytest.mark.parametrize('refusal', ['before-any-write', 'dirty-object', 'binding-after-flush', 'card-after-flush', 'receipt-integrity-error', 'unique-key', 'import-after-flush', 'commit'])` | — |
| `_nothing` | *(async)* `() -> None` | — | — |
| `_meet_before_writing` | `(monkeypatch: pytest.MonkeyPatch) -> None` | — | Both commands find no receipt before either one writes, as racing requests do. |
| `test_racing_requests_with_one_key_both_get_the_one_receipt` | *(async)* `(db_session_factory, monkeypatch: pytest.MonkeyPatch, operation: str) -> None` | `@both_databases`, `@pytest.mark.asyncio`, `@pytest.mark.parametrize('operation', ['create', 'update'])` | — |
| `test_racing_commands_keep_their_own_trails` | *(async)* `(db_session_factory, monkeypatch: pytest.MonkeyPatch, cards: int) -> None` | `@both_databases`, `@pytest.mark.asyncio`, `@pytest.mark.parametrize('cards', [1, 2])` | — |
