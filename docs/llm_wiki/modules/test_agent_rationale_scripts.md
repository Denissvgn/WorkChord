# test_agent_rationale_scripts Module

**Path:** `backend/tests/test_agent_rationale_scripts.py`

## Description

The two operator scripts that send ``--rationale`` carry it whole, whatever its letters.

Each script runs as a command against a local listener that keeps what it sent. The kept request is then given to the
application, so the check covers the bytes on the wire and the reason the server stores.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentTeamApplyRun`, `TaskEvent` |
| `app.services.agent_service` | `hash_api_key` |
| `app.utils.agent_rationale` | `decode_agent_rationale` |
| `base64` | `base64` |
| `collections.abc` | `Iterator` |
| `http.server` | `BaseHTTPRequestHandler`, `ThreadingHTTPServer` |
| `httpx` | `httpx` |
| `importlib.util` | `importlib.util` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tests.test_agent_rationale_replay` | `_apply_request` |
| `tests.test_agent_team_setup` | `example_payload` |
| `tests.test_agent_team_setup_stored_contract` | `store_team` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `threading` | `threading` |
| `types` | `ModuleType` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/main.py"]
    n2["backend/app/models/agent.py"]
    n3["backend/app/services/agent_service.py"]
    n4["backend/app/utils/agent_rationale.py"]
    n5["backend/tests/test_agent_rationale_replay.py"]
    n6["backend/tests/test_agent_rationale_scripts.py"]
    n7["backend/tests/test_agent_team_setup.py"]
    n8["backend/tests/test_agent_team_setup_stored_contract.py"]
    n9["backend/tests/test_delivery_scenarios.py"]
    n1 --> n0
    n3 --> n0
    n3 --> n2
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n6 --> n5
    n6 --> n7
    n6 --> n8
    n6 --> n9
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n9
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n7
    n9 --> n1
    n9 --> n3
    click n0 "../modules/config.md"
    click n1 "../modules/app_main.md"
    click n2 "../modules/models_agent.md"
    click n3 "../modules/agent_service.md"
    click n4 "../modules/agent_rationale.md"
    click n5 "../modules/test_agent_rationale_replay.md"
    click n6 "../modules/test_agent_rationale_scripts.md"
    click n7 "../modules/test_agent_team_setup.md"
    click n8 "../modules/test_agent_team_setup_stored_contract.md"
    click n9 "../modules/test_delivery_scenarios.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [config](../modules/config.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [agent_rationale](../modules/agent_rationale.md) |
| Outbound | [test_agent_rationale_replay](../modules/test_agent_rationale_replay.md) |
| Outbound | [test_agent_team_setup](../modules/test_agent_team_setup.md) |
| Outbound | [test_agent_team_setup_stored_contract](../modules/test_agent_team_setup_stored_contract.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Listener](../entities/test_agent_rationale_scripts_Listener.md) | 68 | — | A local HTTP server that keeps each request and answers the next canned body. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_script` | `(path: Path) -> ModuleType` | — | — |
| `test_each_script_and_the_server_agree_on_every_character` | `(path, reason)` | `@pytest.mark.parametrize('path', [SETUP, CARDS], ids=['setup_agent_team', 'explorer_cards'])`, `@pytest.mark.parametrize('reason', ['', 'a', ASCII, '  spaces at both ends  ', '~', 'Café décidé', '«quotes»', RUSSIAN, 'a\tb', 'line\r\nbreak', '  пробелы по краям  ', '🚀' * 2000, 'nul\x00byte', 'del\x7f'])` | — |
| `_run` | `(script: Path, *arguments: str \| bytes, **environment: str) -> subprocess.CompletedProcess` | — | — |
| `_send_to_application` | *(async)* `(listener: Listener, index: int) -> httpx.Response` | — | Give the application the request a script sent, header for header. |
| `test_the_card_import_stores_the_reason_of_the_command_line` | *(async)* `(delivery_store, tmp_path, reason)` | `@pytest.mark.allow_network`, `@pytest.mark.parametrize('reason', [RUSSIAN, ASCII], ids=['Russian', 'printable ASCII'])` | — |
| `test_the_team_apply_stores_the_reason_of_the_command_line` | *(async)* `(delivery_store, tmp_path, monkeypatch, reason)` | `@pytest.mark.allow_network`, `@pytest.mark.usefixtures('deployed_agent_skill_release')`, `@pytest.mark.parametrize('reason', [RUSSIAN, ASCII, '  По краям пробелы  ', b'\xff broken'], ids=['Russian', 'printable ASCII', 'outer spaces', 'bytes that are not UTF-8'])` | — |
