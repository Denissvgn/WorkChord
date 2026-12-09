# TaskBriefRevision

**Location:** `backend/app/models/task_brief.py:16`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_task_brief](../modules/models_task_brief.md)

## Description

_Auto-generated from `TaskBriefRevision` in `backend/app/models/task_brief.py`._

Immutable canonical brief history, keyed by original task identity and brief revision. A nullable live task link allows deliberate deletion without rewriting the historical payload.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True)` | — |
| `task_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('tasks.id', ondelete='SET NULL'), index=True)` | — |
| `original_task_id` | `Mapped[int]` | `mapped_column(Integer, index=True)` | — |
| `revision` | `Mapped[int]` | `mapped_column(Integer)` | — |
| `task_version` | `Mapped[int]` | `mapped_column(Integer)` | — |
| `principal_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('principals.id', ondelete='RESTRICT'))` | — |
| `payload` | `Mapped[dict]` | `mapped_column(JSON)` | — |
| `provenance` | `Mapped[str]` | `mapped_column(String(32))` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskBriefRevision (backend/app/models/task_brief.py)"]
    n1["Base (backend/app/database.py)"]
    n2["_seed_delivery (backend/app/cli/demo_workspace.py)"]
    n3["backend/app/models/__init__.py"]
    n4["backend/app/routers/task_domain.py"]
    n5["TaskBriefService.apply_brief (backend/app/services/task_brief_service.py)"]
    n6["backend/app/services/task_recovery_service.py"]
    n7["test_progress_history_rest_and_mcp_pages_and_missing_proof (backend/tests/test_task_domain.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/models_task_brief.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/demo_workspace.md"
    click n3 "../modules/models___init__.md"
    click n4 "../modules/routers_task_domain.md"
    click n5 "../modules/task_brief_service.md"
    click n6 "../modules/task_recovery_service.md"
    click n7 "../modules/test_task_domain.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_task_brief](../modules/models_task_brief.md) | 0 | `created_at`, `id`, `original_task_id`, `payload`, `principal_id`, `provenance`, `revision`, `task_id`, `task_version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_seed_delivery` | call | [demo_workspace](../modules/demo_workspace.md) | 1 |
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `task_domain` | import | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `TaskBriefService.apply_brief` | call | [task_brief_service](../modules/task_brief_service.md) | 1 |
| `task_recovery_service` | import | [task_recovery_service](../modules/task_recovery_service.md) | — |
| `test_progress_history_rest_and_mcp_pages_and_missing_proof` | call | [test_task_domain](../modules/test_task_domain.md) | 1 |
