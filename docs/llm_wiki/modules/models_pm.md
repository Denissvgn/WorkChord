# pm Module

**Path:** `backend/app/models/pm.py`

## Description

Registered PM harnesses and project ownership.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `Base` |
| `app.utils.time` | `UTCDateTime` |
| `datetime` | `datetime` |
| `sqlalchemy` | `ForeignKey`, `String`, `UniqueConstraint` |
| `sqlalchemy.orm` | `Mapped`, `mapped_column` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/database.py"]
    n1["backend/app/models/__init__.py"]
    n2["backend/app/models/pm.py"]
    n3["backend/app/services/agent_team_setup_service.py"]
    n4["backend/app/services/pm_harness_service.py"]
    n5["backend/app/services/pm_ownership_service.py"]
    n6["backend/app/utils/time.py"]
    n1 --> n2
    n2 --> n0
    n2 --> n6
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n5 --> n2
    n5 --> n4
    click n0 "../modules/app_database.md"
    click n1 "../modules/models___init__.md"
    click n2 "../modules/models_pm.md"
    click n3 "../modules/agent_team_setup_service.md"
    click n4 "../modules/pm_harness_service.md"
    click n5 "../modules/pm_ownership_service.md"
    click n6 "../modules/time.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [models___init__](../modules/models___init__.md) |
| Inbound | [agent_team_setup_service](../modules/agent_team_setup_service.md) |
| Inbound | [pm_harness_service](../modules/pm_harness_service.md) |
| Inbound | [pm_ownership_service](../modules/pm_ownership_service.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [PMHarnessInstallation](../entities/PMHarnessInstallation.md) | 12 | `Base` | — |
| [PMHarnessSession](../entities/PMHarnessSession.md) | 37 | `Base` | — |
| [PMProjectOwner](../entities/models_pm_PMProjectOwner.md) | 50 | `Base` | — |
