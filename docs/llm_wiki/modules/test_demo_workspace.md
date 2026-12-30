# test_demo_workspace Module

**Path:** `backend/tests/test_demo_workspace.py`

## Description

The demo workspace: a seed with every admin state, and a published credential that only a demo server honours.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `database`, `database` |
| `app.cli` | `demo_workspace` |
| `app.cli.demo_workspace` | `TEAM`, `database_state`, `refuse_unless_empty`, `seed_demo_workspace` |
| `app.commands` | `command_transaction` |
| `app.config` | `Settings`, `get_settings` |
| `app.database` | `Base`, `get_db`, `request_command_mode` |
| `app.demo_mode` | `DEMO_ADMIN_API_KEY`, `DEMO_MARKER_KEY`, `DemoWorkspaceRefusal`, `assert_demo_database`, `has_demo_marker` |
| `app.main` | `app`, `app` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry` |
| `app.models.identity` | `Principal` |
| `app.models.project` | `Project` |
| `app.models.system_settings` | `SystemSetting` |
| `app.models.task` | `Task` |
| `app.models.task_merge_approval` | `TaskMergeApproval` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.models.user_session` | `UserSession` |
| `app.security` | `ADMIN_API_KEY_HEADER`, `admin_api_key_is_valid`, `require_admin_api_key` |
| `app.services.agent_team_credentials` | `FilesystemAgentTeamCredentialSink` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupService` |
| `app.services.identity_service` | `digest` |
| `app.services.operating_teams` | `initialize_team_policy` |
| `app.utils.time` | `utc_now` |
| `app.utils.url_policy` | `normalize_provider_api_url` |
| `contextlib` | `ExitStack`, `ExitStack`, `ExitStack` |
| `datetime` | `datetime`, `timezone`, `timedelta`, `datetime`, `timezone` |
| `errno` | `errno`, `errno` |
| `fastapi` | `Depends`, `FastAPI`, `Request` |
| `http.server` | `BaseHTTPRequestHandler`, `HTTPServer` |
| `httpx` | `httpx` |
| `importlib.util` | `importlib.util` |
| `os` | `os`, `os` |
| `pathlib` | `Path` |
| `pydantic` | `ValidationError` |
| `pytest` | `pytest` |
| `pytest_asyncio` | `pytest_asyncio` |
| `shlex` | `shlex`, `shlex` |
| `shutil` | `shutil` |
| `signal` | `signal`, `signal`, `signal`, `signal`, `signal`, `signal`, `signal`, `signal` |
| `socket` | `socket` |
| `sqlalchemy` | `func`, `select` |
| `sqlalchemy.ext.asyncio` | `async_sessionmaker`, `create_async_engine` |
| `stat` | `stat`, `stat` |
| `subprocess` | `subprocess`, `subprocess`, `subprocess`, `subprocess`, `subprocess`, `subprocess`, `subprocess`, `subprocess` |
| `sys` | `sys`, `sys`, `sys`, `sys` |
| `tests.support.working_day` | `child_clock_directory` |
| `threading` | `Thread`, `threading`, `threading` |
| `time` | `time`, `time`, `time`, `time`, `time`, `time` |
| `types` | `SimpleNamespace`, `SimpleNamespace` |
| `unittest.mock` | `Mock`, `Mock` |
| `urllib.parse` | `urlparse` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_demo_workspace.py"]
    n1 --> n0
    click n1 "../modules/test_demo_workspace.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (22) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 6 | 2 |

> All 22 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `no_reserved_ports` | `(monkeypatch)` | `@pytest.fixture(autouse=True)` | The start command reads this setting of the machine; the tests choose their own ports. |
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
| `test_the_demo_gets_an_owner_only_credential_folder_for_connect` | `(monkeypatch, tmp_path)` | — | — |
| `test_a_backend_env_file_does_not_reach_the_demo_server` | `(tmp_path)` | — | — |
| `test_init_db_requires_the_marker_in_demo_mode` | *(async)* `(demo_session, monkeypatch)` | — | — |
| `start_command_module` | `()` | — | — |
| `test_the_start_command_says_where_the_code_goes_and_how_to_get_another` | `(monkeypatch, tmp_path)` | — | — |
| `test_the_start_command_issues_codes_that_confirm_a_demo_browser` | *(async)* `(monkeypatch, tmp_path)` | `@pytest.mark.sqlite` | — |
| `free_port` | `() -> int` | — | — |
| `test_the_demo_checks_both_loopback_families_before_setup` | `(monkeypatch, tmp_path, capsys, service, host)` | `@pytest.mark.allow_network`, `@pytest.mark.skipif(os.name != 'posix', reason='The demo launcher passes listener descriptors on POSIX')`, `@pytest.mark.parametrize('service', ['backend', 'frontend'])`, `@pytest.mark.parametrize('host', ['127.0.0.1', '0.0.0.0', '::1'])` | — |
| `demo_http_servers` | `()` | `@pytest.fixture` | Disposable loopback servers that answer readiness requests with controlled headers. |
| `test_readiness_does_not_follow_a_redirect` | `(demo_http_servers)` | `@pytest.mark.allow_network` | — |
| `test_reserved_listener_requires_ready_child_identity` | `(demo_http_servers)` | `@pytest.mark.allow_network`, `@pytest.mark.skipif(os.name != 'posix', reason='The demo launcher passes listener descriptors on POSIX')` | — |
| `fake_demo_launch` | `(monkeypatch, tmp_path, demo_http_servers)` | `@pytest.fixture` | — |
| `assert_demo_cleanup` | `(demo, *, backend_only = False, retain = False)` | — | — |
| `assert_no_announcement` | `(demo, capsys)` | — | — |
| `test_an_unexpected_readiness_identity_never_publishes_the_demo` | `(fake_demo_launch, capsys, service, backend_only, boundary, retain)` | `@pytest.mark.allow_network`, `@pytest.mark.parametrize(('service', 'backend_only', 'boundary', 'retain'), [('backend', True, 'startup', False), ('frontend', False, 'startup', False), ('frontend', False, 'startup', True), ('backend', False, 'before-code', False), ('frontend', False, 'before-code', False), ('backend', True, 'before-code', True), ('backend', False, 'after-code', False), ('frontend', False, 'after-code', True), ('backend', True, 'after-code', False)])` | — |
| `assert_replacement_cannot_bind` | `(port)` | — | — |
| `test_required_ports_are_reserved_during_seeding` | `(fake_demo_launch, capsys, backend_only)` | `@pytest.mark.allow_network`, `@pytest.mark.parametrize('backend_only', [False, True])` | — |
| `test_a_backend_only_start_names_the_api_and_sends_the_reader_to_their_own_frontend` | `(fake_demo_launch, capsys)` | `@pytest.mark.allow_network` | — |
| `run_start_command` | `(monkeypatch, *arguments: str)` | — | Run ``main`` with what would create anything replaced, and return what it asked to start. |
| `assert_refused` | `(monkeypatch, capsys, arguments: list[str], refusal: str) -> None` | — | — |
| `test_the_start_command_keeps_the_ports_of_the_setting_free` | `(monkeypatch, capsys, frontend, option, port)` | `@pytest.mark.parametrize('frontend', [[], ['--no-frontend']], ids=['frontend', 'backend-only'])`, `@pytest.mark.parametrize(('option', 'port'), [('--backend-port', '49001'), ('--backend-port', '49003'), ('--frontend-port', '49001'), ('--frontend-port', '49002')])` | — |
| `test_the_start_command_keeps_a_default_port_free_too` | `(monkeypatch, capsys, option, port)` | `@pytest.mark.parametrize(('option', 'port'), [('--backend-port', 8001), ('--frontend-port', 5173)])` | — |
| `test_the_start_command_refuses_a_wrong_list_of_reserved_ports` | `(monkeypatch, capsys, setting, wrong)` | `@pytest.mark.parametrize(('setting', 'wrong'), [('web', 'web'), ('49001,web', 'web'), ('49001 49002', '49001 49002'), ('49001,', ''), ('0', '0'), ('65536', '65536'), ('-1', '-1'), ('49001.5', '49001.5'), ('49000-49010', '49000-49010')])` | — |
| `test_the_start_command_takes_any_port_that_the_setting_does_not_name` | `(monkeypatch, setting)` | `@pytest.mark.parametrize('setting', [None, '', '  ', '49001'], ids=['unset', 'empty', 'blank', 'other-ports'])` | — |
| `test_the_start_command_checks_the_frontend_port_without_a_frontend` | `(monkeypatch, capsys, arguments, refusal)` | `@pytest.mark.parametrize(('arguments', 'refusal'), [(['--frontend-port', '70000', '--no-frontend'], '--frontend-port must be between 1 and 65535'), (['--backend-port', '5173', '--no-frontend'], '--backend-port and --frontend-port must be different')])` | — |
| `test_a_live_backend_that_releases_its_listener_cannot_be_replaced` | `(fake_demo_launch, capsys, monkeypatch, backend_only, after_code)` | `@pytest.mark.allow_network`, `@pytest.mark.parametrize('backend_only', [False, True])`, `@pytest.mark.parametrize('after_code', [False, True])` | — |
| `test_a_failed_announcement_flush_cleans_the_demo` | `(fake_demo_launch, monkeypatch, retain, failed_flush)` | `@pytest.mark.allow_network`, `@pytest.mark.parametrize('retain', [False, True])`, `@pytest.mark.parametrize('failed_flush', [1, 5])` | — |
| `process_is_alive` | `(pid: int) -> bool` | — | — |
| `write_fake_demo_tree` | `(root: Path) -> Path` | — | Write the inert tree the fake launcher runs over, and return its command line CLI directory. |
| `test_sigterm_cancels_startup_and_reaps_its_children` | `(tmp_path, demo_http_servers, retain, blocked_stage)` | `@pytest.mark.allow_network`, `@pytest.mark.skipif(os.name != 'posix', reason='The demo launcher passes listener descriptors on POSIX')`, `@pytest.mark.parametrize('retain', [False, True])`, `@pytest.mark.parametrize('blocked_stage', ['seed', 'issuer'])` | — |
| `marked_writes` | `(stream: str, before_first_write: str = '') -> str` | — | Launcher code that leaves a file named ``writing`` when the launcher first writes to a standard stream. |
| `full_pipe` | `() -> tuple[int, int, bytes]` | — | A pipe that takes nothing more until it is read: both ends and the bytes that fill it, whatever its size. |
| `read_to_end` | `(descriptor: int) -> bytes` | — | — |
| `wait_for` | `(condition, process, what: str, seconds: float = 30) -> None` | — | — |
| `inert_demo` | `(tmp_path)` | `@pytest.fixture` | Start the real launcher over an inert tree with chosen output descriptors and a dummy code. |
| `test_a_stop_ends_the_demo_while_nothing_reads_its_output` | `(inert_demo, stderr_shares_the_pipe, retain, delivery)` | `@pytest.mark.allow_network`, `@pytest.mark.parametrize(('stderr_shares_the_pipe', 'retain', 'delivery'), [(False, False, 'once'), (True, False, 'once'), (False, True, 'once'), (False, False, 'repeated'), (False, False, 'without-interrupting-the-write')])` | — |
| `test_the_announcement_still_reaches_a_reader_that_is_there_and_wanted` | `(inert_demo, reader)` | `@pytest.mark.allow_network`, `@pytest.mark.parametrize('reader', ['late', 'gone', 'stops-as-the-write-starts'])` | — |
| `test_a_stop_ends_the_demo_while_nothing_reads_its_errors` | `(inert_demo, failure)` | `@pytest.mark.allow_network`, `@pytest.mark.parametrize('failure', ['a-service-died', 'no-code-was-issued'])` | — |
| `running_demo` | `(tmp_path)` | `@pytest.fixture` | The start command running for real without the frontend, with the ids of what it started. |
| `wait_until_gone` | `(pids: list[int], seconds: float = 15) -> None` | — | — |
| `test_the_running_demo_has_an_empty_owner_only_credential_folder` | `(running_demo)` | — | — |
| `test_ctrl_c_stops_the_demo_workspace_with_status_zero_after_cleanup` | `(running_demo)` | — | — |
| `test_a_demo_process_that_dies_on_its_own_keeps_the_data_and_exits_with_status_one` | `(running_demo)` | — | — |
| `test_the_stop_flag_decides_the_status_of_the_monitor` | `()` | — | — |
| `test_the_start_command_reruns_in_the_backend_environment_only_when_it_must` | `(monkeypatch)` | — | — |
| `test_the_start_command_names_the_uv_command_when_uv_is_missing` | `(monkeypatch)` | — | — |
| `test_the_seed_holds_a_task_awaiting_merge_and_triage_items_that_need_details` | *(async)* `(demo_session, monkeypatch)` | — | — |
| `test_the_demo_cannot_reach_a_public_github_host` | `(monkeypatch, tmp_path)` | — | — |
