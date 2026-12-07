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
    n0["backend/app/authority.py"]
    n1["backend/app/database.py"]
    n2["backend/app/main.py"]
    n3["backend/app/models/__init__.py"]
    n4["backend/app/models/identity.py"]
    n5["backend/app/routers/__init__.py"]
    n6["backend/app/routers/llm.py"]
    n7["backend/app/schemas/llm.py"]
    n8["backend/app/services/identity_service.py"]
    n9["backend/app/services/llm_service.py"]
    n10["backend/app/services/scheduler_service.py"]
    n11["backend/app/services/task_service.py"]
    n0 --> n1
    n0 --> n4
    n2 --> n0
    n2 --> n1
    n2 --> n6
    n3 --> n4
    n4 --> n1
    n5 --> n6
    n6 --> n0
    n6 --> n1
    n6 --> n3
    n6 --> n4
    n6 --> n7
    n6 --> n8
    n6 --> n9
    n6 --> n10
    n6 --> n11
    n8 --> n0
    n8 --> n4
    n9 --> n7
    n10 --> n0
    n10 --> n11
    n11 --> n0
    click n0 "../modules/authority.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/app_main.md"
    click n3 "../modules/models___init__.md"
    click n4 "../modules/models_identity.md"
    click n5 "../modules/routers___init__.md"
    click n6 "../modules/routers_llm.md"
    click n7 "../modules/schemas_llm.md"
    click n8 "../modules/identity_service.md"
    click n9 "../modules/llm_service.md"
    click n10 "../modules/scheduler_service.md"
    click n11 "../modules/task_service.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [app_main](../modules/app_main.md) |
| Inbound | [routers___init__](../modules/routers___init__.md) |
| Outbound | [authority](../modules/authority.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [models___init__](../modules/models___init__.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [schemas_llm](../modules/schemas_llm.md) |
| Outbound | [identity_service](../modules/identity_service.md) |
| Outbound | [llm_service](../modules/llm_service.md) |
| Outbound | [scheduler_service](../modules/scheduler_service.md) |
| Outbound | [task_service](../modules/task_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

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
