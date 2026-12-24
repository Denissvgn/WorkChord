# iterations Module

**Path:** `backend/app/routers/iterations.py`

## Description

Iteration API router.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `require_project` |
| `app.database` | `get_db` |
| `app.models.delivery_dependency` | `DeliveryDependency` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.query_limits` | `MAX_ITERATION_LIST_ITEMS` |
| `app.schemas.common` | `MessageResponse` |
| `app.schemas.iteration` | `IterationClosure`, `IterationCreate`, `IterationCreatePolicy`, `IterationDateMovePreview`, `IterationDateMoveRequest`, `IterationPlanningReadinessSummary`, `QuotaReview`, `QuotaReviewDecision`, `IterationSeriesCreate`, `IterationSeriesResponse`, `IterationUpdate`, `IterationResponse`, `IterationSummary`, `IterationPage` |
| `app.schemas.supplier_quota` | `IterationModelTargetList`, `IterationModelTargetUpdate` |
| `app.services.delivery_dependency_service` | `DeliveryDependencyService` |
| `app.services.iteration_date_move` | `IterationDateMoveService` |
| `app.services.iteration_service` | `IterationService` |
| `app.services.quota_planning` | `IterationModelTargetService`, `IterationModelTargetService`, `IterationModelTargetService` |
| `app.services.quota_review` | `QuotaReviewService` |
| `app.utils.not_found` | `is_plain_lookup_error` |
| `datetime` | `date` |
| `fastapi` | `APIRouter`, `Depends`, `HTTPException`, `Query`, `status` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Annotated` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/routers/iterations.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/iterations.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (2) |
| Outbound | `backend` (14) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `get_iteration_service` | *(async)* `(db: Annotated[AsyncSession, Depends(get_db, scope='function')]) -> IterationService` | — | Dependency for iteration service. |
| `get_iteration_page` | *(async)* `(service: Annotated[IterationService, Depends(get_iteration_service)], limit: int = Query(default=100, ge=1, le=100), after_id: int = Query(default=0, ge=0), upper_id: int \| None = Query(default=None, ge=0))` | `@router.get('/iterations/page', response_model=IterationPage)` | — |
| `get_iterations` | *(async)* `(service: Annotated[IterationService, Depends(get_iteration_service)], limit: Annotated[int \| None, Query(ge=1, le=MAX_ITERATION_LIST_ITEMS)] = None, cursor_start_date: date \| None = None, cursor_id: int \| None = None)` | `@router.get('/iterations', response_model=list[IterationResponse])` | Get the compatible small list or one explicit stable keyset page. |
| `create_iteration` | *(async)* `(data: IterationCreate, service: Annotated[IterationService, Depends(get_iteration_service)])` | `@router.post('/iterations', response_model=IterationResponse, status_code=status.HTTP_201_CREATED)` | Create a new iteration. |
| `create_iteration_series` | *(async)* `(data: IterationSeriesCreate, service: Annotated[IterationService, Depends(get_iteration_service)])` | `@router.post('/iterations/series', response_model=IterationSeriesResponse, status_code=status.HTTP_201_CREATED)` | Create a back-to-back series of iterations. |
| `get_iteration` | *(async)* `(iteration_id: int, service: Annotated[IterationService, Depends(get_iteration_service)])` | `@router.get('/iterations/{iteration_id}', response_model=IterationResponse)` | Get iteration by ID. |
| `close_iteration` | *(async)* `(iteration_id: int, service: Annotated[IterationService, Depends(get_iteration_service)])` | `@router.post('/iterations/{iteration_id}/close', response_model=IterationClosure)` | Release the remaining capacity of an iteration whose applicable work is terminal. |
| `update_iteration` | *(async)* `(iteration_id: int, data: IterationUpdate, service: Annotated[IterationService, Depends(get_iteration_service)])` | `@router.put('/iterations/{iteration_id}', response_model=IterationResponse)` | Update an iteration. |
| `preview_iteration_date_move` | *(async)* `(iteration_id: int, data: IterationDateMoveRequest, db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.post('/iterations/{iteration_id}/date-move/preview', response_model=IterationDateMovePreview)` | Show each person's shortfall on each date of a proposed period without changing anything. |
| `preview_prerequisite_policy` | *(async)* `(iteration_id: int, data: IterationCreatePolicy, db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.post('/iterations/{iteration_id}/prerequisite-policy/preview')` | Show the effect of a proposed policy without changing tasks or evidence. |
| `delete_iteration` | *(async)* `(iteration_id: int, service: Annotated[IterationService, Depends(get_iteration_service)])` | `@router.delete('/iterations/{iteration_id}', response_model=MessageResponse)` | Delete an iteration. |
| `get_iteration_summary` | *(async)* `(iteration_id: int, service: Annotated[IterationService, Depends(get_iteration_service)])` | `@router.get('/iterations/{iteration_id}/summary', response_model=IterationSummary)` | Get iteration summary with statistics. |
| `get_iteration_planning_readiness` | *(async)* `(iteration_id: int, service: Annotated[IterationService, Depends(get_iteration_service)])` | `@router.get('/iterations/{iteration_id}/planning-readiness', response_model=IterationPlanningReadinessSummary)` | Get the compact aggregate used by persistent planning navigation. |
| `record_quota_review` | *(async)* `(iteration_id: int, data: QuotaReviewDecision, db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.post('/iterations/{iteration_id}/quota-review', response_model=QuotaReview)` | A human operator can allow or hold one unaffected task under weekly drift. |
| `_target_not_found` | `(exc: LookupError)` | — | — |
| `list_iteration_model_targets` | *(async)* `(iteration_id: int, db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.get('/iterations/{iteration_id}/model-targets', response_model=IterationModelTargetList)` | Each supplier model the iteration's quota rows plan with, its target and its planned utilization. |
| `get_iteration_model_target` | *(async)* `(iteration_id: int, catalog_key: str, db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.get('/iterations/{iteration_id}/model-targets/{catalog_key}', response_model=IterationModelTargetList)` | — |
| `set_iteration_model_target` | *(async)* `(iteration_id: int, catalog_key: str, data: IterationModelTargetUpdate, db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.put('/iterations/{iteration_id}/model-targets/{catalog_key}', response_model=IterationModelTargetList)` | Set the model's target (its share of the supplier's projected quota) for this iteration; null clears it. |
