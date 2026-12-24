# revision_headers Module

**Path:** `backend/app/routers/revision_headers.py`

## Description

Publish the X-Expected-Revisions header on the operations that read it.

HTTP authority reads and validates the header for every request, and the planning
commands decide what it means. These route dependencies only describe it in the
OpenAPI document: they accept any value, require nothing and change nothing.

## Imports

| Source | Symbols |
|--------|---------|
| `fastapi` | `Depends`, `Header` |
| `typing` | `Annotated` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/routers/operating_teams.py"]
    n1["backend/app/routers/revision_headers.py"]
    n2["backend/app/routers/team.py"]
    n0 --> n1
    n2 --> n0
    n2 --> n1
    click n0 "../modules/routers_operating_teams.md"
    click n1 "../modules/revision_headers.md"
    click n2 "../modules/routers_team.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [routers_operating_teams](../modules/routers_operating_teams.md) |
| Inbound | [routers_team](../modules/routers_team.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_declare` | `(description: str)` | — | — |
