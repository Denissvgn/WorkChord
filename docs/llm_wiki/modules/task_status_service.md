# task_status_service Module

**Path:** `backend/app/services/task_status_service.py`

## Description

Task status transitions, roll-up reconciliation, and status reporting.

Legacy execution transitions recheck the same complete ancestry policy as canonical manual actions. Deferral prevents execution start or resolution while review-authorized rework retains its distinct non-executor attribution. Rejected transitions roll back their aggregate and recovery reservations with the owning command.

Retains planned/active/resolved/closed transitions while separating actual UTC start/resolve/accept events from forecast dates and committed baselines. Acceptance requires review authority and is bound to the current task revision; automatic parent roll-up cannot fabricate independent leaf acceptance.

Direct lifecycle changes retain planned, active, resolved and closed values; summaries derive status from children. Human manual starts preserve forecast dates while recording actual UTC events. Independent acceptance is checked before closure. A review-authorized rejection returns work to active without attributing execution to the reviewer and requires fresh progress for subsequent acceptance.

For scheduled work, the forecast follows what happened: a start moves the task to the actual day and keeps its length, earlier or later, and a submit ends it on the actual day. A later end shifts planned dependents; the server makes that shift itself, so a caller without planning scope can still start late work.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AuthorityError`, `internal_authority`, `require_project`, `require_project`, `internal_authority` |
| `app.commands` | `atomic_command`, `command_transaction`, `commit_or_flush`, `current_command`, `lock_iterations`, `PlanningConflict`, `PlanningConflict`, `PlanningConflict` |
| `app.models.calendar` | `Calendar` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task`, `TaskDependency`, `TaskStatus` |
| `app.models.task_status_log` | `TaskStatusLog` |
| `app.query_limits` | `CollectionLimitExceededError`, `MAX_BOUNDED_LIST_ITEMS` |
| `app.services.accepted_prerequisites` | `accepted_unmerged`, `record_start` |
| `app.services.capacity_service` | `CapacityService` |
| `app.services.delivery_dependency_service` | `DeliveryDependencyService` |
| `app.services.identity_service` | `acting_principal_id` |
| `app.services.iteration_service` | `IterationService` |
| `app.services.language_service` | `automatic_child_status_reason`, `backlog_schedule_message`, `closed_iteration_next_step`, `closed_iteration_schedule_message`, `incomplete_dependency_message`, `resolve_runtime_ui_language`, `schedule_next_step_message` |
| `app.services.outbound_webhook_service` | `OutboundWebhookService` |
| `app.services.quota_planning` | `blocking` |
| `app.services.scheduler_service` | `rebind_queued_assignments` |
| `app.services.snapshot_service` | `SnapshotService` |
| `app.services.task_approval_service` | `require_approval_gates` |
| `app.services.task_brief_service` | `TaskBriefService`, `TaskBriefService` |
| `app.services.task_hierarchy_service` | `TaskTreeIntegrityError` |
| `app.services.task_reactivation_service` | `request_reactivation_check` |
| `app.services.task_root_blocker_service` | `TaskRootBlockerService`, `root_blocker_suffix` |
| `app.services.task_service` | `TaskService` |
| `app.services.team_service` | `TeamService` |
| `app.services.work_metrics` | `effectively_deferred_ids`, `effective_work_flags`, `working_today`, `task_signals` |
| `app.utils.time` | `utc_now` |
| `collections` | `deque` |
| `contextlib` | `nullcontext` |
| `dataclasses` | `dataclass` |
| `datetime` | `date`, `timedelta` |
| `json` | `json` |
| `sqlalchemy` | `and_`, `case`, `desc`, `func`, `or_`, `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `sqlalchemy.orm` | `aliased`, `selectinload` |
| `typing` | `Any`, `Optional`, `Sequence`, `TYPE_CHECKING` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/task_status_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/task_status_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (10) |
| Outbound | `backend` (27) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 35 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TaskStatusService](../entities/TaskStatusService.md) | 89 | — | Own status transitions, dependent cascades, and parent reconciliation. |
| [ScheduleState](../entities/ScheduleState.md) | 693 | — | What the capacity check says about applying an iteration's schedule now, without calculating one. |
| [IterationFacts](../entities/IterationFacts.md) | 733 | — | What a schedule refusal needs to know about all the tasks of one iteration, read in one statement. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `require_agent_protocol` | `(db: AsyncSession) -> None` | — | — |
| `require_workable` | `(task: Task) -> None` | — | — |
| `require_leaf` | `(task: Task) -> None` | — | — |
| `require_not_deferred` | `(task: Task) -> None` | — | — |
| `require_start_gates` | *(async)* `(db: AsyncSession, task: Task) -> None` | — | Refuse a start while a delivery prerequisite or an owner's approval is missing. |
| `require_start_checks` | *(async)* `(db: AsyncSession, task: Task) -> None` | — | The refusals a start meets before the one for missing dates, in the order ``change_status`` meets them. |
| `auto_schedule_blockers` | *(async)* `(db: AsyncSession, iteration_id: int) -> ScheduleState` | — | Read what keeps an iteration's schedule from being applied now. |
| `iteration_facts` | *(async)* `(db: AsyncSession, iteration_id: int) -> IterationFacts` | — | — |
| `may_schedule` | `(authority, project_id, facts: IterationFacts, *, with_reason: bool = False) -> bool` | — | Whether this caller would be let calculate and apply the schedule of a task's iteration. |
| `schedule_refusal` | *(async)* `(db: AsyncSession, task: Task, language, *, root_blocker: bool = False, cache: dict \| None = None) -> str` | — | The words for a task that lacks a scheduled date, from facts that are cheap to read. |
