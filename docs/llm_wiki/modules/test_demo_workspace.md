# test_demo_workspace Module

**Path:** `backend/tests/test_demo_workspace.py`

## Description

The demo workspace: a seed with every admin state, and a published credential that only a demo server honours.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `database` |
| `app.cli` | `demo_workspace` |
| `app.cli.demo_workspace` | `TEAM`, `database_state`, `refuse_unless_empty`, `seed_demo_workspace` |
| `app.config` | `Settings`, `get_settings` |
| `app.database` | `Base` |
| `app.demo_mode` | `DEMO_ADMIN_API_KEY`, `DEMO_MARKER_KEY`, `DemoWorkspaceRefusal`, `assert_demo_database`, `has_demo_marker` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry` |
| `app.models.project` | `Project` |
| `app.models.system_settings` | `SystemSetting` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.security` | `ADMIN_API_KEY_HEADER`, `admin_api_key_is_valid`, `require_admin_api_key` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupService` |
| `fastapi` | `Depends`, `FastAPI` |
| `httpx` | `httpx` |
| `importlib.util` | `importlib.util` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pydantic` | `ValidationError` |
| `pytest` | `pytest` |
| `pytest_asyncio` | `pytest_asyncio` |
| `sqlalchemy` | `func`, `select` |
| `sqlalchemy.ext.asyncio` | `async_sessionmaker`, `create_async_engine` |
| `subprocess` | `subprocess` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/demo_workspace.py"]
    n1["backend/app/config.py"]
    n2["backend/app/database.py"]
    n3["backend/app/demo_mode.py"]
    n4["backend/app/models/agent.py"]
    n5["backend/app/models/project.py"]
    n6["backend/app/models/system_settings.py"]
    n7["backend/app/models/task.py"]
    n8["backend/app/models/team_member.py"]
    n9["backend/app/security.py"]
    n10["backend/app/services/agent_team_setup_service.py"]
    n11["backend/tests/test_demo_workspace.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n0 --> n8
    n0 --> n10
    n1 --> n3
    n2 --> n1
    n2 --> n3
    n3 --> n6
    n4 --> n2
    n4 --> n5
    n4 --> n7
    n4 --> n8
    n5 --> n2
    n5 --> n4
    n5 --> n7
    n5 --> n8
    n6 --> n2
    n7 --> n2
    n7 --> n4
    n7 --> n5
    n7 --> n8
    n8 --> n2
    n8 --> n4
    n8 --> n5
    n8 --> n7
    n9 --> n1
    n9 --> n3
    n10 --> n1
    n10 --> n4
    n10 --> n8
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
    click n0 "../modules/demo_workspace.md"
    click n1 "../modules/config.md"
    click n2 "../modules/app_database.md"
    click n3 "../modules/demo_mode.md"
    click n4 "../modules/models_agent.md"
    click n5 "../modules/models_project.md"
    click n6 "../modules/models_system_settings.md"
    click n7 "../modules/models_task.md"
    click n8 "../modules/team_member.md"
    click n9 "../modules/security.md"
    click n10 "../modules/agent_team_setup_service.md"
    click n11 "../modules/test_demo_workspace.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [demo_workspace](../modules/demo_workspace.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [demo_mode](../modules/demo_mode.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_project](../modules/models_project.md) |
| Outbound | [models_system_settings](../modules/models_system_settings.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [team_member](../modules/team_member.md) |
| Outbound | [security](../modules/security.md) |
| Outbound | [agent_team_setup_service](../modules/agent_team_setup_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 6 | 2 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `demo_session` | *(async)* `(request, sqlite_engine, monkeypatch)` | `@pytest_asyncio.fixture(params=[pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.allow_network])])` | — |
| `connection_label` | `(member) -> str` | — | The reading a person gets of a member, from the same fields the team page uses. |
| `test_the_seed_holds_each_connection_state_and_the_admin_surfaces` | *(async)* `(demo_session)` | — | — |
| `test_the_seed_stores_no_credential` | *(async)* `(demo_session)` | — | — |
| `test_the_seed_refuses_a_database_that_holds_data` | *(async)* `(demo_session)` | — | — |
| `test_the_seed_refuses_a_database_with_only_settings` | *(async)* `(demo_session)` | — | — |
| `test_the_seed_refuses_to_run_twice` | *(async)* `(demo_session)` | — | — |
| `test_a_demo_mode_server_needs_the_marker` | *(async)* `(demo_session)` | — | — |
| `test_settings_refuse_the_published_key_outside_demo_mode` | `(monkeypatch)` | — | — |
| `test_the_key_check_rejects_the_demo_credential_when_demo_mode_is_off` | `(monkeypatch)` | — | — |
| `test_an_admin_route_serves_the_demo_credential_only_in_demo_mode` | *(async)* `(monkeypatch)` | — | — |
| `test_the_start_command_fixes_the_settings_that_choose_data_and_keys` | `(monkeypatch, tmp_path)` | — | — |
| `test_a_backend_env_file_does_not_reach_the_demo_server` | `(tmp_path)` | — | — |
| `test_init_db_requires_the_marker_in_demo_mode` | *(async)* `(demo_session, monkeypatch)` | — | — |
