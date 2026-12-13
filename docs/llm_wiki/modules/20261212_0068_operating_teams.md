# 20261212_0068_operating_teams Module

**Path:** `backend/app/migrations/versions/20261212_0068_operating_teams.py`

## Description

Add operating teams without inferring membership or relinking legacy work.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `op` |
| `app.migrations.team_links` | `alter_links` |
| `sqlalchemy` | `sa` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/migrations/team_links.py"]
    n1["backend/app/migrations/versions/20261212_0068_operating_teams.py"]
    n1 --> n0
    click n0 "../modules/team_links.md"
    click n1 "../modules/20261212_0068_operating_teams.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [team_links](../modules/team_links.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `upgrade` | `() -> None` | — | — |
| `downgrade` | `() -> None` | — | — |
