# team_links Module

**Path:** `backend/app/migrations/team_links.py`

## Description

Batch changes for team and planning links, preserving retired SQLite IDs.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `op` |
| `contextlib` | `contextmanager` |
| `sqlalchemy` | `sa` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/migrations/team_links.py"]
    n1["backend/app/migrations/versions/20261212_0068_operating_teams.py"]
    n2["backend/app/migrations/versions/20261212_0070_task_model_choice.py"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/team_links.md"
    click n1 "../modules/20261212_0068_operating_teams.md"
    click n2 "../modules/20261212_0070_task_model_choice.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [20261212_0068_operating_teams](../modules/20261212_0068_operating_teams.md) |
| Inbound | [20261212_0070_task_model_choice](../modules/20261212_0070_task_model_choice.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `alter_links` | `(table: str)` | `@contextmanager` | — |
