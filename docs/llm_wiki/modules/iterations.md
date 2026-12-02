# iterations Module

**Path:** `backend/app/routers/iterations.py`

## Description

Iteration API router.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `get_db` |
| `app.query_limits` | `MAX_ITERATION_LIST_ITEMS` |
| `app.schemas.common` | `MessageResponse` |
| `app.schemas.iteration` | `IterationClosure`, `IterationCreate`, `IterationDateMovePreview`, `IterationDateMoveRequest`, `IterationPlanningReadinessSummary`, `IterationSeriesCreate`, `IterationSeriesResponse`, `IterationUpdate`, `IterationResponse`, `IterationSummary`, `IterationPage` |
| `app.services.iteration_date_move` | `IterationDateMoveService` |
| `app.services.iteration_service` | `IterationService` |
| `datetime` | `date` |
| `fastapi` | `APIRouter`, `Depends`, `HTTPException`, `Query`, `status` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Annotated` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/database.py"]
    n1["backend/app/main.py"]
    n2["backend/app/query_limits.py"]
    n3["backend/app/routers/__init__.py"]
    n4["backend/app/routers/iterations.py"]
    n5["backend/app/schemas/common.py"]
    n6["backend/app/schemas/iteration.py"]
    n7["backend/app/services/iteration_date_move.py"]
    n8["backend/app/services/iteration_service.py"]
    n1 --> n0
    n1 --> n2
    n1 --> n4
    n3 --> n4
    n4 --> n0
    n4 --> n2
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n7 --> n6
    n7 --> n8
    n8 --> n2
    n8 --> n6
    click n0 "../modules/app_database.md"
    click n1 "../modules/app_main.md"
    click n2 "../modules/query_limits.md"
    click n3 "../modules/routers___init__.md"
    click n4 "../modules/iterations.md"
    click n5 "../modules/schemas_common.md"
    click n6 "../modules/schemas_iteration.md"
    click n7 "../modules/iteration_date_move.md"
    click n8 "../modules/iteration_service.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [app_main](../modules/app_main.md) |
| Inbound | [routers___init__](../modules/routers___init__.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [query_limits](../modules/query_limits.md) |
| Outbound | [schemas_common](../modules/schemas_common.md) |
| Outbound | [schemas_iteration](../modules/schemas_iteration.md) |
| Outbound | [iteration_date_move](../modules/iteration_date_move.md) |
| Outbound | [iteration_service](../modules/iteration_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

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
| `delete_iteration` | *(async)* `(iteration_id: int, service: Annotated[IterationService, Depends(get_iteration_service)])` | `@router.delete('/iterations/{iteration_id}', response_model=MessageResponse)` | Delete an iteration. |
| `get_iteration_summary` | *(async)* `(iteration_id: int, service: Annotated[IterationService, Depends(get_iteration_service)])` | `@router.get('/iterations/{iteration_id}/summary', response_model=IterationSummary)` | Get iteration summary with statistics. |
| `get_iteration_planning_readiness` | *(async)* `(iteration_id: int, service: Annotated[IterationService, Depends(get_iteration_service)])` | `@router.get('/iterations/{iteration_id}/planning-readiness', response_model=IterationPlanningReadinessSummary)` | Get the compact aggregate used by persistent planning navigation. |
