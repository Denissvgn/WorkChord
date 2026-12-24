# delivery_dependency_service Module

**Path:** `backend/app/services/delivery_dependency_service.py`

## Description

Owns typed task/milestone delivery prerequisites, distinct from local schedule dependencies. Creation checks both endpoint visibility and global cycles across hierarchy, milestone and dependency edges. Readiness requires current attributed acceptance; inaccessible targets expose only a generic blocker. Changes propagate version and evidence invalidation transactionally, while deletion and project changes require explicit link resolution.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AuthorityError`, `internal_authority`, `require_project` |
| `app.commands` | `PlanningConflict`, `atomic_command`, `lock_planning` |
| `app.models.agent` | `AgentRun`, `AgentTaskAssignment`, `TaskEvent`, `AgentActor` |
| `app.models.delivery_dependency` | `DeliveryDependency` |
| `app.models.identity` | `Principal`, `PrincipalProfileLink` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `ProjectMilestone` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.models.task_replacement` | `TaskReplacement` |
| `app.refusal_next_steps` | `AUTHORITY_TEAM_MANAGER` |
| `app.services.accepted_prerequisites` | `awaiting_merge_approval` |
| `app.services.external_link_service` | `current_link_observation`, `current_link_observation` |
| `app.services.github_reconciliation_service` | `GitHubReconciliationService`, `GitHubReconciliationService`, `pull_merge_matches`, `pull_state` |
| `app.services.review_provenance` | `worker_submission_receipt` |
| `app.services.task_brief_service` | `clear_execution_evidence`, `clear_execution_evidence`, `clear_execution_evidence`, `clear_execution_evidence` |
| `app.services.task_context_revision_service` | `record_shared_prerequisite_change` |
| `app.services.task_replacement_service` | `delivering_leaves` |
| `app.services.task_review_projection` | `has_current_acceptance` |
| `app.services.task_service` | `TaskService`, `TaskService`, `TaskService`, `TaskService`, `TaskService` |
| `app.utils.github_links` | `GitHubLinkError`, `parse_github_url`, `normalize_target_branch` |
| `app.utils.not_found` | `NotFoundError` |
| `app.utils.time` | `as_utc` |
| `collections` | `defaultdict`, `deque` |
| `json` | `json` |
| `sqlalchemy` | `or_`, `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/delivery_dependency_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/delivery_dependency_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (33) |
| Outbound | `backend` (23) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 52 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [DeliveryDependencyService](../entities/DeliveryDependencyService.md) | 38 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `reopen_step` | `(target, then = '')` | — | The project manager's repair for a closed prerequisite whose acceptance no longer matches its version. |
