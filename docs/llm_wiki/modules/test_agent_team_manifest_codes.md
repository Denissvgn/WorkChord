# test_agent_team_manifest_codes Module

**Path:** `backend/tests/test_agent_team_manifest_codes.py`

## Description

The codes the team-setup workflow can show are listed, so none ships untranslated.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.schemas.agent_team_setup` | `schema` |
| `app.services.agent_team_setup_service` | `service` |
| `ast` | `ast` |
| `json` | `json` |
| `pathlib` | `Path` |
| `re` | `re` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/schemas/agent_team_setup.py"]
    n1["backend/app/services/agent_team_setup_service.py"]
    n2["backend/tests/test_agent_team_manifest_codes.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup_service.md"
    click n2 "../modules/test_agent_team_manifest_codes.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [agent_team_setup](../modules/agent_team_setup.md) |
| Outbound | [agent_team_setup_service](../modules/agent_team_setup_service.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_codes_in` | `(node: ast.AST, module: object) -> set[str]` | — | — |
| `backend_codes` | `() -> set[str]` | — | Codes the setup modules put in validation, plan, apply and status blockers. |
| `_module_codes` | `(module: object) -> set[str]` | — | — |
| `test_listed_codes_match_the_codes_the_setup_service_emits` | `() -> None` | — | — |
