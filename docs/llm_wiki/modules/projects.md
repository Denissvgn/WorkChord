# projects Module

**Path:** `backend/app/routers/projects.py`

## Description

Project API router.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `get_db` |
| `app.models.user_session` | `UserSession` |
| `app.query_limits` | `MAX_BOUNDED_LIST_ITEMS` |
| `app.schemas.common` | `MessageResponse` |
| `app.schemas.iteration` | `IterationResponse` |
| `app.schemas.project` | `InitiativeCreate`, `InitiativeResponse`, `InitiativeUpdate`, `ProjectCreate`, `ProjectMilestoneCreateRequest`, `ProjectMilestoneDeleteResponse`, `ProjectMilestoneResponse`, `ProjectMilestoneUpdate`, `ProjectPortfolioSummary`, `ProjectPortfolioPage`, `ProjectResponse`, `ProjectPage`, `ProjectSummary`, `ProjectUpdate`, `ProjectUpdateEntryCreate`, `ProjectUpdateEntryResponse`, `RoadmapMilestonePage` |
| `app.schemas.release` | `ReleaseArchiveRequest`, `ReleaseCreateRequest`, `ReleaseDeploymentCreate`, `ReleaseDeploymentResponse`, `ReleaseMoveCheckResponse`, `ReleaseMoveRequest`, `ReleaseResponse`, `ReleaseUpdateRequest` |
| `app.schemas.task` | `TaskResponse` |
| `app.services` | `session_service` |
| `app.services.accepted_prerequisites` | `with_acceptance_state` |
| `app.services.iteration_service` | `IterationService` |
| `app.services.language_service` | `backend_error_message`, `entity_deleted_message`, `entity_not_found_message`, `resolve_runtime_ui_language`, `scoped_entity_not_found_message` |
| `app.services.project_service` | `ProjectService` |
| `app.services.release_deployment_service` | `ReleaseDeploymentConflictError`, `ReleaseDeploymentService` |
| `app.services.release_service` | `ReleaseRefusal`, `ReleaseService` |
| `app.services.task_display_state` | `validate_state_filter` |
| `app.services.task_service` | `TaskService` |
| `fastapi` | `APIRouter`, `Depends`, `HTTPException`, `Query`, `Request`, `Response`, `status` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Annotated`, `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/routers/projects.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/projects.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (2) |
| Outbound | `backend` (17) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

> All 19 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `get_project_service` | *(async)* `(db: Annotated[AsyncSession, Depends(get_db, scope='function')]) -> ProjectService` | — | Dependency for project service. |
| `get_release_service` | *(async)* `(db: Annotated[AsyncSession, Depends(get_db, scope='function')]) -> ReleaseService` | — | Dependency for release service. |
| `_localized_detail` | *(async)* `(service: Any, message: str) -> str` | — | — |
| `_not_found_detail` | *(async)* `(service: Any, entity: str, entity_id: int) -> str` | — | — |
| `_scoped_not_found_detail` | *(async)* `(service: Any, entity: str, entity_id: int, scope: str, scope_id: int) -> str` | — | — |
| `get_portfolio_summary_page` | *(async)* `(service: Annotated[ProjectService, Depends(get_project_service)], limit: int = Query(default=100, ge=1, le=100), after_id: int = Query(default=0, ge=0), upper_id: int \| None = Query(default=None, ge=0))` | `@router.get('/projects/portfolio-summaries/page', response_model=ProjectPortfolioPage)` | — |
| `get_project_page` | *(async)* `(service: Annotated[ProjectService, Depends(get_project_service)], limit: int = Query(default=100, ge=1, le=100), after_id: int = Query(default=0, ge=0), upper_id: int \| None = Query(default=None, ge=0))` | `@router.get('/projects/page', response_model=ProjectPage)` | — |
| `list_projects` | *(async)* `(service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.get('/projects', response_model=list[ProjectResponse])` | List all projects. |
| `list_project_portfolio_summaries` | *(async)* `(service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.get('/projects/portfolio-summaries', response_model=list[ProjectPortfolioSummary])` | List compact project signals without one request per portfolio row. |
| `list_roadmap_milestones` | *(async)* `(service: Annotated[ProjectService, Depends(get_project_service)], after_id: Annotated[int \| None, Query(ge=0)] = None, limit: Annotated[int, Query(ge=1, le=MAX_BOUNDED_LIST_ITEMS)] = MAX_BOUNDED_LIST_ITEMS)` | `@router.get('/roadmap/milestones', response_model=RoadmapMilestonePage)` | List a bounded cursor page of portfolio milestone markers. |
| `list_initiatives` | *(async)* `(service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.get('/initiatives', response_model=list[InitiativeResponse])` | List all initiatives. |
| `create_initiative` | *(async)* `(data: InitiativeCreate, service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.post('/initiatives', response_model=InitiativeResponse, status_code=status.HTTP_201_CREATED)` | Create an initiative. |
| `get_initiative` | *(async)* `(initiative_id: int, service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.get('/initiatives/{initiative_id}', response_model=InitiativeResponse)` | Get an initiative by ID. |
| `update_initiative` | *(async)* `(initiative_id: int, data: InitiativeUpdate, service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.put('/initiatives/{initiative_id}', response_model=InitiativeResponse)` | Update an initiative. |
| `delete_initiative` | *(async)* `(initiative_id: int, service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.delete('/initiatives/{initiative_id}', response_model=MessageResponse)` | Delete an initiative and leave assigned projects intact. |
| `create_project` | *(async)* `(data: ProjectCreate, service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.post('/projects', response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)` | Create a project. |
| `get_project` | *(async)* `(project_id: int, service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.get('/projects/{project_id}', response_model=ProjectResponse)` | Get a project by ID. |
| `update_project` | *(async)* `(project_id: int, data: ProjectUpdate, service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.put('/projects/{project_id}', response_model=ProjectResponse)` | Update a project. |
| `create_project_update` | *(async)* `(project_id: int, data: ProjectUpdateEntryCreate, service: Annotated[ProjectService, Depends(get_project_service)], current_session: Annotated[UserSession, Depends(session_service.get_current_session)])` | `@router.post('/projects/{project_id}/updates', response_model=ProjectUpdateEntryResponse, status_code=status.HTTP_201_CREATED)` | Create an append-only structured update for a project. |
| `list_project_updates` | *(async)* `(project_id: int, service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.get('/projects/{project_id}/updates', response_model=list[ProjectUpdateEntryResponse])` | List append-only structured updates for a project. |
| `list_project_milestones` | *(async)* `(project_id: int, service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.get('/projects/{project_id}/milestones', response_model=list[ProjectMilestoneResponse])` | List milestones for a project in roadmap order. |
| `create_project_milestone` | *(async)* `(project_id: int, data: ProjectMilestoneCreateRequest, service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.post('/projects/{project_id}/milestones', response_model=ProjectMilestoneResponse, status_code=status.HTTP_201_CREATED)` | Create a project-scoped milestone. |
| `update_project_milestone` | *(async)* `(project_id: int, milestone_id: int, data: ProjectMilestoneUpdate, service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.patch('/projects/{project_id}/milestones/{milestone_id}', response_model=ProjectMilestoneResponse)` | Update a milestone that belongs to the project path. |
| `delete_project_milestone` | *(async)* `(project_id: int, milestone_id: int, service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.delete('/projects/{project_id}/milestones/{milestone_id}', response_model=ProjectMilestoneDeleteResponse)` | Delete a project milestone while keeping linked tasks. |
| `list_project_iterations` | *(async)* `(project_id: int, service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.get('/projects/{project_id}/iterations', response_model=list[IterationResponse])` | List iterations explicitly scoped to a project. |
| `list_project_releases` | *(async)* `(project_id: int, service: Annotated[ReleaseService, Depends(get_release_service)])` | `@router.get('/projects/{project_id}/releases', response_model=list[ReleaseResponse])` | List releases for a project. |
| `create_project_release` | *(async)* `(project_id: int, data: ReleaseCreateRequest, service: Annotated[ReleaseService, Depends(get_release_service)])` | `@router.post('/projects/{project_id}/releases', response_model=ReleaseResponse, status_code=status.HTTP_201_CREATED)` | Create a release for a project. |
| `get_release` | *(async)* `(release_id: int, service: Annotated[ReleaseService, Depends(get_release_service)])` | `@router.get('/releases/{release_id}', response_model=ReleaseResponse)` | Get a release by ID. |
| `update_release` | *(async)* `(release_id: int, data: ReleaseUpdateRequest, service: Annotated[ReleaseService, Depends(get_release_service)])` | `@router.put('/releases/{release_id}', response_model=ReleaseResponse)` | Update release metadata and task links. |
| `get_release_deployment_service` | *(async)* `(db: Annotated[AsyncSession, Depends(get_db, scope='function')]) -> ReleaseDeploymentService` | — | Dependency for release deployment records. |
| `list_release_deployments` | *(async)* `(project_id: int, release_id: int, service: Annotated[ReleaseDeploymentService, Depends(get_release_deployment_service)])` | `@router.get('/projects/{project_id}/releases/{release_id}/deployments', response_model=list[ReleaseDeploymentResponse])` | List a release's recorded deployments, newest first. |
| `record_release_deployment` | *(async)* `(project_id: int, release_id: int, data: ReleaseDeploymentCreate, request: Request, response: Response, service: Annotated[ReleaseDeploymentService, Depends(get_release_deployment_service)])` | `@router.post('/projects/{project_id}/releases/{release_id}/deployments', response_model=ReleaseDeploymentResponse, status_code=status.HTTP_201_CREATED, responses={200: {'description': 'The deployment was already recorded with the same facts.'}})` | Record one deployment of a release; a repeated submission returns the recorded one. |
| `_release_refusal` | `(exc: ReleaseRefusal) -> HTTPException` | — | — |
| `get_project_release_by_version` | *(async)* `(project_id: int, service: Annotated[ReleaseService, Depends(get_release_service)], version: Annotated[str, Query(min_length=1, max_length=100)])` | `@router.get('/projects/{project_id}/releases/by-version', response_model=ReleaseResponse)` | Return the one eligible release with this version; archived and canceled releases never match. |
| `check_release_move` | *(async)* `(release_id: int, service: Annotated[ReleaseService, Depends(get_release_service)], target_project_id: Annotated[int, Query(ge=1)], expected_project_id: Annotated[Optional[int], Query(ge=1)] = None, unlink_task_ids: Annotated[list[int], Query(max_length=500)] = [])` | `@router.get('/releases/{release_id}/move-check', response_model=ReleaseMoveCheckResponse)` | Report every reason a move would be refused, and the links it would need resolved, without changing anything. |
| `move_release` | *(async)* `(release_id: int, data: ReleaseMoveRequest, service: Annotated[ReleaseService, Depends(get_release_service)])` | `@router.post('/releases/{release_id}/move', response_model=ReleaseResponse)` | Move a release to another project, keeping its ID, dates, notes, links and history. |
| `archive_release` | *(async)* `(release_id: int, data: ReleaseArchiveRequest, service: Annotated[ReleaseService, Depends(get_release_service)])` | `@router.post('/releases/{release_id}/archive', response_model=ReleaseResponse)` | Archive a historical release with a reason, keeping its links and history. |
| `delete_project` | *(async)* `(project_id: int, service: Annotated[ProjectService, Depends(get_project_service)], detach_tasks: bool = Query(False))` | `@router.delete('/projects/{project_id}', response_model=MessageResponse)` | Delete a project, optionally detaching linked tasks first. |
| `get_project_tasks` | *(async)* `(project_id: int, service: Annotated[ProjectService, Depends(get_project_service)], status_filter: Annotated[Optional[str], Query(alias='status', description='A displayed state: planned, active, resolved, closed, postponed, canceled or superseded. With it the response is a flat list of the tasks at any depth shown in that state, not the tree roots.')] = None)` | `@router.get('/projects/{project_id}/tasks', response_model=list[TaskResponse])`, `@with_acceptance_state` | Get linked project task tree roots, or the tasks shown in one state. |
| `get_project_summary` | *(async)* `(project_id: int, service: Annotated[ProjectService, Depends(get_project_service)])` | `@router.get('/projects/{project_id}/summary', response_model=ProjectSummary)` | Get project summary metrics. |
