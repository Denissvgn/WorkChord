"""Iteration API router."""
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.utils.not_found import is_plain_lookup_error
from app.database import get_db
from app.schemas.iteration import (
    IterationClosure,
    IterationCreate,
    IterationCreatePolicy,
    IterationDateMovePreview,
    IterationDateMoveRequest,
    IterationPlanningReadinessSummary,
    QuotaReview,
    QuotaReviewDecision,
    IterationSeriesCreate,
    IterationSeriesResponse,
    IterationUpdate,
    IterationResponse,
    IterationSummary,
    IterationPage,
)
from app.schemas.common import MessageResponse
from app.schemas.supplier_quota import IterationModelTargetList, IterationModelTargetUpdate
from app.query_limits import MAX_ITERATION_LIST_ITEMS
from app.services.iteration_service import IterationService

router = APIRouter()


async def get_iteration_service(db: Annotated[AsyncSession, Depends(get_db, scope="function")]) -> IterationService:
    """Dependency for iteration service."""
    return IterationService(db)


@router.get("/iterations/page", response_model=IterationPage)
async def get_iteration_page(service: Annotated[IterationService, Depends(get_iteration_service)],
    limit: int = Query(default=100, ge=1, le=100), after_id: int = Query(default=0, ge=0), upper_id: int | None = Query(default=None, ge=0)):
    page = await service.id_page(limit=limit, after_id=after_id, upper_id=upper_id)
    page["items"] = [service.to_response(item) for item in page["items"]]
    return page


@router.get("/iterations", response_model=list[IterationResponse])
async def get_iterations(
    service: Annotated[IterationService, Depends(get_iteration_service)],
    limit: Annotated[
        int | None,
        Query(ge=1, le=MAX_ITERATION_LIST_ITEMS),
    ] = None,
    cursor_start_date: date | None = None,
    cursor_id: int | None = None,
):
    """Get the compatible small list or one explicit stable keyset page."""
    try:
        if limit is None:
            if cursor_start_date is not None or cursor_id is not None:
                raise ValueError("an iteration cursor requires an explicit limit")
            iterations = await service.get_all()
        else:
            iterations = await service.get_page(
                limit=limit,
                cursor_start_date=cursor_start_date,
                cursor_id=cursor_id,
            )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    return [service.to_response(iteration) for iteration in iterations]


@router.post(
    "/iterations",
    response_model=IterationResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_iteration(
    data: IterationCreate,
    service: Annotated[IterationService, Depends(get_iteration_service)]
):
    """Create a new iteration."""
    try:
        iteration = await service.create(data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    return service.to_response(iteration)


@router.post(
    "/iterations/series",
    response_model=IterationSeriesResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_iteration_series(
    data: IterationSeriesCreate,
    service: Annotated[IterationService, Depends(get_iteration_service)]
):
    """Create a back-to-back series of iterations."""
    try:
        iterations = await service.create_series(data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    return IterationSeriesResponse(
        iterations=[service.to_response(iteration) for iteration in iterations]
    )


@router.get("/iterations/{iteration_id}", response_model=IterationResponse)
async def get_iteration(
    iteration_id: int,
    service: Annotated[IterationService, Depends(get_iteration_service)]
):
    """Get iteration by ID."""
    iteration = await service.get_by_id(iteration_id)
    if not iteration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Iteration with id {iteration_id} not found"
        )
    return service.to_response(iteration)


@router.post("/iterations/{iteration_id}/close", response_model=IterationClosure)
async def close_iteration(iteration_id: int, service: Annotated[IterationService, Depends(get_iteration_service)]):
    """Release the remaining capacity of an iteration whose applicable work is terminal."""
    return await service.close(iteration_id)


@router.put("/iterations/{iteration_id}", response_model=IterationResponse)
async def update_iteration(
    iteration_id: int,
    data: IterationUpdate,
    service: Annotated[IterationService, Depends(get_iteration_service)]
):
    """Update an iteration."""
    try:
        iteration = await service.update(iteration_id, data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    if not iteration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Iteration with id {iteration_id} not found"
        )
    return service.to_response(iteration)


@router.post("/iterations/{iteration_id}/date-move/preview", response_model=IterationDateMovePreview)
async def preview_iteration_date_move(
    iteration_id: int,
    data: IterationDateMoveRequest,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Show each person's shortfall on each date of a proposed period without changing anything.

    Apply with the iteration update, sending the same fields and the returned expected_revisions.
    """
    from app.services.iteration_date_move import IterationDateMoveService
    try:
        return await IterationDateMoveService(db).preview(iteration_id, data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/iterations/{iteration_id}/prerequisite-policy/preview")
async def preview_prerequisite_policy(
    iteration_id: int,
    data: IterationCreatePolicy,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Show the effect of a proposed policy without changing tasks or evidence."""
    from sqlalchemy import select
    from app.authority import require_project
    from app.models.task import Task, TaskDependency
    from app.models.delivery_dependency import DeliveryDependency
    from app.services.delivery_dependency_service import DeliveryDependencyService

    iteration = await IterationService(db).get_by_id(iteration_id)
    if iteration is None:
        raise HTTPException(status_code=404, detail="Iteration not found")
    require_project(db, iteration.project_id, "read")
    task_ids = (await db.scalars(select(Task.id).where(Task.iteration_id == iteration_id,
        (Task.id.in_(select(TaskDependency.task_id)) | Task.id.in_(select(DeliveryDependency.task_id))))
        .order_by(Task.id))).all()
    service = DeliveryDependencyService(db)
    return {"iteration_id": iteration_id, "revision": iteration.revision, "applied": False,
            "tasks": [{"task_id": task_id, "prerequisites": await service.projection(task_id, proposed_policy=data)}
                      for task_id in task_ids]}


@router.delete("/iterations/{iteration_id}", response_model=MessageResponse)
async def delete_iteration(
    iteration_id: int,
    service: Annotated[IterationService, Depends(get_iteration_service)]
):
    """Delete an iteration."""
    deleted = await service.delete(iteration_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Iteration with id {iteration_id} not found"
        )
    return MessageResponse(message=f"Iteration {iteration_id} deleted", success=True)


@router.get("/iterations/{iteration_id}/summary", response_model=IterationSummary)
async def get_iteration_summary(
    iteration_id: int,
    service: Annotated[IterationService, Depends(get_iteration_service)]
):
    """Get iteration summary with statistics."""
    summary = await service.get_summary(iteration_id)
    if not summary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Iteration with id {iteration_id} not found"
        )
    return summary


@router.get(
    "/iterations/{iteration_id}/planning-readiness",
    response_model=IterationPlanningReadinessSummary,
)
async def get_iteration_planning_readiness(
    iteration_id: int,
    service: Annotated[IterationService, Depends(get_iteration_service)],
):
    """Get the compact aggregate used by persistent planning navigation."""
    summary = await service.get_planning_readiness_summary(iteration_id)
    if not summary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Iteration with id {iteration_id} not found",
        )
    return summary


@router.post("/iterations/{iteration_id}/quota-review", response_model=QuotaReview)
async def record_quota_review(
    iteration_id: int, data: QuotaReviewDecision,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """A human operator can allow or hold one unaffected task under weekly drift."""
    from app.services.quota_review import QuotaReviewService
    return await QuotaReviewService(db).record(iteration_id, data)


def _target_not_found(exc: LookupError):
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                         detail={"code": "model_target_not_found", "message": str(exc)})


@router.get("/iterations/{iteration_id}/model-targets", response_model=IterationModelTargetList)
async def list_iteration_model_targets(iteration_id: int, db: Annotated[AsyncSession, Depends(get_db, scope="function")]):
    """Each supplier model the iteration's quota rows plan with, its target and its planned utilization."""
    from app.services.quota_planning import IterationModelTargetService
    try:
        return await IterationModelTargetService(db).list(iteration_id)
    except LookupError as exc:
        if not is_plain_lookup_error(exc):
            raise
        raise _target_not_found(exc)


@router.get("/iterations/{iteration_id}/model-targets/{catalog_key}", response_model=IterationModelTargetList)
async def get_iteration_model_target(iteration_id: int, catalog_key: str,
                                     db: Annotated[AsyncSession, Depends(get_db, scope="function")]):
    from app.services.quota_planning import IterationModelTargetService
    try:
        return await IterationModelTargetService(db).list(iteration_id, catalog_key=catalog_key)
    except LookupError as exc:
        if not is_plain_lookup_error(exc):
            raise
        raise _target_not_found(exc)


@router.put("/iterations/{iteration_id}/model-targets/{catalog_key}", response_model=IterationModelTargetList)
async def set_iteration_model_target(iteration_id: int, catalog_key: str, data: IterationModelTargetUpdate,
                                     db: Annotated[AsyncSession, Depends(get_db, scope="function")]):
    """Set the model's target (its share of the supplier's projected quota) for this iteration; null clears it.

    The change applies on the next schedule preview or run; committed dates stay as they are.
    """
    from app.services.quota_planning import IterationModelTargetService
    try:
        return await IterationModelTargetService(db).set(iteration_id, catalog_key, data)
    except LookupError as exc:
        if not is_plain_lookup_error(exc):
            raise
        raise _target_not_found(exc)
