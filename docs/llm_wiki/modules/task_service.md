# task_service Module

**Path:** `backend/app/services/task_service.py`

## Description

Task service with business logic.

The owner-name loader also marks each loaded task with whether an agent holds a live execution assignment (`agent_working`), in one query, so lists and filters can tell agent-held work from unassigned work without exposing assignment details.

Task and aggregate versions fence edits and structural commands. Merge/unmerge reconcile old/new ancestors with leaf-only effort and lower-number-is-higher priority; claimed descendants require recovery. Pure rearrangement preserves valid accepted leaf evidence and effective optional/deferred meaning with audit, while content changes invalidate old acceptance. An empty summary remains structural rather than becoming invented leaf work.

Task commands share transaction ownership and task/iteration version fences. Unscheduled project work uses a project lock and transactional backlog recovery points. Human ownership survives schedule moves while capacity is cleared when the iteration changes. The complete graph loader remains authoritative for execution and structural mutation; bounded UI detail is a separate service. Public owner names are projected only through authorized task scope.

Backlog project changes require edit permission in both scopes. Project locks are acquired in ascending ID order and the task scope is rechecked before writing. The complete subtree must have no incoming or outgoing dependency across its boundary. Both backlogs receive transactional recovery points, descendants reserve one version per command, and rejected moves roll everything back. Actual dependency changes invalidate current progress and acceptance through general updates and individual add/remove commands. Immutable evidence history remains available, a command reserves one task version, and no-op dependency requests retain their current version. Locked graph relationships are loaded explicitly before applying a dependency update.

Generic task events reserve the review evidence issue and revocation names for the operator's attestation command. The attestation service records the issuer's bound identity and its own idempotent result in the task ledger.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `require_project`, `internal_authority`, `internal_authority`, `AuthorityError`, `internal_authority` |
| `app.commands` | `atomic_command`, `command_transaction`, `commit_or_flush`, `lock_iterations`, `current_command`, `lock_planning`, `lock_backlog_project`, `lock_backlog_project`, `current_command` |
| `app.models.agent` | `TaskEvent`, `AgentActor`, `AgentTaskAssignment`, `AgentTaskAssignment`, `AgentTaskAssignment` |
| `app.models.delivery_dependency` | `DeliveryDependency` |
| `app.models.iteration` | `Iteration`, `Iteration` |
| `app.models.project` | `Project`, `ProjectMilestone` |
| `app.models.request_source` | `RequestSourceLink` |
| `app.models.task` | `Task`, `TaskDependency`, `TaskStatus` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile` |
| `app.models.triage` | `TriageItem` |
| `app.mutation_versions` | `require_mutation_revision` |
| `app.query_limits` | `CollectionLimitExceededError`, `MAX_ITERATION_TREE_TASKS` |
| `app.runtime_telemetry` | `metrics` |
| `app.schemas.task` | `TaskAssignee`, `TaskClaimedBy`, `TaskCreate`, `TaskImportDestination`, `TaskMilestone`, `TaskProject`, `TaskResponse`, `TaskUpdate` |
| `app.services.agent_readiness` | `evaluate_agent_readiness` |
| `app.services.agent_work_service` | `AgentHeldWorkConflict` |
| `app.services.backlog_snapshot_service` | `BacklogSnapshotService`, `BacklogSnapshotService` |
| `app.services.delivery_dependency_service` | `DeliveryDependencyService` |
| `app.services.execution_planning_window` | `current_window`, `execution_context`, `fence_planning_only_edit`, `is_planning_only_change`, `live_assignments` |
| `app.services.external_link_service` | `ExternalLinkService` |
| `app.services.language_service` | `automatic_child_status_reason`, `incomplete_dependency_message`, `resolve_runtime_ui_language`, `task_requires_schedule_message` |
| `app.services.operating_teams` | `clear_planned_choice`, `require_assignee` |
| `app.services.outbound_webhook_service` | `emit_outbound_webhook_event` |
| `app.services.planning_issues` | `LIVE_EXECUTION_ASSIGNMENT_STATES` |
| `app.services.retained_work` | `retained_work` |
| `app.services.snapshot_service` | `SnapshotService` |
| `app.services.task_brief_service` | `clear_execution_evidence`, `TaskBriefService`, `TaskBriefService`, `render_brief`, `clear_acceptance`, `clear_execution_evidence`, `clear_execution_evidence`, `clear_execution_evidence`, `tolerant_brief_for_read` |
| `app.services.task_domain_service` | `require_owner`, `normalize_effort`, `require_owner`, `nominal_day_hours`, `normalize_effort`, `require_owner`, `require_owner`, `nominal_day_hours` |
| `app.services.task_hierarchy_service` | `TaskHierarchyService`, `TaskTreeIntegrityError` |
| `app.services.task_import_service` | `TaskImportService` |
| `app.services.task_postponement_service` | `require_unreferenced`, `require_unreferenced` |
| `app.services.task_routing_service` | `enforce_routing` |
| `app.services.task_status_service` | `TaskStatusService` |
| `app.services.work_metrics` | `task_signals`, `task_signals` |
| `app.utils.not_found` | `NotFoundError` |
| `datetime` | `date` |
| `json` | `json`, `json`, `json` |
| `sqlalchemy` | `and_`, `or_`, `select`, `update`, `delete`, `update` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `sqlalchemy.orm` | `attributes`, `selectinload`, `attributes`, `attributes` |
| `typing` | `Any`, `Optional`, `Sequence` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/task_service.py"]
    n2["scripts"]
    n0 --> n1
    n1 --> n0
    n2 --> n1
    click n1 "../modules/task_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (101) |
| Inbound | `scripts` (2) |
| Outbound | `backend` (35) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 128 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TaskVersionConflictError](../entities/TaskVersionConflictError.md) | 52 | `RuntimeError` | Raised when an optimistic task write no longer matches the stored version. |
| [TaskService](../entities/TaskService.md) | 73 | — | Service for task operations. |
