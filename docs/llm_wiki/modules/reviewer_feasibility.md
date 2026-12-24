# reviewer_feasibility Module

**Path:** `backend/app/services/reviewer_feasibility.py`

## Description

One PM-scoped reviewer check before any work is issued.

A proposed executor and known earlier contributors can disqualify a reviewer
already. The actual submission, publisher evidence and contributor history must
still be checked by the ordinary resolved-task preview and assignment.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `internal_authority`, `require_project` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `TaskRoutingAssessment` |
| `app.schemas.agent_routing` | `ReviewerFeasibility`, `ReviewerFeasibilityRequest`, `TaskRoutingAssessmentResponse` |
| `app.services.agent_routing_policy` | `MIN_ROUTING_ASSESSMENT_CONFIDENCE`, `ROUTING_POLICY_VERSION` |
| `app.services.agent_routing_rollout` | `AgentRoutingRolloutMode`, `AgentRoutingRolloutService` |
| `app.services.agent_routing_service` | `AgentRoutingService` |
| `app.services.agent_service` | `AgentPermissionError`, `require_scope` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupService` |
| `app.services.agent_work_service` | `AgentWorkService` |
| `app.services.operating_teams` | `resolve_project_team` |
| `app.services.quota_coverage` | `coverage_by_actor` |
| `app.services.retained_work` | `retained_work` |
| `app.services.review_provenance` | `different_publisher_required`, `digest`, `prospective_review_history` |
| `app.services.supplier_limit_service` | `SupplierLimitService` |
| `app.services.task_service` | `TaskVersionConflictError` |
| `app.services.team_eligibility` | `project_actors` |
| `dataclasses` | `replace` |
| `sqlalchemy` | `select` |
| `typing` | `TYPE_CHECKING` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/reviewer_feasibility.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/reviewer_feasibility.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (16) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_guidance` | `(codes)` | — | — |
| `_assessment` | *(async)* `(db, task, requested)` | — | — |
| `check_reviewer` | *(async)* `(service: AgentRoutingService, task_id: int, actor: AgentActor, data: ReviewerFeasibilityRequest) -> ReviewerFeasibility` | — | — |
