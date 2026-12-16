# operating_teams Module

**Path:** `backend/app/models/operating_teams.py`

## Description

Reusable rosters independent of credentials and runtime topology.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `Base` |
| `app.utils.time` | `UTCDateTime`, `utc_now` |
| `datetime` | `datetime` |
| `sqlalchemy` | `CheckConstraint`, `ForeignKey`, `JSON`, `String`, `UniqueConstraint`, `false` |
| `sqlalchemy.orm` | `Mapped`, `mapped_column` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/demo_workspace.py"]
    n1["backend/app/database.py"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/models/operating_teams.py"]
    n4["backend/app/models/project.py"]
    n5["backend/app/services/agent_work_service.py"]
    n6["backend/app/services/operating_teams.py"]
    n7["backend/app/services/team_transition.py"]
    n8["backend/app/utils/time.py"]
    n9["backend/tests/test_operating_teams.py"]
    n10["backend/tests/test_task_model_choice.py"]
    n11["scripts/ci/serve_disposable_api.py"]
    n0 --> n1
    n0 --> n3
    n0 --> n4
    n0 --> n6
    n0 --> n8
    n2 --> n3
    n2 --> n4
    n3 --> n1
    n3 --> n8
    n4 --> n1
    n4 --> n3
    n4 --> n8
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n5 --> n8
    n6 --> n3
    n6 --> n4
    n7 --> n3
    n7 --> n4
    n7 --> n6
    n9 --> n3
    n9 --> n4
    n9 --> n6
    n9 --> n7
    n10 --> n3
    n10 --> n4
    n11 --> n1
    n11 --> n3
    n11 --> n4
    click n0 "../modules/demo_workspace.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/models_operating_teams.md"
    click n4 "../modules/models_project.md"
    click n5 "../modules/agent_work_service.md"
    click n6 "../modules/services_operating_teams.md"
    click n7 "../modules/team_transition.md"
    click n8 "../modules/time.md"
    click n9 "../modules/test_operating_teams.md"
    click n10 "../modules/test_task_model_choice.md"
    click n11 "../modules/serve_disposable_api.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [demo_workspace](../modules/demo_workspace.md) |
| Inbound | [models___init__](../modules/models___init__.md) |
| Inbound | [models_project](../modules/models_project.md) |
| Inbound | [agent_work_service](../modules/agent_work_service.md) |
| Inbound | [services_operating_teams](../modules/services_operating_teams.md) |
| Inbound | [team_transition](../modules/team_transition.md) |
| Inbound | [test_operating_teams](../modules/test_operating_teams.md) |
| Inbound | [test_task_model_choice](../modules/test_task_model_choice.md) |
| Inbound | [serve_disposable_api](../modules/serve_disposable_api.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [OperatingTeam](../entities/models_operating_teams_OperatingTeam.md) | 11 | `Base` | — |
| [OperatingTeamMember](../entities/OperatingTeamMember.md) | 21 | `Base` | — |
| [OperatingTeamEvent](../entities/OperatingTeamEvent.md) | 35 | `Base` | — |
