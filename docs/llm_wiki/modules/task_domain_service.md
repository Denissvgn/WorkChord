# task_domain_service Module

**Path:** `backend/app/services/task_domain_service.py`

## Description

Durable ownership, normalized effort and explicit task-domain commands.

Execution actions use complete scoped ancestry and the shared inherited work policy. Manual start and resolution reject direct or ancestor deferral with the existing typed blocker, and authoritative commands recheck under the current scope locks. Structural ancestry failures become typed conflicts without exposing unrelated scope details.

Shared domain policy projects allowed actions and typed blockers across REST and MCP. Explicit human manual execution records actual events without manufacturing a schedule or estimate. Cancellation verifies current claim/run/assignment ownership before invalidating it; reopen clears current acceptance and progress. Commit/uncommit preserve task identity and durable ownership.

Calendar reassignment refreshes nominal workday and derived effort-day values under the existing planning transaction and version reservations. Canonical hours, unknown or zero estimates, estimate provenance and actual execution records are preserved.

Progress availability follows open-leaf execution permission and excludes direct agent evidence writes, which use their fenced work protocol. Current review projection support is advertised only with the adopted domain state; current verdicts and bounded history have distinct read surfaces.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AuthorityError`, `internal_authority`, `may_override_as_owner`, `require_project` |
| `app.commands` | `PlanningConflict`, `atomic_command`, `current_command`, `lock_iterations`, `PlanningConflict`, `PlanningConflict` |
| `app.config` | `get_settings`, `get_settings` |
| `app.models.agent` | `AgentActor`, `AgentRun`, `AgentTaskAssignment` |
| `app.models.calendar` | `Calendar` |
| `app.models.identity` | `Principal`, `PrincipalProfileLink`, `ProjectMembership`, `WorkspaceMembership` |
| `app.models.iteration` | `Iteration` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.task_status_log` | `TaskStatusLog`, `TaskStatusLog` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.refusal_next_steps` | `next_step_for`, `next_step_for` |
| `app.schemas.task_domain` | `TaskActionsResponse`, `TaskActionRequest` |
| `app.services.agent_work_service` | `AgentWorkService` |
| `app.services.delivery_dependency_service` | `DeliveryDependencyService` |
| `app.services.delivery_merge_gate` | `DeliveryMergePending`, `merge_hold` |
| `app.services.live_attempt` | `only_observed_updates` |
| `app.services.manual_provenance_service` | `provenance_blockers` |
| `app.services.operating_teams` | `resolve_project_team`, `clear_planned_choice` |
| `app.services.owner_acceptance` | `is_own_manual_work` |
| `app.services.profile_merge_service` | `refuse_merged_profile` |
| `app.services.review_provenance` | `different_publisher_required`, `mark_server_interruption`, `record_server_end_profile`, `different_publisher_required` |
| `app.services.snapshot_service` | `SnapshotService` |
| `app.services.task_approval_service` | `gate_message`, `unmet_approval_gates`, `recorder_blockers` |
| `app.services.task_brief_service` | `TaskBriefService`, `clear_acceptance` |
| `app.services.task_hierarchy_service` | `TaskTreeIntegrityError`, `TaskTreeIntegrityError` |
| `app.services.task_postponement_service` | `postponement_actions` |
| `app.services.task_replacement_service` | `replaced_by`, `SUPERSESSION`, `replacing` |
| `app.services.task_root_blocker_service` | `TaskRootBlockerService` |
| `app.services.task_service` | `TaskService` |
| `app.services.work_metrics` | `effective_work_flags` |
| `app.utils.not_found` | `NotFoundError` |
| `app.utils.time` | `utc_now`, `as_utc` |
| `copy` | `copy` |
| `decimal` | `Decimal`, `ROUND_HALF_UP` |
| `sqlalchemy` | `or_`, `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/task_domain_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/task_domain_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (31) |
| Outbound | `backend` (32) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 60 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TaskDomainService](../entities/TaskDomainService.md) | 216 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `normalize_effort` | `(values: dict, day_hours: float, *, current_hours = None) -> dict` | — | Hours are authoritative; round once to six decimals, preserving zero and unknown. |
| `nominal_day_hours` | *(async)* `(db, iteration_id) -> float` | — | — |
| `refresh_nominal_day_hours` | *(async)* `(db, iteration_ids, day_hours)` | — | Refresh display units under the caller's planning-input reservations. |
| `domain_capabilities` | *(async)* `(db)` | — | Advertise adoption only after the installed schema's backfill is complete. |
| `require_owner` | *(async)* `(db, profile_id, project_id)` | — | Validate human ownership independently of capacity IDs and agent assignment. |
| `action_projection` | `(task, authority, *, dependencies_complete = True, live_assignment = False)` | — | Transport-independent availability; execution commands recheck under row locks. |
| `release_execution` | *(async)* `(db, task, reason, *, expected_claim_generation, expected_live_assignment_ids, expected_running_run_ids, event_type, purpose, only_when_live = False, extra = None)` | — | End a task's claim, live assignments and running runs under the caller's ownership fence. |
