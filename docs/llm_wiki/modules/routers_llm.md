# llm Module

**Path:** `backend/app/routers/llm.py`

## Description

LLM API router.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AuthorityError`, `internal_authority`, `require_project` |
| `app.database` | `get_db` |
| `app.models` | `Iteration`, `Project`, `ProjectMilestone`, `Task`, `WorkTemplate` |
| `app.models.identity` | `CommandAudit` |
| `app.schemas.llm` | `FormalizeDraftRequest`, `FormalizeRequest`, `FormalizeResponse`, `ImproveDescriptionRequest`, `ImproveDescriptionResponse`, `ExplainScheduleRequest`, `ExplainScheduleResponse`, `GroundedAISuggestionResponse`, `TaskAISuggestRequest` |
| `app.services.identity_service` | `acting_principal_id` |
| `app.services.llm_service` | `LLMService` |
| `app.services.scheduler_service` | `SchedulerService` |
| `app.services.task_service` | `TaskService` |
| `fastapi` | `APIRouter`, `Body`, `Depends`, `HTTPException`, `Request`, `status` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Annotated` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/routers/llm.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/routers_llm.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (3) |
| Outbound | `backend` (9) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_writes_some_project` | `(authority) -> bool` | — | Whether the caller may edit work in at least one project: the floor for the authoring helpers. |
| `require_authoring_access` | *(async)* `(request: Request) -> None` | — | The AI authoring helpers are open to people who can edit project work. |
| `_record_authoring_call` | *(async)* `(db: AsyncSession, operation: str, *, project_id = None, task_id = None, iteration_id = None) -> None` | — | Audit one authoring call under the caller, then end the transaction before the slow provider call. |
| `get_llm_service` | *(async)* `(db: Annotated[AsyncSession, Depends(get_db, scope='function')]) -> LLMService` | — | Dependency for LLM service. |
| `_task_ai_context_pack` | *(async)* `(db: AsyncSession, data: TaskAISuggestRequest, task: Task \| None = None) -> dict` | — | Build a compact source-labelled context pack for grounded task AI. |
| `formalize_task_draft` | *(async)* `(data: FormalizeDraftRequest, db: Annotated[AsyncSession, Depends(get_db, scope='function')], llm_service: Annotated[LLMService, Depends(get_llm_service)])` | `@router.post('/tasks/draft/formalize', response_model=FormalizeResponse)` | Formalize unsaved task form data using LLM/fallback behavior. |
| `improve_task_description_draft` | *(async)* `(data: ImproveDescriptionRequest, db: Annotated[AsyncSession, Depends(get_db, scope='function')], llm_service: Annotated[LLMService, Depends(get_llm_service)])` | `@router.post('/tasks/draft/improve-description', response_model=ImproveDescriptionResponse)` | Improve an unsaved task description using LLM/fallback behavior. |
| `suggest_task_draft` | *(async)* `(data: TaskAISuggestRequest, db: Annotated[AsyncSession, Depends(get_db, scope='function')], llm_service: Annotated[LLMService, Depends(get_llm_service)])` | `@router.post('/tasks/ai/suggest', response_model=GroundedAISuggestionResponse)` | Generate grounded advisory suggestions for unsaved task form data. |
| `formalize_task` | *(async)* `(task_id: int, data: FormalizeRequest, db: Annotated[AsyncSession, Depends(get_db, scope='function')], llm_service: Annotated[LLMService, Depends(get_llm_service)])` | `@router.post('/tasks/{task_id}/formalize', response_model=FormalizeResponse)` | Formalize a task using LLM. |
| `improve_task_description` | *(async)* `(task_id: int, data: ImproveDescriptionRequest, db: Annotated[AsyncSession, Depends(get_db, scope='function')], llm_service: Annotated[LLMService, Depends(get_llm_service)])` | `@router.post('/tasks/{task_id}/improve-description', response_model=ImproveDescriptionResponse)` | Improve task description using LLM. |
| `suggest_existing_task` | *(async)* `(task_id: int, data: TaskAISuggestRequest, db: Annotated[AsyncSession, Depends(get_db, scope='function')], llm_service: Annotated[LLMService, Depends(get_llm_service)])` | `@router.post('/tasks/{task_id}/ai/suggest', response_model=GroundedAISuggestionResponse)` | Generate grounded advisory suggestions for an existing task. |
| `explain_schedule` | *(async)* `(iteration_id: int, db: Annotated[AsyncSession, Depends(get_db, scope='function')], llm_service: Annotated[LLMService, Depends(get_llm_service)], data: Annotated[ExplainScheduleRequest \| None, Body()] = None)` | `@router.post('/iterations/{iteration_id}/explain-schedule', response_model=ExplainScheduleResponse)` | Generate human-readable explanation for iteration schedule. |
