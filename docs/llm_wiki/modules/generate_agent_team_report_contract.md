# generate_agent_team_report_contract Module

**Path:** `scripts/generate_agent_team_report_contract.py`

## Description

Generate the JSON Schema for the bounded agent-team setup report on demand.

The schema is not committed to the repository: pass --output to write it where it is
needed, such as a temporary folder.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.schemas.agent_team_setup` | `AgentTeamSetupReport` |
| `argparse` | `argparse` |
| `json` | `json` |
| `pathlib` | `Path` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/schemas/agent_team_setup.py"]
    n1["scripts/generate_agent_team_report_contract.py"]
    n1 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/generate_agent_team_report_contract.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [agent_team_setup](../modules/agent_team_setup.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `parse_args` | `(argv: list[str] \| None = None) -> argparse.Namespace` | — | — |
| `rendered_schema` | `() -> bytes` | — | — |
| `main` | `(argv: list[str] \| None = None) -> int` | — | — |
