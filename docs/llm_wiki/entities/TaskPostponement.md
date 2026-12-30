# TaskPostponement

**Location:** `backend/app/models/task_postponement.py:18`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_task_postponement](../modules/models_task_postponement.md)

## Description

One postponement of one task, kept after reactivation as its history.

A task has at most one open postponement: the row whose ``reactivated_at``
is null. ``from_status`` decides where reactivation returns the task:
resolved work returns to resolved, planned and active work to planned.
``released`` lists the claim, assignments and runs the postponement ended.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `task_id` | `Mapped[int]` | `mapped_column(ForeignKey('tasks.id', ondelete='CASCADE'), nullable=False)` | — |
| `from_status` | `Mapped[str]` | `mapped_column(String(16), nullable=False)` | — |
| `reason` | `Mapped[str]` | `mapped_column(Text, nullable=False)` | — |
| `postponed_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `postponed_by_principal_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('principals.id', ondelete='SET NULL'))` | — |
| `postponed_by_actor_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('agent_actors.id', ondelete='SET NULL'))` | — |
| `task_version` | `Mapped[int]` | `mapped_column(Integer, nullable=False)` | — |
| `released` | `Mapped[dict]` | `mapped_column(JSON, nullable=False, default=dict)` | — |
| `reactivated_at` | `Mapped[datetime \| None]` | `mapped_column(UTCDateTime())` | — |
| `reactivated_to_status` | `Mapped[str \| None]` | `mapped_column(String(16))` | — |
| `reactivation_trigger` | `Mapped[str \| None]` | `mapped_column(String(32))` | — |
| `reactivation_reason` | `Mapped[str \| None]` | `mapped_column(Text)` | — |
| `reactivated_by_principal_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('principals.id', ondelete='SET NULL'))` | — |
| `reactivated_by_actor_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('agent_actors.id', ondelete='SET NULL'))` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskPostponement (backend/app/models/task_postponement.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/services/delivery_time_service.py"]
    n4["TaskPostponementService.postpone (backend/app/services/task_postponement_service.py)"]
    n5["backend/app/services/task_reactivation_service.py"]
    n6["backend/app/services/task_replacement_service.py"]
    n7["backend/tests/migrations/test_task_postponement_migration.py"]
    n8["test_waits_need_evidence_and_open_ones_have_no_length (backend/tests/test_delivery_time_records.py)"]
    n9["backend/tests/test_task_postponement.py"]
    n10["backend/tests/test_task_reactivation.py"]
    n11["test_stopped_dependencies_are_their_own_reason (backend/tests/test_task_root_blocker.py)"]
    n12["_postponed (backend/tests/test_task_supersession.py)"]
    n13["test_a_postponed_original_has_its_postponement_closed (backend/tests/test_task_supersession.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/models_task_postponement.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/delivery_time_service.md"
    click n4 "../modules/task_postponement_service.md"
    click n5 "../modules/task_reactivation_service.md"
    click n6 "../modules/task_replacement_service.md"
    click n7 "../modules/test_task_postponement_migration.md"
    click n8 "../modules/test_delivery_time_records.md"
    click n9 "../modules/test_task_postponement.md"
    click n10 "../modules/test_task_reactivation.md"
    click n11 "../modules/test_task_root_blocker.md"
    click n12 "../modules/test_task_supersession.md"
    click n13 "../modules/test_task_supersession.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_task_postponement](../modules/models_task_postponement.md) | 0 | `from_status`, `id`, `postponed_at`, `postponed_by_actor_id`, `postponed_by_principal_id`, `reactivated_at`, `reactivated_by_actor_id`, `reactivated_by_principal_id`, `reactivated_to_status`, `reactivation_reason`, `reactivation_trigger`, `reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `delivery_time_service` | import | [delivery_time_service](../modules/delivery_time_service.md) | — |
| `TaskPostponementService.postpone` | call | [task_postponement_service](../modules/task_postponement_service.md) | 1 |
| `task_reactivation_service` | import | [task_reactivation_service](../modules/task_reactivation_service.md) | — |
| `task_replacement_service` | import | [task_replacement_service](../modules/task_replacement_service.md) | — |
| `test_task_postponement_migration` | import | [test_task_postponement_migration](../modules/test_task_postponement_migration.md) | — |
| `test_waits_need_evidence_and_open_ones_have_no_length` | call | [test_delivery_time_records](../modules/test_delivery_time_records.md) | 1 |
| `test_task_postponement` | import | [test_task_postponement](../modules/test_task_postponement.md) | — |
| `test_task_reactivation` | import | [test_task_reactivation](../modules/test_task_reactivation.md) | — |
| `test_stopped_dependencies_are_their_own_reason` | call | [test_task_root_blocker](../modules/test_task_root_blocker.md) | 1 |
| `_postponed` | call | [test_task_supersession](../modules/test_task_supersession.md) | 1 |
| `test_a_postponed_original_has_its_postponement_closed` | call | [test_task_supersession](../modules/test_task_supersession.md) | 1 |
