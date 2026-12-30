# task_domain Module

**Path:** `backend/app/routers/task_domain.py`

## Description

Compatible domain commands, canonical briefs and bounded task reads.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `require_project`, `internal_authority`, `require_project`, `require_operator`, `require_project`, `require_project` |
| `app.database` | `get_db` |
| `app.models.identity` | `Principal`, `PrincipalProfileLink`, `ProjectMembership`, `WorkspaceMembership` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskBriefRevision`, `TaskProgressRecord`, `TaskReviewRecord` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.refusal_next_steps` | `ReviewRefused` |
| `app.schemas.delivery_metrics` | `DeliveryMetricsResponse` |
| `app.schemas.delivery_time` | `DeliveryStagesReceipt`, `DeliveryStagesWrite`, `DeliveryTimeResponse`, `IterationDeliveryTimeResponse` |
| `app.schemas.execution_usage` | `ExecutionUsageSummary` |
| `app.schemas.github` | `GitHubReconciliationResponse` |
| `app.schemas.manual_provenance` | `ManualProvenanceResponse`, `ManualProvenanceWrite` |
| `app.schemas.planning_inputs` | `PlanningInputContext`, `MemberPlanningIntent` |
| `app.schemas.task` | `TaskCreate`, `TaskResponse` |
| `app.schemas.task_approval` | `TaskApprovalRecord`, `TaskApprovalsResponse`, `TaskApprovalWrite` |
| `app.schemas.task_brief` | `BriefWrite`, `BriefConvert`, `ClosedAcceptanceWrite`, `OwnerAcceptanceWrite`, `ProgressWrite`, `TaskReviewWrite`, `TaskReviewResponse`, `CurrentTaskReviewResponse` |
| `app.schemas.task_detail` | `TaskDetailResponse`, `TaskReferencePage`, `HumanWorkResponse` |
| `app.schemas.task_domain` | `BacklogRestoreRequest`, `CodedRefusalResponse`, `TaskActionRequest`, `TaskActionsResponse` |
| `app.schemas.task_model_choice` | `ModelTaskPage`, `TaskModelOptions`, `SetTaskModel`, `TaskModelSaved` |
| `app.schemas.task_postponement` | `OwnerDecisionRequest`, `TaskPostponeRequest`, `TaskPostponementResponse`, `TaskReactivateRequest` |
| `app.schemas.task_replacement` | `TaskReplacementCreate`, `TaskReplacementResponse`, `TaskSupersessionCreate` |
| `app.schemas.task_routing` | `RoutingCheck`, `RoutingCheckRequest`, `RoutingConvert`, `RoutingConvertResponse` |
| `app.services` | `merge_approval_service` |
| `app.services.accepted_prerequisites` | `PrerequisitesNotClosed`, `with_acceptance_state` |
| `app.services.backlog_snapshot_service` | `BacklogSnapshotService`, `BacklogSnapshotService` |
| `app.services.delivery_metrics_service` | `DeliveryMetricsService` |
| `app.services.delivery_time_service` | `DeliveryTimeService` |
| `app.services.execution_usage_service` | `ExecutionUsageService` |
| `app.services.github_reconciliation_service` | `GitHubReconciliationService`, `GitHubReconciliationService` |
| `app.services.manual_provenance_service` | `ManualProvenanceService` |
| `app.services.planning_input_context` | `observe_planning_input`, `observe_planning_input` |
| `app.services.release_service` | `ReleaseService` |
| `app.services.task_approval_service` | `TaskApprovalService`, `TaskApprovalService` |
| `app.services.task_brief_service` | `TaskBriefService` |
| `app.services.task_detail_service` | `TaskDetailService` |
| `app.services.task_domain_service` | `TaskDomainService`, `domain_capabilities` |
| `app.services.task_model_choice` | `TaskModelChoiceService` |
| `app.services.task_postponement_service` | `TaskPostponementService`, `TaskPostponementService`, `TaskPostponementService` |
| `app.services.task_reactivation_service` | `ReactivationService` |
| `app.services.task_replacement_service` | `TaskReplacementService`, `TaskReplacementService`, `TaskReplacementService` |
| `app.services.task_review_projection` | `acting_reviewer_contributed`, `current_verdict` |
| `app.services.task_service` | `TaskService`, `TaskVersionConflictError` |
| `app.services.work_metrics` | `METRIC_MATCHES`, `aggregate_metrics` |
| `app.utils.not_found` | `NotFoundError` |
| `decimal` | `Decimal` |
| `fastapi` | `APIRouter`, `Depends`, `HTTPException`, `Query` |
| `pydantic` | `BaseModel`, `WithJsonSchema` |
| `sqlalchemy` | `select`, `or_` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Annotated`, `Any`, `Literal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/routers/task_domain.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/routers_task_domain.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (10) |
| Outbound | `backend` (45) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 0 |

> All 55 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [DB](../entities/routers_task_domain_DB.md) | Type alias | 31 | `Annotated[AsyncSession, Depends(get_db, scope='function')]` | — |
| [_ValidationErrorBody](../entities/ValidationErrorBody.md) | Type alias | 59 | `Annotated[dict[str, Any], WithJsonSchema({'$ref': '#/components/schemas/HTTPValidationError'})]` | — |
| [MetricMatchItem](../entities/MetricMatchItem.md) | Pydantic model | 151 | `BaseModel` | — |
| [MetricMatchPage](../entities/routers_task_domain_MetricMatchPage.md) | Pydantic model | 160 | `BaseModel` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `planning_input_context` | *(async)* `(kind: Literal['calendar', 'project', 'iteration', 'profile', 'member', 'vacation'], resource_id: int, db: DB, creating_member: bool = False)` | `@router.get('/tasks/planning-inputs/{kind}/{resource_id}/context', response_model=PlanningInputContext)` | — |
| `member_planning_context` | *(async)* `(resource_id: int, data: MemberPlanningIntent, db: DB, creating_member: bool = False)` | `@router.post('/tasks/planning-inputs/member/{resource_id}/context', response_model=PlanningInputContext)` | — |
| `domain_result` | *(async)* `(awaitable)` | — | — |
| `delivery_metrics` | *(async)* `(db: DB, project_id: int \| None = Query(default=None, ge=1), iteration_id: int \| None = Query(default=None, ge=1), lookback_days: int = Query(default=30, ge=1, le=366), backlog: bool = Query(default=False, description="Only this project's work with no iteration, using scope at observation for history."), all_projects: bool = Query(default=False, description='Aggregate all accessible projects; omit project_id, iteration_id and backlog filters.'), all_projects_backlog: bool = Query(default=False, description='With all_projects, include only work with no iteration; history uses recorded scope.'))` | `@router.get('/tasks/delivery-metrics', response_model=DeliveryMetricsResponse)` | — |
| `task_delivery_time` | *(async)* `(task_id: int, db: DB)` | `@router.get('/tasks/{task_id}/delivery-time', response_model=DeliveryTimeResponse)` | The elapsed time of one delivery by stage and wait, and what its history lacks. |
| `record_delivery_stages` | *(async)* `(task_id: int, data: DeliveryStagesWrite, db: DB)` | `@router.post('/tasks/{task_id}/delivery-stages', response_model=DeliveryStagesReceipt)` | Report local qualification, waits with evidence or checks outside GitHub, or void reported entries. |
| `iteration_delivery_time` | *(async)* `(iteration_id: int, db: DB)` | `@router.get('/iterations/{iteration_id}/delivery-time', response_model=IterationDeliveryTimeResponse)` | Elapsed delivery times of the tasks in an iteration now: both spans, stages and the largest waits, with sample sizes. |
| `execution_usage_summary` | *(async)* `(db: DB, project_id: int \| None = Query(default=None, ge=1), iteration_id: int \| None = Query(default=None, ge=1), lookback_days: int = Query(default=30, ge=1, le=366), budget_amount: Decimal \| None = Query(default=None, ge=0, max_digits=18, decimal_places=6), budget_currency: str \| None = Query(default=None, pattern='^[A-Z]{3}$'), backlog: bool = Query(default=False, description="Only this project's work with no iteration, using recorded scope for history."), all_projects: bool = Query(default=False, description='Aggregate all accessible projects; omit project_id, iteration_id and backlog filters.'), all_projects_backlog: bool = Query(default=False, description='With all_projects, include only work with no iteration; history uses recorded scope.'))` | `@router.get('/tasks/execution-usage', response_model=ExecutionUsageSummary)` | — |
| `metric_matches` | *(async)* `(db: DB, metric: str = Query(max_length=40), project_id: int \| None = Query(default=None, ge=1), iteration_id: int \| None = Query(default=None, ge=1), release_id: int \| None = Query(default=None, ge=1), limit: int = Query(default=200, ge=1, le=500), after_id: int \| None = Query(default=None, ge=0))` | `@router.get('/tasks/metric-matches', response_model=MetricMatchPage, response_model_exclude_unset=True)` | The tasks behind one work-metric count, chosen by the predicate that counts them. |
| `lookup_tasks` | *(async)* `(db: DB, project_id: int \| None = None, iteration_id: int \| None = None, q: str \| None = Query(default=None, max_length=200), backlog_only: bool = False, limit: int = Query(default=50, ge=1, le=100), after_id: int = Query(default=0, ge=0), task_status: str \| None = None, parent_id: int \| None = Query(default=None, ge=1), roots_only: bool = False, leaf_only: bool = Query(default=False, description='Only tasks that are not a parent or summary of other tasks.'))` | `@router.get('/tasks/lookup', response_model=TaskReferencePage)` | — |
| `task_capabilities` | *(async)* `(db: DB)` | `@router.get('/tasks/capabilities')` | — |
| `human_my_work` | *(async)* `(db: DB, limit: int = Query(default=50, ge=1, le=100), after_id: int = Query(default=0, ge=0), project_id: int \| None = Query(default=None, ge=1), iteration_id: int \| None = Query(default=None, ge=1), backlog_only: bool = False)` | `@router.get('/tasks/my-work', response_model=HumanWorkResponse)` | — |
| `task_owner_options` | *(async)* `(db: DB, project_id: int \| None = None, after_id: int = Query(default=0, ge=0), limit: int = Query(default=100, ge=1, le=100))` | `@router.get('/tasks/owner-options')` | — |
| `task_migration_diagnostics` | *(async)* `(db: DB, after_id: int = Query(default=0, ge=0), limit: int = Query(default=50, ge=1, le=100))` | `@router.get('/tasks/migration-diagnostics')` | — |
| `task_review_queue` | *(async)* `(db: DB, limit: int = Query(default=50, ge=1, le=100), after_id: int = Query(default=0, ge=0), project_id: int \| None = Query(default=None, ge=1), iteration_id: int \| None = Query(default=None, ge=1), backlog_only: bool = False)` | `@router.get('/tasks/review-queue', response_model=TaskReferencePage)` | — |
| `task_detail` | *(async)* `(task_id: int, db: DB, limit: int = Query(default=50, ge=1, le=100), children_after_id: int = Query(default=0, ge=0), dependencies_after_id: int = Query(default=0, ge=0))` | `@router.get('/tasks/{task_id}/detail', response_model=TaskDetailResponse)` | — |
| `create_backlog_task` | *(async)* `(project_id: int, data: TaskCreate, db: DB)` | `@router.post('/projects/{project_id}/backlog', response_model=TaskResponse, status_code=201)`, `@with_acceptance_state` | — |
| `task_actions` | *(async)* `(task_id: int, db: DB)` | `@router.get('/tasks/{task_id}/actions', response_model=TaskActionsResponse)` | — |
| `task_command` | *(async)* `(task_id: int, data: TaskActionRequest, db: DB)` | `@router.post('/tasks/{task_id}/commands', response_model=TaskResponse)`, `@with_acceptance_state` | — |
| `write_task_brief` | *(async)* `(task_id: int, data: BriefWrite, db: DB)` | `@router.put('/tasks/{task_id}/brief', response_model=TaskResponse)`, `@with_acceptance_state` | — |
| `convert_task_brief` | *(async)* `(task_id: int, data: BriefConvert, db: DB)` | `@router.post('/tasks/{task_id}/brief/convert')` | — |
| `tasks_needing_model` | *(async)* `(db: DB, after_id: int = Query(0, ge=0), project_id: int \| None = Query(None, ge=1))` | `@router.get('/tasks/routing/unassigned', response_model=ModelTaskPage)` | — |
| `task_model_options` | *(async)* `(task_id: int, db: DB, after_binding_id: int = Query(0, ge=0))` | `@router.get('/tasks/{task_id}/model-choice', response_model=TaskModelOptions)` | — |
| `choose_task_model` | *(async)* `(task_id: int, data: SetTaskModel, db: DB)` | `@router.post('/tasks/{task_id}/model-choice', response_model=TaskModelSaved)` | Fill an empty planning choice without dispatching the task. |
| `check_task_routing` | *(async)* `(task_id: int, db: DB, assignee_id: int \| None = Query(default=None, ge=1, description='A proposed assignee row; the current assignee when omitted.'))` | `@router.get('/tasks/{task_id}/routing/check', response_model=RoutingCheck)` | Check the brief's structured routing against an assignee and the project's review policy. |
| `check_proposed_task_routing` | *(async)* `(task_id: int, data: RoutingCheckRequest, db: DB)` | `@router.post('/tasks/{task_id}/routing/check', response_model=RoutingCheck)` | Check a proposed routing together with a proposed assignee. Nothing is written and the task version stays. |
| `convert_task_routing` | *(async)* `(task_id: int, data: RoutingConvert, db: DB)` | `@router.post('/tasks/{task_id}/routing/convert', response_model=RoutingConvertResponse)` | Preview or apply moving routing named in the brief's text into its structured routing. |
| `record_task_progress` | *(async)* `(task_id: int, data: ProgressWrite, db: DB)` | `@router.post('/tasks/{task_id}/progress', response_model=TaskResponse)`, `@with_acceptance_state` | — |
| `review_task` | *(async)* `(task_id: int, data: TaskReviewWrite, db: DB)` | `@router.post('/tasks/{task_id}/review', response_model=TaskResponse, responses=REVIEW_REFUSAL_RESPONSES)`, `@with_acceptance_state` | Accept or reject resolved work. |
| `owner_accept_task` | *(async)* `(task_id: int, data: OwnerAcceptanceWrite, db: DB)` | `@router.post('/tasks/{task_id}/owner-acceptance', response_model=TaskResponse, responses=REVIEW_REFUSAL_RESPONSES)`, `@with_acceptance_state` | Accept resolved work as a signed-in workspace owner or operator, with a reason. |
| `record_closed_acceptance` | *(async)* `(task_id: int, data: ClosedAcceptanceWrite, db: DB)` | `@router.post('/tasks/{task_id}/acceptance', response_model=TaskResponse, responses=REVIEW_REFUSAL_RESPONSES)`, `@with_acceptance_state` | Record the acceptance that was given for closed work whose acceptance is unknown. |
| `task_reviews` | *(async)* `(task_id: int, db: DB, limit: int = Query(default=50, ge=1, le=100), after_id: int = Query(default=0, ge=0))` | `@router.get('/tasks/{task_id}/reviews', response_model=list[TaskReviewResponse])` | — |
| `current_task_review` | *(async)* `(task_id: int, db: DB)` | `@router.get('/tasks/{task_id}/reviews/current', response_model=CurrentTaskReviewResponse)` | — |
| `brief_history_page` | *(async)* `(db, task_id, model, after_id, limit)` | — | — |
| `task_brief_history` | *(async)* `(task_id: int, db: DB, limit: int = Query(default=10, ge=1, le=20), after_id: int = Query(default=0, ge=0))` | `@router.get('/tasks/{task_id}/brief/history')` | — |
| `task_progress_history` | *(async)* `(task_id: int, db: DB, limit: int = Query(default=10, ge=1, le=20), after_id: int = Query(default=0, ge=0))` | `@router.get('/tasks/{task_id}/progress/history')` | — |
| `backlog_snapshots` | *(async)* `(project_id: int, db: DB)` | `@router.get('/projects/{project_id}/backlog/snapshots')` | — |
| `restore_backlog` | *(async)* `(project_id: int, snapshot_id: int, data: BacklogRestoreRequest, db: DB)` | `@router.post('/projects/{project_id}/backlog/snapshots/{snapshot_id}/restore', response_model=list[TaskResponse])`, `@with_acceptance_state` | — |
| `task_replacement` | *(async)* `(task_id: int, db: DB)` | `@router.get('/tasks/{task_id}/replacement', response_model=TaskReplacementResponse)` | Read the replacement or supersession disposition this task takes part in, as original, replacement or successor. |
| `task_github_reconciliation` | *(async)* `(task_id: int, db: DB)` | `@router.get('/tasks/{task_id}/github-reconciliation', response_model=GitHubReconciliationResponse)` | Compare the commits a task submitted with its linked pull requests as last observed. |
| `task_github_catch_up` | *(async)* `(task_id: int, db: DB)` | `@router.post('/tasks/{task_id}/github-reconciliation/catch-up', response_model=GitHubReconciliationResponse)` | Read this task's own pull requests from GitHub for events a webhook never delivered. |
| `record_manual_provenance` | *(async)* `(task_id: int, data: ManualProvenanceWrite, db: DB)` | `@router.post('/tasks/{task_id}/manual-provenance', response_model=ManualProvenanceResponse, status_code=201)` | Record who executed resolved work delivered outside recorded runs, and its exact candidate. |
| `task_approvals` | *(async)* `(task_id: int, db: DB)` | `@router.get('/tasks/{task_id}/approvals', response_model=TaskApprovalsResponse)` | Read the owner's approvals recorded on this task, newest first, and whether its brief makes one a start gate. |
| `record_task_approval` | *(async)* `(task_id: int, data: TaskApprovalWrite, db: DB)` | `@router.post('/tasks/{task_id}/approvals', response_model=TaskApprovalRecord, status_code=201)` | Record the owner's approval of this task, on the owner's instruction. |
| `record_task_replacement` | *(async)* `(task_id: int, data: TaskReplacementCreate, db: DB)` | `@router.post('/tasks/{task_id}/replacement', response_model=TaskReplacementResponse, status_code=201)` | Replace this unaccepted task with a fresh one; only the project's PM or an operator may decide. |
| `record_task_supersession` | *(async)* `(task_id: int, data: TaskSupersessionCreate, db: DB)` | `@router.post('/tasks/{task_id}/supersession', response_model=TaskReplacementResponse, status_code=201)` | Record that a closed or accepted task already delivered this task's work; neither task is reopened. |
| `task_postponement` | *(async)* `(task_id: int, db: DB)` | `@router.get('/tasks/{task_id}/postponement', response_model=TaskPostponementResponse)` | Read the task's open postponement, or its most recent one, with its reactivation requirements. |
| `postpone_task` | *(async)* `(task_id: int, data: TaskPostponeRequest, db: DB)` | `@router.post('/tasks/{task_id}/postpone', response_model=TaskPostponementResponse)` | Stop planned, active or resolved work without canceling it, with a reason and reactivation requirements. |
| `reactivate_task` | *(async)* `(task_id: int, data: TaskReactivateRequest, db: DB)` | `@router.post('/tasks/{task_id}/reactivate', response_model=TaskPostponementResponse)` | Return postponed work to planned, or to resolved if it was postponed after resolution. |
| `record_owner_decision` | *(async)* `(task_id: int, requirement_id: int, data: OwnerDecisionRequest, db: DB)` | `@router.post('/tasks/{task_id}/postponement/requirements/{requirement_id}/decision', response_model=TaskPostponementResponse)` | Record the owner's decision for an owner_decision requirement of the task's open postponement. |
