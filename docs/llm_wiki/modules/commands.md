# commands Module

**Path:** `backend/app/commands.py`

## Description

Aggregate reservations can require complete observed revisions for structural and shared-input commands. A bounded transport revision map is merged with body revisions only when values agree; protected iteration reservations are remembered within the command. Transport context and command observations are cleared at the owning transaction boundary.

Owns apply and rollback-only transactions. Shared planning reserves the workspace coordinator before project, iteration and task locks; iterations and tasks are acquired in ascending ID order. Each command reserves one version per affected task. Before commit, delivery changes invalidate downstream evidence and notification intents join the same transaction. Failures and previews roll back snapshots, history, revisions and outbox rows together.

Shared-input commands re-resolve the complete affected scope under the planning coordinator lock. Explicit empty or partial observations cannot acquire newly affected plans; conflicting body/header revisions fail before snapshots and reservations. Profile-local capacity writes retain their own version contract while internally invalidating private plans without consuming transport revision maps.

Shared-input reservations validate one complete outer scope before any mutation. Nested import writes must remain within that approved scope and reuse its version reservations. An empty observed map remains distinct from omitted context. A freshly created iteration may be added only by its owning import transaction with its known initial revision.

A capacity allocation removal reserves the shared planning input and affected iteration revisions before choosing how to reserve task versions. A verified unused row needs no task-version changes. The transaction still captures the normal recovery points.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `internal_authority`, `AuthorityError`, `internal_authority`, `require_project`, `AuthorityError`, `internal_authority`, `internal_authority` |
| `app.models.capacity` | `PlanningState` |
| `app.models.iteration` | `Iteration`, `Iteration` |
| `app.models.project` | `Project` |
| `app.models.recovery` | `ApplicationSnapshot` |
| `app.models.task` | `Task`, `Task`, `Task` |
| `app.mutation_versions` | `require_mutation_revision`, `require_mutation_revision` |
| `app.refusal_next_steps` | `with_next_step` |
| `app.runtime_telemetry` | `metrics` |
| `app.services.accepted_prerequisites` | `check_pending_prerequisites` |
| `app.services.allocation_removal` | `inspect_allocation_history`, `is_unused_allocation` |
| `app.services.calendar_rules` | `reserve_iteration_annuals` |
| `app.services.capacity_transfers` | `transfer_iteration_ids` |
| `app.services.delivery_dependency_service` | `DeliveryDependencyService` |
| `app.services.discussion_service` | `DiscussionService` |
| `app.services.execution_planning_window` | `current_window`, `extension_input`, `live_assignments`, `make_window`, `seal_authority`, `task_context` |
| `app.services.planning_input_context` | `affected_iteration_ids` |
| `app.services.snapshot_service` | `SnapshotService` |
| `app.services.task_reactivation_service` | `process_reactivation_checks` |
| `app.services.task_service` | `TaskService` |
| `app.utils.not_found` | `NotFoundError` |
| `app.utils.time` | `utc_now` |
| `contextlib` | `asynccontextmanager` |
| `dataclasses` | `dataclass`, `field` |
| `functools` | `wraps` |
| `inspect` | `python_inspect` |
| `sqlalchemy` | `select`, `text`, `update` |
| `sqlalchemy.dialects.postgresql` | `insert` |
| `sqlalchemy.dialects.sqlite` | `insert` |
| `sqlalchemy.exc` | `DBAPIError` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `sqlalchemy.orm.attributes` | `set_committed_value` |
| `typing` | `Any`, `Literal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/commands.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/commands.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (181) |
| Outbound | `backend` (22) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 193 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [CommandState](../entities/CommandState.md) | 15 | — | — |
| [AggregateVersionConflict](../entities/AggregateVersionConflict.md) | 50 | `RuntimeError` | — |
| [HierarchyScopeError](../entities/HierarchyScopeError.md) | 61 | `RuntimeError` | — |
| [PlanningConflict](../entities/PlanningConflict.md) | 66 | `RuntimeError` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `lock_planning` | *(async)* `(db, *, expected = None, observe_only = False)` | — | Reserve shared planning before narrower locks, once per command including previews. |
| `current_command` | `(db) -> CommandState \| None` | — | — |
| `commit_or_flush` | *(async)* `(db) -> None` | — | Collaborators flush under an owner; standalone legacy calls retain commit behavior. |
| `command_transaction` | *(async)* `(db: AsyncSession, *, mode = 'apply', commit = True)` | `@asynccontextmanager` | — |
| `atomic_command` | `(function)` | — | Give standalone service commands an owner without committing inside another command. |
| `preview_command` | `(function)` | — | Give a calculation a rollback boundary in every transport and direct invocation. |
| `lock_backlog_project` | *(async)* `(db, project_id)` | — | Serialize unscheduled hierarchy writes without manufacturing an iteration. |
| `lock_iterations` | *(async)* `(db: AsyncSession, iteration_ids, *, expected = None, require_expected = False, revision_field = 'expected_revisions') -> dict[int, int]` | — | Acquire aggregate locks in ascending ID order, then task locks in ascending ID order. |
| `before_table_locks` | *(async)* `(db, table) -> None` | — | Wait for a dispatch here, before this command locks a row that it is about to write in ``table``. |
| `plan_lock_round` | `(task_iteration, record_iteration, busy) -> list[tuple[int \| str, bool]]` | — | The rows that a round of ``lock_task_after_iteration`` locks, in order, each with whether only if it is free. |
| `lock_task_after_iteration` | *(async)* `(db, task_id, names) -> bool` | — | Lock a task for a new row that also names an iteration, without the shared planning lock. |
| `planning_input_reservation` | *(async)* `(db, kind, values)` | `@asynccontextmanager` | Validate one complete outer observation and bound nested input writes to it. |
| `schedule_input_command` | `(kind)` | — | Capture and revise every affected iteration before editing shared planning inputs. |
