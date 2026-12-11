# PMHarnessSession

**Location:** `backend/app/models/pm.py:37`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_pm](../modules/models_pm.md)

## Description

_Auto-generated from `PMHarnessSession` in `backend/app/models/pm.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `credential_hash` | `Mapped[str]` | `mapped_column(String(64), primary_key=True)` | — |
| `actor_id` | `Mapped[int]` | `mapped_column(ForeignKey('agent_actors.id', ondelete='CASCADE'))` | — |
| `installation_id` | `Mapped[str]` | `mapped_column(ForeignKey('pm_harness_installations.id', ondelete='CASCADE'), index=True)` | — |
| `generation` | `Mapped[int]` | *required* | — |
| `expires_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), index=True)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PMHarnessSession (backend/app/models/pm.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["PMHarnessService.activate (backend/app/services/pm_harness_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/models_pm.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/pm_harness_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_pm](../modules/models_pm.md) | 0 | `actor_id`, `credential_hash`, `expires_at`, `generation`, `installation_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `PMHarnessService.activate` | call | [pm_harness_service](../modules/pm_harness_service.md) | 1 |
