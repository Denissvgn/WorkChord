# test_agent_team_manifest_codes Module

**Path:** `backend/tests/test_agent_team_manifest_codes.py`

## Description

The codes the team-setup workflow can show are listed, so none ships untranslated.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.main` | `app`, `redact_request_validation_input` |
| `app.routers.agent` | `router` |
| `app.schemas.agent_planning` | `agent_planning` |
| `app.schemas.agent_team_setup` | `schema`, `AgentTeamMaster` |
| `app.services.agent_team_setup_service` | `service` |
| `ast` | `ast` |
| `asyncio` | `asyncio` |
| `copy` | `deepcopy` |
| `fastapi.exceptions` | `RequestValidationError` |
| `fastapi.routing` | `APIRoute` |
| `inspect` | `inspect` |
| `json` | `json`, `_json` |
| `pathlib` | `Path` |
| `pydantic` | `BaseModel`, `ValidationError`, `ValidationError` |
| `pytest` | `pytest` |
| `re` | `re` |
| `tests.test_agent_team_setup` | `example_payload` |
| `textwrap` | `textwrap` |
| `typing` | `Any`, `get_args` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/main.py"]
    n1["backend/app/routers/agent.py"]
    n2["backend/app/schemas/agent_planning.py"]
    n3["backend/app/schemas/agent_team_setup.py"]
    n4["backend/app/services/agent_team_setup_service.py"]
    n5["backend/tests/test_agent_team_manifest_codes.py"]
    n6["backend/tests/test_agent_team_setup.py"]
    n0 --> n1
    n0 --> n3
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n2 --> n3
    n4 --> n2
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    click n0 "../modules/app_main.md"
    click n1 "../modules/routers_agent.md"
    click n2 "../modules/schemas_agent_planning.md"
    click n3 "../modules/agent_team_setup.md"
    click n4 "../modules/agent_team_setup_service.md"
    click n5 "../modules/test_agent_team_manifest_codes.md"
    click n6 "../modules/test_agent_team_setup.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [routers_agent](../modules/routers_agent.md) |
| Outbound | [schemas_agent_planning](../modules/schemas_agent_planning.md) |
| Outbound | [agent_team_setup](../modules/agent_team_setup.md) |
| Outbound | [agent_team_setup_service](../modules/agent_team_setup_service.md) |
| Outbound | [test_agent_team_setup](../modules/test_agent_team_setup.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_codes_in` | `(node: ast.AST, module: object) -> set[str]` | — | — |
| `backend_codes` | `() -> set[str]` | — | Codes the setup modules put in validation, plan, apply and status blockers. |
| `_module_codes` | `(module: object) -> set[str]` | — | — |
| `test_listed_codes_match_the_codes_the_setup_service_emits` | `() -> None` | — | — |
| `raised_rule_codes` | `() -> set[str]` | — | Every code raised with ManifestRuleError. A code that is not a literal would be invisible, so it fails. |
| `test_every_raised_rule_code_is_listed_exactly_once` | `() -> None` | — | — |
| `_duplicate_credential_detail` | `() -> list[dict]` | — | — |
| `test_the_duplicate_credential_reference_response_keeps_its_stable_code_beside_the_english_message` | `() -> None` | — | — |
| `_raises` | `(node: ast.AST, owner: str = '')` | — | (enclosing class and function, raised name) for every raise that names an exception. |
| `_source_tree` | `(subject: object) -> ast.Module` | — | — |
| `_setup_routes` | `() -> list[APIRoute]` | — | — |
| `test_every_refusal_of_a_setup_request_names_its_rule` | `() -> None` | — | — |
| `test_the_shared_contract_checks_are_reached_only_through_the_coding_wrapper` | `() -> None` | — | — |
| `_member` | `(key: str, role: str, scope: str, mode: str, package: str) -> dict[str, Any]` | — | — |
| `_valid_requests` | `() -> dict[str, dict[str, Any]]` | — | One accepted body of each team setup request model, with every field present. |
| `_request_models` | `() -> list[type[BaseModel]]` | — | — |
| `_absent_fields` | `(model: type[BaseModel], body: dict[str, Any], path: str) -> list[str]` | — | Fields of a model, and of the models it nests, that the body does not set and so would not be broken. |
| `_broken` | `(value: Any)` | — | Every copy of ``value`` with one node replaced, removed, added or renamed. |
| `test_the_request_bodies_cover_every_setup_route_and_field` | `() -> None` | — | — |
| `test_no_broken_value_is_refused_without_a_code_or_a_schema_type` | `(model: type[BaseModel]) -> None` | `@pytest.mark.parametrize('model', _request_models(), ids=lambda model: model.__name__)` | A new validator that raises a plain error, or fails with another exception, shows up here by itself. |
