# test_saved_view_service Module

**Path:** `backend/tests/test_saved_view_service.py`

## Description

Saved-view task filter normalization and matching behavior.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `command` |
| `app` | `database`, `mcp_agent_tools` |
| `app.commands` | `command_transaction` |
| `app.database` | `get_db`, `request_command_mode` |
| `app.main` | `app` |
| `app.models.identity` | `Principal` |
| `app.models.saved_view` | `SavedView` |
| `app.models.user_session` | `UserSession` |
| `app.schemas.saved_view` | `SavedViewCreateRequest`, `SavedViewType` |
| `app.services.saved_view_service` | `DEFAULT_SAVED_VIEW_DEFINITIONS`, `SavedViewService` |
| `app.services.upgrade_service` | `alembic_config`, `head_revision`, `run_alembic_upgrade`, `run_database_repairs` |
| `datetime` | `UTC`, `datetime` |
| `fastapi` | `Request` |
| `httpx` | `httpx` |
| `math` | `nan` |
| `pytest` | `pytest` |
| `sqlalchemy` | `sa` |
| `sqlalchemy.ext.asyncio` | `AsyncSession`, `async_sessionmaker`, `create_async_engine` |
| `sqlalchemy.pool` | `NullPool` |
| `tests.support.both_databases` | `both_databases`, `both_databases_session_factory` |
| `types` | `SimpleNamespace` |
| `typing` | `Any`, `cast` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/commands.py"]
    n1["backend/app/database.py"]
    n2["backend/app/main.py"]
    n3["backend/app/mcp_agent_tools.py"]
    n4["backend/app/models/identity.py"]
    n5["backend/app/models/saved_view.py"]
    n6["backend/app/models/user_session.py"]
    n7["backend/app/schemas/saved_view.py"]
    n8["backend/app/services/saved_view_service.py"]
    n9["backend/app/services/upgrade_service.py"]
    n10["backend/tests/support/both_databases.py"]
    n11["backend/tests/test_saved_view_service.py"]
    n1 --> n0
    n1 --> n9
    n2 --> n0
    n2 --> n1
    n3 --> n0
    n3 --> n7
    n3 --> n8
    n4 --> n1
    n5 --> n1
    n5 --> n6
    n6 --> n1
    n6 --> n4
    n6 --> n5
    n8 --> n0
    n8 --> n5
    n8 --> n7
    n9 --> n0
    n9 --> n1
    n9 --> n8
    n11 --> n0
    n11 --> n1
    n11 --> n2
    n11 --> n3
    n11 --> n4
    n11 --> n5
    n11 --> n6
    n11 --> n7
    n11 --> n8
    n11 --> n9
    n11 --> n10
    click n0 "../modules/commands.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/app_main.md"
    click n3 "../modules/mcp_agent_tools.md"
    click n4 "../modules/models_identity.md"
    click n5 "../modules/models_saved_view.md"
    click n6 "../modules/user_session.md"
    click n7 "../modules/schemas_saved_view.md"
    click n8 "../modules/saved_view_service.md"
    click n9 "../modules/upgrade_service.md"
    click n10 "../modules/both_databases.md"
    click n11 "../modules/test_saved_view_service.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [commands](../modules/commands.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [models_saved_view](../modules/models_saved_view.md) |
| Outbound | [user_session](../modules/user_session.md) |
| Outbound | [schemas_saved_view](../modules/schemas_saved_view.md) |
| Outbound | [saved_view_service](../modules/saved_view_service.md) |
| Outbound | [upgrade_service](../modules/upgrade_service.md) |
| Outbound | [both_databases](../modules/both_databases.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 5 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `service_without_database` | `() -> SavedViewService` | — | — |
| `test_task_milestone_and_attention_filters_normalize` | `(filters_json: dict[str, Any]) -> None` | `@pytest.mark.parametrize('filters_json', [{'milestoneId': 12, 'needsAttention': True}, {'milestoneId': None, 'needsAttention': False}])` | — |
| `test_task_milestone_and_attention_filters_reject_invalid_values` | `(filters_json: dict[str, Any]) -> None` | `@pytest.mark.parametrize('filters_json', [{'milestoneId': True}, {'milestoneId': 0}, {'milestoneId': '12'}, {'needsAttention': 1}, {'needsAttention': 'true'}])` | — |
| `test_legacy_task_view_filters_keep_their_values_and_default_new_filters` | `() -> None` | — | — |
| `test_task_view_can_be_saved_filtered_by_a_stopped_state` | `(state: str) -> None` | `@pytest.mark.parametrize('state', ['postponed', 'canceled', 'superseded'])` | — |
| `test_task_view_still_refuses_an_unknown_status` | `() -> None` | — | — |
| `task_response` | `(*, assignee: Any = None, effort_days: Any = 1, is_deferred: bool = False, is_composite: bool = False, children: list[Any] \| None = None) -> SimpleNamespace` | — | — |
| `test_task_planning_issue_filter_normalizes_supported_values` | `(planning_issue: str \| None) -> None` | `@pytest.mark.parametrize('planning_issue', [None, 'unassigned', 'missing-effort', 'any'])` | — |
| `test_task_planning_issue_filter_rejects_unknown_values` | `(planning_issue: Any) -> None` | `@pytest.mark.parametrize('planning_issue', ['', 'missing_effort', 'UNASSIGNED', True, ['unassigned']])` | — |
| `test_task_planning_issue_filter_persists_in_saved_view` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.asyncio` | — |
| `test_task_milestone_and_attention_filters_persist_in_saved_view` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.asyncio` | — |
| `test_triage_view_keeps_every_filter_and_reads_an_older_view_with_defaults` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.asyncio` | — |
| `test_task_planning_issue_matching_uses_planning_leaf_semantics` | `() -> None` | — | — |
| `test_task_planning_issue_filter_preserves_matching_child_context` | `() -> None` | — | — |
| `stored_views` | *(async)* `(db: AsyncSession) -> dict[str, dict[str, Any]]` | — | Every stored column of every view, keyed by seed key, or by name for a person's own view. |
| `change_view` | *(async)* `(db: AsyncSession, seed_key: str, **values: Any) -> None` | — | — |
| `seed_released_workspace` | *(async)* `(db: AsyncSession) -> None` | — | Built-in views as a released version left them: today's rows with the earlier descriptions. |
| `wording_on_rest_and_mcp` | *(async)* `(factory, monkeypatch: pytest.MonkeyPatch) -> list[dict[str, tuple[str, str]]]` | — | — |
| `test_new_and_upgraded_workspaces_word_built_in_views_alike_on_rest_and_mcp` | *(async)* `(db_session_factory, monkeypatch: pytest.MonkeyPatch) -> None` | `@both_databases` | — |
| `test_repair_changes_only_descriptions_that_still_hold_a_released_default` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases` | — |
| `test_upgrade_command_rewords_released_views_and_a_downgrade_leaves_them` | `(dialect: str, revision: str, request: pytest.FixtureRequest, tmp_path, configure_database, monkeypatch: pytest.MonkeyPatch) -> None` | `@pytest.mark.parametrize('revision', ['20261212_0070', '20261215_0071'])`, `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.allow_network])])` | — |
