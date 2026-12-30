"""Compatible domain commands, canonical briefs and bounded task reads."""

from typing import Annotated, Any
from typing import Literal

from pydantic import BaseModel, WithJsonSchema

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.utils.not_found import NotFoundError
from app.database import get_db
from app.models.task_brief import TaskBriefRevision, TaskProgressRecord, TaskReviewRecord
from app.models.task import Task
from app.schemas.manual_provenance import ManualProvenanceResponse, ManualProvenanceWrite
from app.schemas.task import TaskCreate, TaskResponse
from app.schemas.task_brief import BriefWrite, BriefConvert, ClosedAcceptanceWrite, OwnerAcceptanceWrite, ProgressWrite, TaskReviewWrite, TaskReviewResponse, CurrentTaskReviewResponse
from app.schemas.task_model_choice import ModelTaskPage, TaskModelOptions, SetTaskModel, TaskModelSaved
from app.services.task_model_choice import TaskModelChoiceService
from app.schemas.task_routing import RoutingCheck, RoutingCheckRequest, RoutingConvert, RoutingConvertResponse
from app.schemas.task_domain import BacklogRestoreRequest, CodedRefusalResponse, TaskActionRequest, TaskActionsResponse
from app.schemas.task_detail import TaskDetailResponse, TaskReferencePage, HumanWorkResponse
from app.services.manual_provenance_service import ManualProvenanceService
from app.services.task_service import TaskService, TaskVersionConflictError
from app.services.task_domain_service import TaskDomainService
from app.services.task_brief_service import TaskBriefService
from app.services.task_detail_service import TaskDetailService

router = APIRouter()
DB = Annotated[AsyncSession, Depends(get_db, scope="function")]


from app.schemas.planning_inputs import PlanningInputContext, MemberPlanningIntent


@router.get("/tasks/planning-inputs/{kind}/{resource_id}/context", response_model=PlanningInputContext)
async def planning_input_context(kind: Literal["calendar", "project", "iteration", "profile", "member", "vacation"],
    resource_id: int, db: DB, creating_member: bool = False):
    if resource_id < 1 or creating_member and kind != "member":
        raise HTTPException(422, detail="Use a positive planning resource identity and a supported member-create context.")
    from app.services.planning_input_context import observe_planning_input
    return await domain_result(observe_planning_input(db, kind, resource_id, creating_member=creating_member))


@router.post('/tasks/planning-inputs/member/{resource_id}/context', response_model=PlanningInputContext)
async def member_planning_context(resource_id: int, data: MemberPlanningIntent, db: DB, creating_member: bool = False):
    if resource_id < 1:
        raise HTTPException(422, detail='Use a positive planning resource identity.')
    from app.services.planning_input_context import observe_planning_input
    return await domain_result(observe_planning_input(db, 'member', resource_id, creating_member=creating_member,
        intent=data.model_dump(exclude_unset=True)))


from app.refusal_next_steps import ReviewRefused
from app.services.accepted_prerequisites import PrerequisitesNotClosed, with_acceptance_state

# The framework's own validation-error body, referenced so that a 422 can name it beside a coded refusal.
_ValidationErrorBody = Annotated[dict[str, Any], WithJsonSchema({"$ref": "#/components/schemas/HTTPValidationError"})]
# What domain_result answers for a refused review or acceptance: 409 for a stale version or an open
# prerequisite, 422 for a coded refusal or a request that does not validate.
REVIEW_REFUSAL_RESPONSES: dict[int | str, dict[str, Any]] = {
    409: {"description": "The task changed since it was read, or a prerequisite is not closed."},
    422: {"model": CodedRefusalResponse | _ValidationErrorBody,
          "description": "Refused with a code and its next step, or the request does not validate."},
}


async def domain_result(awaitable):
    try:
        result = await awaitable
    except TaskVersionConflictError as exc:
        raise HTTPException(409, detail=exc.detail()) from exc
    except PrerequisitesNotClosed as exc:
        raise HTTPException(409, detail=exc.detail()) from exc
    except ReviewRefused as exc:
        # The same status as every other refused value, with the cause's code and next step in the detail.
        raise HTTPException(422, detail=exc.detail()) from exc
    except NotFoundError as exc:
        # A typed not-found error keeps the status of the value error it replaces.
        raise HTTPException(422, detail=[{"type": "value_error", "loc": ["body"], "msg": str(exc)}]) from exc
    except LookupError as exc:
        raise HTTPException(404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(422, detail=[{"type": "value_error", "loc": ["body"], "msg": str(exc)}]) from exc
    if result is None:
        raise HTTPException(404, detail="Task not found or inaccessible")
    return result


from app.schemas.delivery_metrics import DeliveryMetricsResponse
from app.services.delivery_metrics_service import DeliveryMetricsService
from app.schemas.delivery_time import (
    DeliveryStagesReceipt, DeliveryStagesWrite, DeliveryTimeResponse, IterationDeliveryTimeResponse,
)
from app.services.delivery_time_service import DeliveryTimeService
from decimal import Decimal
from app.schemas.execution_usage import ExecutionUsageSummary
from app.services.execution_usage_service import ExecutionUsageService


@router.get("/tasks/delivery-metrics", response_model=DeliveryMetricsResponse)
async def delivery_metrics(db: DB, project_id: int | None = Query(default=None, ge=1),
    iteration_id: int | None = Query(default=None, ge=1), lookback_days: int = Query(default=30, ge=1, le=366),
    backlog: bool = Query(default=False, description="Only this project's work with no iteration, using scope at observation for history."),
    all_projects: bool = Query(default=False, description="Aggregate all accessible projects; omit project_id, iteration_id and backlog filters."),
    all_projects_backlog: bool = Query(default=False, description="With all_projects, include only work with no iteration; history uses recorded scope.")):
    return await domain_result(DeliveryMetricsService(db).report(project_id=project_id, iteration_id=iteration_id,
        lookback_days=lookback_days, backlog=backlog, all_projects=all_projects, all_projects_backlog=all_projects_backlog))


@router.get("/tasks/{task_id}/delivery-time", response_model=DeliveryTimeResponse)
async def task_delivery_time(task_id: int, db: DB):
    """The elapsed time of one delivery by stage and wait, and what its history lacks.

    Overlapping work counts once in elapsed time and in full in job time. Unknown time stays unknown.
    The read uses stored facts and never calls GitHub.
    """
    return await domain_result(DeliveryTimeService(db).for_task(task_id))


@router.post("/tasks/{task_id}/delivery-stages", response_model=DeliveryStagesReceipt)
async def record_delivery_stages(task_id: int, data: DeliveryStagesWrite, db: DB):
    """Report local qualification, waits with evidence or checks outside GitHub, or void reported entries.

    Repeating a report changes nothing. The task, its version, status and plan stay as they are.
    An agent reports on tasks it has or had an assignment on; voiding needs edit access.
    """
    return await domain_result(DeliveryTimeService(db).record(task_id, data))


@router.get("/iterations/{iteration_id}/delivery-time", response_model=IterationDeliveryTimeResponse)
async def iteration_delivery_time(iteration_id: int, db: DB):
    """Elapsed delivery times of the tasks in an iteration now: both spans, stages and the largest waits, with sample sizes."""
    return await domain_result(DeliveryTimeService(db).for_iteration(iteration_id))


@router.get("/tasks/execution-usage", response_model=ExecutionUsageSummary)
async def execution_usage_summary(db: DB, project_id: int | None = Query(default=None, ge=1),
    iteration_id: int | None = Query(default=None, ge=1), lookback_days: int = Query(default=30, ge=1, le=366),
    budget_amount: Decimal | None = Query(default=None, ge=0, max_digits=18, decimal_places=6),
    budget_currency: str | None = Query(default=None, pattern=r"^[A-Z]{3}$"),
    backlog: bool = Query(default=False, description="Only this project's work with no iteration, using recorded scope for history."),
    all_projects: bool = Query(default=False, description="Aggregate all accessible projects; omit project_id, iteration_id and backlog filters."),
    all_projects_backlog: bool = Query(default=False, description="With all_projects, include only work with no iteration; history uses recorded scope.")):
    return await domain_result(ExecutionUsageService(db).summary(project_id=project_id, iteration_id=iteration_id,
        lookback_days=lookback_days, budget_amount=budget_amount, budget_currency=budget_currency,
        backlog=backlog, all_projects=all_projects, all_projects_backlog=all_projects_backlog))


class MetricMatchItem(BaseModel):
    id: int
    title: str
    status: str
    displayed_state: str | None = None
    project_name: str | None
    iteration_name: str | None


class MetricMatchPage(BaseModel):
    metric: str
    items: list[MetricMatchItem]
    has_more: bool
    next_after_id: int | None = None


@router.get("/tasks/metric-matches", response_model=MetricMatchPage, response_model_exclude_unset=True)
async def metric_matches(db: DB, metric: str = Query(max_length=40), project_id: int | None = Query(default=None, ge=1),
                         iteration_id: int | None = Query(default=None, ge=1), release_id: int | None = Query(default=None, ge=1),
                         limit: int = Query(default=200, ge=1, le=500), after_id: int | None = Query(default=None, ge=0)):
    """The tasks behind one work-metric count, chosen by the predicate that counts them."""
    from app.authority import require_project
    from app.models.project import Project
    from app.services.work_metrics import METRIC_MATCHES, aggregate_metrics
    if metric not in METRIC_MATCHES:
        raise HTTPException(422, detail=[{"type": "value_error", "loc": ["query", "metric"], "msg": "Unknown work metric"}])
    if sum(value is not None for value in (project_id, iteration_id, release_id)) != 1:
        raise HTTPException(422, detail=[{"type": "value_error", "loc": ["query"], "msg": "Choose one project, iteration or release"}])
    task_ids, zone_map = None, None
    if release_id is not None:
        from app.services.release_service import ReleaseService
        releases = ReleaseService(db)
        release = await releases.get_by_id(release_id)
        if release is None:
            raise HTTPException(404, detail="Release not found")
        project_id = release.project_id
        task_ids, _ = await releases.metric_task_ids(release)
        require_project(db, project_id)
        return await aggregate_metrics(db, project_id=project_id, task_ids=task_ids, release_scope=True, matching=metric, limit=limit, after_id=after_id)
    if project_id is not None:
        require_project(db, project_id)
        project = await db.get(Project, project_id)
        if project is None:
            raise HTTPException(404, detail="Project not found")
        zone_map = {project.id: project.timezone}
    # The same scope and time zones as the summary that shows the count.
    return await aggregate_metrics(db, project_id=project_id, iteration_id=iteration_id, zone_map=zone_map, matching=metric, limit=limit, after_id=after_id)


@router.get("/tasks/lookup", response_model=TaskReferencePage)
async def lookup_tasks(db: DB, project_id: int | None = None, iteration_id: int | None = None, q: str | None = Query(default=None, max_length=200), backlog_only: bool = False,
                       limit: int = Query(default=50, ge=1, le=100), after_id: int = Query(default=0, ge=0),
                       task_status: str | None = None, parent_id: int | None = Query(default=None, ge=1), roots_only: bool = False,
                       leaf_only: bool = Query(default=False, description="Only tasks that are not a parent or summary of other tasks.")):
    return await domain_result(TaskDetailService(db).lookup(project_id=project_id, iteration_id=iteration_id, query=q, backlog_only=backlog_only, limit=limit, after_id=after_id,
        status=task_status, parent_id=parent_id, roots_only=roots_only, leaf_only=leaf_only))


@router.get("/tasks/capabilities")
async def task_capabilities(db: DB):
    from app.services.task_domain_service import domain_capabilities
    return await domain_capabilities(db)


@router.get("/tasks/my-work", response_model=HumanWorkResponse)
async def human_my_work(db: DB, limit: int = Query(default=50, ge=1, le=100), after_id: int = Query(default=0, ge=0),
                       project_id: int | None = Query(default=None, ge=1), iteration_id: int | None = Query(default=None, ge=1), backlog_only: bool = False):
    try:
        return await TaskDetailService(db).my_work(limit=limit, after_id=after_id, project_id=project_id,
            iteration_id=iteration_id, backlog_only=backlog_only)
    except ValueError as exc:
        raise HTTPException(422, detail=[{"type": "value_error", "loc": ["query"], "msg": str(exc)}]) from exc


@router.get("/tasks/owner-options")
async def task_owner_options(db: DB, project_id: int | None = None, after_id: int = Query(default=0, ge=0), limit: int = Query(default=100, ge=1, le=100)):
    from sqlalchemy import or_
    from app.authority import internal_authority, require_project
    from app.models.identity import Principal, PrincipalProfileLink, ProjectMembership, WorkspaceMembership
    from app.models.team_member import TeamMemberProfile
    require_project(db, project_id)
    query = select(TeamMemberProfile.id, TeamMemberProfile.display_name.label("name")).where(TeamMemberProfile.profile_kind == "human", TeamMemberProfile.id > after_id)
    authority = db.info.get("authority")
    if authority is not None and not authority.local:
        project_member = select(ProjectMembership.principal_id).where(ProjectMembership.project_id == project_id, ProjectMembership.role.in_(["editor", "executor", "manager"]))
        workspace_member = select(WorkspaceMembership.principal_id).where(WorkspaceMembership.role.in_(["owner", "operator", *(["member"] if project_id is None else [])]))
        query = query.join(PrincipalProfileLink, PrincipalProfileLink.profile_id == TeamMemberProfile.id).join(Principal, Principal.id == PrincipalProfileLink.principal_id).where(
            Principal.enabled.is_(True), Principal.kind == "human", or_(Principal.id.in_(project_member), Principal.id.in_(workspace_member)))
    with internal_authority(db):
        rows = (await db.execute(query.order_by(TeamMemberProfile.id).limit(limit + 1))).mappings().all()
    return {"items": [dict(row) for row in rows[:limit]], "has_more": len(rows) > limit, "next_after_id": rows[limit - 1]["id"] if len(rows) > limit else None}


@router.get("/tasks/migration-diagnostics")
async def task_migration_diagnostics(db: DB, after_id: int = Query(default=0, ge=0), limit: int = Query(default=50, ge=1, le=100)):
    from app.authority import require_operator
    require_operator(db)
    rows = (await db.execute(select(Task.id, Task.ownership_provenance, Task.estimate_provenance, Task.legacy_estimate,
        Task.domain_backfill_version, Task.domain_migration_notes).where(Task.id > after_id).order_by(Task.id).limit(limit + 1))).mappings().all()
    return {"items": [dict(row) for row in rows[:limit]], "has_more": len(rows) > limit,
        "next_after_id": rows[limit - 1]["id"] if len(rows) > limit else None}


@router.get("/tasks/review-queue", response_model=TaskReferencePage)
async def task_review_queue(db: DB, limit: int = Query(default=50, ge=1, le=100), after_id: int = Query(default=0, ge=0),
                          project_id: int | None = Query(default=None, ge=1), iteration_id: int | None = Query(default=None, ge=1), backlog_only: bool = False):
    authority = db.info.get("authority")
    service = TaskDetailService(db)
    query = service.references().where(Task.status == "resolved", Task.canceled_at.is_(None), Task.is_summary.is_(False))
    if backlog_only and iteration_id is not None:
        raise HTTPException(422, detail="Select backlog or an iteration, not both")
    if project_id is not None:
        from app.authority import require_project
        require_project(db, project_id)
        query = query.where(Task.project_id == project_id)
    if iteration_id is not None:
        query = query.where(Task.iteration_id == iteration_id)
    if backlog_only:
        query = query.where(Task.iteration_id.is_(None))
    if authority is not None:
        if not authority.local and not authority.operator:
            query = query.where(Task.project_id.in_([project_id for project_id in authority.projects if authority.allows(project_id, "review")]))
        from app.services.task_review_projection import acting_reviewer_contributed
        query = query.where(~(await acting_reviewer_contributed(db)))
    return await service.page(query, limit=limit, after_id=after_id)


@router.get("/tasks/{task_id}/detail", response_model=TaskDetailResponse)
async def task_detail(task_id: int, db: DB, limit: int = Query(default=50, ge=1, le=100),
                      children_after_id: int = Query(default=0, ge=0), dependencies_after_id: int = Query(default=0, ge=0)):
    return await domain_result(TaskDetailService(db).detail(task_id, limit=limit, children_after_id=children_after_id, dependencies_after_id=dependencies_after_id))


@router.post("/projects/{project_id}/backlog", response_model=TaskResponse, status_code=201)
@with_acceptance_state
async def create_backlog_task(project_id: int, data: TaskCreate, db: DB):
    if data.project_id is not None and data.project_id != project_id:
        raise HTTPException(422, detail=[{"type": "value_error", "loc": ["body", "project_id"], "msg": "Task project must match the destination project"}])
    task = await domain_result(TaskService(db).create(None, data.model_copy(update={"project_id": project_id})))
    return TaskService(db).task_to_response(task)


@router.get("/tasks/{task_id}/actions", response_model=TaskActionsResponse)
async def task_actions(task_id: int, db: DB):
    return await domain_result(TaskDomainService(db).allowed_actions(task_id, root_blocker=True))


@router.post("/tasks/{task_id}/commands", response_model=TaskResponse)
@with_acceptance_state
async def task_command(task_id: int, data: TaskActionRequest, db: DB):
    task = await domain_result(TaskDomainService(db).command(task_id, data))
    return TaskService(db).task_to_response(task)


@router.put("/tasks/{task_id}/brief", response_model=TaskResponse)
@with_acceptance_state
async def write_task_brief(task_id: int, data: BriefWrite, db: DB):
    task = await domain_result(TaskBriefService(db).write(task_id, data))
    return TaskService(db).task_to_response(task)


@router.post("/tasks/{task_id}/brief/convert")
async def convert_task_brief(task_id: int, data: BriefConvert, db: DB):
    return await domain_result(TaskBriefService(db).conversion(task_id, data))


@router.get("/tasks/routing/unassigned", response_model=ModelTaskPage)
async def tasks_needing_model(db: DB, after_id: int = Query(0, ge=0), project_id: int | None = Query(None, ge=1)):
    return await domain_result(TaskModelChoiceService(db).pending(after_id, project_id))


@router.get("/tasks/{task_id}/model-choice", response_model=TaskModelOptions)
async def task_model_options(task_id: int, db: DB, after_binding_id: int = Query(0, ge=0)):
    return await domain_result(TaskModelChoiceService(db).options(task_id, after_binding_id=after_binding_id))


@router.post("/tasks/{task_id}/model-choice", response_model=TaskModelSaved)
async def choose_task_model(task_id: int, data: SetTaskModel, db: DB):
    """Fill an empty planning choice without dispatching the task."""
    return await domain_result(TaskModelChoiceService(db).save(task_id, data))


@router.get("/tasks/{task_id}/routing/check", response_model=RoutingCheck)
async def check_task_routing(task_id: int, db: DB, assignee_id: int | None = Query(default=None, ge=1,
        description="A proposed assignee row; the current assignee when omitted.")):
    """Check the brief's structured routing against an assignee and the project's review policy."""
    return await domain_result(TaskBriefService(db).routing_check(task_id, assignee_id))


@router.post("/tasks/{task_id}/routing/check", response_model=RoutingCheck)
async def check_proposed_task_routing(task_id: int, data: RoutingCheckRequest, db: DB):
    """Check a proposed routing together with a proposed assignee. Nothing is written and the task version stays."""
    return await domain_result(TaskBriefService(db).routing_check(task_id, data.assignee_id, routing=data.routing))


@router.post("/tasks/{task_id}/routing/convert", response_model=RoutingConvertResponse)
async def convert_task_routing(task_id: int, data: RoutingConvert, db: DB):
    """Preview or apply moving routing named in the brief's text into its structured routing."""
    return await domain_result(TaskBriefService(db).routing_conversion(task_id, data))


@router.post("/tasks/{task_id}/progress", response_model=TaskResponse)
@with_acceptance_state
async def record_task_progress(task_id: int, data: ProgressWrite, db: DB):
    task = await domain_result(TaskBriefService(db).write_progress(task_id, data))
    return TaskService(db).task_to_response(task)


@router.post("/tasks/{task_id}/review", response_model=TaskResponse, responses=REVIEW_REFUSAL_RESPONSES)
@with_acceptance_state
async def review_task(task_id: int, data: TaskReviewWrite, db: DB):
    """Accept or reject resolved work.

    An accept while the delivery pull request is not verified as merged records *accepted,
    awaiting merge* for the independent reviewer, or for an operator with the review override
    and a written reason: the task stays Implemented, the response carries the approval's
    receipt in ``merge_approval``, and the task closes when WorkChord verifies the merge.
    """
    task, approval = await domain_result(TaskBriefService(db).review_or_hold(task_id, data))
    if task is None:
        raise HTTPException(404, detail="Task not found or inaccessible")
    response = TaskService(db).task_to_response(task)
    if approval is not None:
        from app.services import merge_approval_service as approvals
        response.merge_approval = await approvals.receipt(db, task, approval)
        response.merge_hold = response.merge_approval.merge_hold
    return response


@router.post("/tasks/{task_id}/owner-acceptance", response_model=TaskResponse, responses=REVIEW_REFUSAL_RESPONSES)
@with_acceptance_state
async def owner_accept_task(task_id: int, data: OwnerAcceptanceWrite, db: DB):
    """Accept resolved work as a signed-in workspace owner or operator, with a reason.

    Under the different-publisher policy it accepts one task while the policy stays on. Without that
    policy it accepts only work the caller executed, when its history shows that signed-in people took
    every step; other work gets an ordinary review. The acceptance is recorded as an owner override,
    never as an independent review.
    """
    task = await domain_result(TaskBriefService(db).owner_accept(task_id, data))
    return TaskService(db).task_to_response(task)


@router.post("/tasks/{task_id}/acceptance", response_model=TaskResponse, responses=REVIEW_REFUSAL_RESPONSES)
@with_acceptance_state
async def record_closed_acceptance(task_id: int, data: ClosedAcceptanceWrite, db: DB):
    """Record the acceptance that was given for closed work whose acceptance is unknown.

    Needs review authority in the task's project and the same reviewer independence as an
    accepting review; under the different-publisher policy only a signed-in owner or operator
    may record it, as an owner override. The status is unchanged and the task is never reopened.
    """
    task = await domain_result(TaskBriefService(db).record_closed_acceptance(task_id, data))
    return TaskService(db).task_to_response(task)


@router.get("/tasks/{task_id}/reviews", response_model=list[TaskReviewResponse])
async def task_reviews(task_id: int, db: DB, limit: int = Query(default=50, ge=1, le=100), after_id: int = Query(default=0, ge=0)):
    await domain_result(TaskDetailService(db).detail(task_id, limit=1))
    return list((await db.scalars(select(TaskReviewRecord).where(TaskReviewRecord.original_task_id == task_id, TaskReviewRecord.id > after_id).order_by(TaskReviewRecord.id).limit(limit))).all())


@router.get("/tasks/{task_id}/reviews/current", response_model=CurrentTaskReviewResponse)
async def current_task_review(task_id: int, db: DB):
    detail = await domain_result(TaskDetailService(db).detail(task_id, limit=1))
    task = detail.task
    from app.services.task_review_projection import current_verdict
    return {"task_version": task.version, "review": await current_verdict(db, task_id, task.version)}


async def brief_history_page(db, task_id, model, after_id, limit):
    from app.authority import require_project
    task = await db.get(Task, task_id)
    if task is None:
        raise HTTPException(404, detail="Task not found or inaccessible")
    require_project(db, task.project_id)
    rows = list((await db.scalars(select(model).where(model.original_task_id == task_id, model.id > after_id).order_by(model.id).limit(limit + 1))).all())
    items = [{column.name: getattr(row, column.name) for column in model.__table__.columns} for row in rows[:limit]]
    if model is TaskProgressRecord and items:
        revisions = {row.revision: row.payload for row in (await db.scalars(select(TaskBriefRevision).where(
            TaskBriefRevision.original_task_id == task_id, TaskBriefRevision.revision.in_([item['brief_revision'] for item in items])))).all()}
        for item in items:
            snapshots = item['payload'].get('criterion_texts')
            if snapshots is None:
                snapshots = revisions.get(item['brief_revision'], {}).get('acceptance_criteria', [])
            item['criterion_texts'] = [{"criterion_id": criterion['id'], "criterion_revision": criterion['revision'], "text": criterion['text']}
                for criterion in snapshots if all(key in criterion for key in ('id', 'revision', 'text'))]
    return {"items": items,
        "has_more": len(rows) > limit, "next_after_id": rows[limit - 1].id if len(rows) > limit else None}


@router.get("/tasks/{task_id}/brief/history")
async def task_brief_history(task_id: int, db: DB, limit: int = Query(default=10, ge=1, le=20), after_id: int = Query(default=0, ge=0)):
    return await brief_history_page(db, task_id, TaskBriefRevision, after_id, limit)


@router.get("/tasks/{task_id}/progress/history")
async def task_progress_history(task_id: int, db: DB, limit: int = Query(default=10, ge=1, le=20), after_id: int = Query(default=0, ge=0)):
    return await brief_history_page(db, task_id, TaskProgressRecord, after_id, limit)


@router.get("/projects/{project_id}/backlog/snapshots")
async def backlog_snapshots(project_id: int, db: DB):
    from app.services.backlog_snapshot_service import BacklogSnapshotService
    return await BacklogSnapshotService(db).list(project_id)


@router.post("/projects/{project_id}/backlog/snapshots/{snapshot_id}/restore", response_model=list[TaskResponse])
@with_acceptance_state
async def restore_backlog(project_id: int, snapshot_id: int, data: BacklogRestoreRequest, db: DB):
    from app.services.backlog_snapshot_service import BacklogSnapshotService
    return await domain_result(BacklogSnapshotService(db).restore(project_id, snapshot_id, data.expected_versions, reason=data.reason))


from app.schemas.task_replacement import TaskReplacementCreate, TaskReplacementResponse


@router.get("/tasks/{task_id}/replacement", response_model=TaskReplacementResponse)
async def task_replacement(task_id: int, db: DB):
    """Read the replacement or supersession disposition this task takes part in, as original, replacement or successor."""
    from app.services.task_replacement_service import TaskReplacementService
    return await domain_result(TaskReplacementService(db).get(task_id))


from app.schemas.github import GitHubReconciliationResponse


@router.get("/tasks/{task_id}/github-reconciliation", response_model=GitHubReconciliationResponse)
async def task_github_reconciliation(task_id: int, db: DB):
    """Compare the commits a task submitted with its linked pull requests as last observed."""
    from app.services.github_reconciliation_service import GitHubReconciliationService
    return await domain_result(GitHubReconciliationService(db).view(task_id))


@router.post("/tasks/{task_id}/github-reconciliation/catch-up", response_model=GitHubReconciliationResponse)
async def task_github_catch_up(task_id: int, db: DB):
    """Read this task's own pull requests from GitHub for events a webhook never delivered.

    Every link is read first, then all observations are recorded in one
    transaction under one task revision. A provider error is cached on its link
    and the call still succeeds; any other raised error (for example a link
    edited during the call) records nothing for any link.
    """
    from app.services.github_reconciliation_service import GitHubReconciliationService
    return await domain_result(GitHubReconciliationService(db).catch_up(task_id))


@router.post("/tasks/{task_id}/manual-provenance", response_model=ManualProvenanceResponse, status_code=201)
async def record_manual_provenance(task_id: int, data: ManualProvenanceWrite, db: DB):
    """Record who executed resolved work delivered outside recorded runs, and its exact candidate.

    Only a signed-in owner, operator or project manager, or the project's PM agent, may record it. The task's status,
    progress and evidence are unchanged; its version advances and the timeline records it.
    """
    return await domain_result(ManualProvenanceService(db).record(task_id, data))


from app.schemas.task_approval import TaskApprovalRecord, TaskApprovalsResponse, TaskApprovalWrite


@router.get("/tasks/{task_id}/approvals", response_model=TaskApprovalsResponse)
async def task_approvals(task_id: int, db: DB):
    """Read the owner's approvals recorded on this task, newest first, and whether its brief makes one a start gate."""
    from app.services.task_approval_service import TaskApprovalService
    return await domain_result(TaskApprovalService(db).read(task_id))


@router.post("/tasks/{task_id}/approvals", response_model=TaskApprovalRecord, status_code=201)
async def record_task_approval(task_id: int, data: TaskApprovalWrite, db: DB):
    """Record the owner's approval of this task, on the owner's instruction.

    Only a workspace operator or the project's PM agent may record it, with a reason in the body or the
    X-Command-Reason header. The approval is advisory: the task's status, progress and acceptance are
    unchanged and it never counts as an independent review. When the task's brief sets
    ``owner_approval_gate``, work that depends on the task starts only once an approval is recorded.
    """
    from app.services.task_approval_service import TaskApprovalService
    return await domain_result(TaskApprovalService(db).record(task_id, data))


@router.post("/tasks/{task_id}/replacement", response_model=TaskReplacementResponse, status_code=201)
async def record_task_replacement(task_id: int, data: TaskReplacementCreate, db: DB):
    """Replace this unaccepted task with a fresh one; only the project's PM or an operator may decide."""
    from app.services.task_replacement_service import TaskReplacementService
    return await domain_result(TaskReplacementService(db).record(task_id, data))


from app.schemas.task_replacement import TaskSupersessionCreate


@router.post("/tasks/{task_id}/supersession", response_model=TaskReplacementResponse, status_code=201)
async def record_task_supersession(task_id: int, data: TaskSupersessionCreate, db: DB):
    """Record that a closed or accepted task already delivered this task's work; neither task is reopened.

    Only a project owner or manager, an operator, or the project's PM agent may decide. Dependents, delivery
    prerequisites, release membership and open reactivation requirements move from this task to the successor,
    and the deliverable counts once.
    """
    from app.services.task_replacement_service import TaskReplacementService
    return await domain_result(TaskReplacementService(db).supersede(task_id, data))


from app.schemas.task_postponement import OwnerDecisionRequest, TaskPostponeRequest, TaskPostponementResponse, TaskReactivateRequest


@router.get("/tasks/{task_id}/postponement", response_model=TaskPostponementResponse)
async def task_postponement(task_id: int, db: DB):
    """Read the task's open postponement, or its most recent one, with its reactivation requirements."""
    from app.services.task_postponement_service import TaskPostponementService
    return await domain_result(TaskPostponementService(db).get(task_id))


@router.post("/tasks/{task_id}/postpone", response_model=TaskPostponementResponse)
async def postpone_task(task_id: int, data: TaskPostponeRequest, db: DB):
    """Stop planned, active or resolved work without canceling it, with a reason and reactivation requirements.

    Only the project's PM, a project manager or an operator may decide. Live
    execution is released under the ownership fence the actions endpoint returns.
    """
    from app.services.task_postponement_service import TaskPostponementService
    return await domain_result(TaskPostponementService(db).postpone(task_id, data))


@router.post("/tasks/{task_id}/reactivate", response_model=TaskPostponementResponse)
async def reactivate_task(task_id: int, data: TaskReactivateRequest, db: DB):
    """Return postponed work to planned, or to resolved if it was postponed after resolution."""
    from app.services.task_postponement_service import TaskPostponementService
    return await domain_result(TaskPostponementService(db).reactivate(task_id, data))


@router.post("/tasks/{task_id}/postponement/requirements/{requirement_id}/decision", response_model=TaskPostponementResponse)
async def record_owner_decision(task_id: int, requirement_id: int, data: OwnerDecisionRequest, db: DB):
    """Record the owner's decision for an owner_decision requirement of the task's open postponement.

    Only the workspace owner can record it. When it is the last unmet requirement the
    postponed work returns to its lifecycle at once.
    """
    from app.services.task_reactivation_service import ReactivationService
    return await domain_result(ReactivationService(db).record_owner_decision(task_id, requirement_id, data))
