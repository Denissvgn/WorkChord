# test_agent_team_manifest_codes Module

**Path:** `backend/tests/test_agent_team_manifest_codes.py`

## Description

The codes the team-setup workflow can show are listed, so none ships untranslated.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.main` | `redact_request_validation_input` |
| `app.schemas.agent_team_setup` | `schema`, `AgentTeamMaster` |
| `app.services.agent_team_setup_service` | `service` |
| `ast` | `ast` |
| `asyncio` | `asyncio` |
| `copy` | `deepcopy` |
| `fastapi.exceptions` | `RequestValidationError` |
| `json` | `json`, `_json` |
| `pathlib` | `Path` |
| `pydantic` | `ValidationError` |
| `re` | `re` |
| `tests.test_agent_team_setup` | `example_payload` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/main.py"]
    n1["backend/app/schemas/agent_team_setup.py"]
    n2["backend/app/services/agent_team_setup_service.py"]
    n3["backend/tests/test_agent_team_manifest_codes.py"]
    n4["backend/tests/test_agent_team_setup.py"]
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n4 --> n0
    n4 --> n1
    n4 --> n2
    click n0 "../modules/app_main.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/agent_team_setup_service.md"
    click n3 "../modules/test_agent_team_manifest_codes.md"
    click n4 "../modules/test_agent_team_setup.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [agent_team_setup](../modules/agent_team_setup.md) |
| Outbound | [agent_team_setup_service](../modules/agent_team_setup_service.md) |
| Outbound | [test_agent_team_setup](../modules/test_agent_team_setup.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_codes_in` | `(node: ast.AST, module: object) -> set[str]` | — | — |
| `backend_codes` | `() -> set[str]` | — | Codes the setup modules put in validation, plan, apply and status blockers. |
| `_module_codes` | `(module: object) -> set[str]` | — | — |
| `test_listed_codes_match_the_codes_the_setup_service_emits` | `() -> None` | — | — |
| `test_listed_schema_error_codes_match_the_rules_the_manifest_schema_raises` | `() -> None` | — | — |
| `_duplicate_credential_detail` | `() -> list[dict]` | — | — |
| `test_the_duplicate_credential_reference_response_keeps_its_stable_code_beside_the_english_message` | `() -> None` | — | — |
