# test_agent_team_contract_scripts Module

**Path:** `backend/tests/test_agent_team_contract_scripts.py`

## Description

The agent-team schema scripts render their schema on demand and need an output path.

## Imports

| Source | Symbols |
|--------|---------|
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `runpy` | `runpy` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_schema_renders_with_its_identity` | `(script, name)` | `@pytest.mark.parametrize('script,name', SCRIPTS.items())` | — |
| `test_script_writes_only_where_it_is_told` | `(script, name, tmp_path)` | `@pytest.mark.parametrize('script,name', SCRIPTS.items())` | — |
| `test_script_without_an_output_path_asks_for_one` | `(script, capsys)` | `@pytest.mark.parametrize('script', SCRIPTS)` | — |
