# PMProjectOwner

**Location:** `backend/app/models/pm.py:50`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_pm](../modules/models_pm.md)

## Description

_Auto-generated from `PMProjectOwner` in `backend/app/models/pm.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `topology_id` | `Mapped[int]` | `mapped_column(ForeignKey('agent_team_topologies.id', ondelete='CASCADE'), primary_key=True)` | — |
| `project_id` | `Mapped[int]` | `mapped_column(ForeignKey('projects.id', ondelete='CASCADE'), primary_key=True)` | — |
| `member_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('agent_team_topology_members.id', ondelete='CASCADE'), index=True)` | — |
| `revision` | `Mapped[int]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PMProjectOwner (backend/app/models/pm.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/services/agent_team_setup_service.py"]
    n4["PMOwnershipService.update (backend/app/services/pm_ownership_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/models_pm.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/agent_team_setup_service.md"
    click n4 "../modules/pm_ownership_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_pm](../modules/models_pm.md) | 0 | `member_id`, `project_id`, `revision`, `topology_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `agent_team_setup_service` | import | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `PMOwnershipService.update` | call | [pm_ownership_service](../modules/pm_ownership_service.md) | 1 |
