# github Module

**Path:** `backend/app/routers/github.py`

## Description

GitHub webhook API router.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `get_db` |
| `app.schemas.common` | `MessageResponse` |
| `app.schemas.github` | `GitHubStatusAutomationRuleCreate`, `GitHubStatusAutomationRuleResponse`, `GitHubStatusAutomationRuleUpdate`, `GitHubWebhookResponse`, `ProjectGitHubRepositoriesUpdate`, `ProjectGitHubRepositoryResponse` |
| `app.services.github_status_automation_service` | `GitHubStatusAutomationService` |
| `app.services.github_webhook_service` | `GitHubWebhookConfigurationError`, `GitHubWebhookPayloadError`, `GitHubWebhookService`, `GitHubWebhookSignatureError` |
| `app.services.identity_service` | `bind_verified_system` |
| `app.services.language_service` | `backend_error_message`, `entity_deleted_message`, `entity_not_found_message`, `resolve_runtime_ui_language` |
| `app.services.project_github_repository_service` | `ProjectGitHubRepositoryService` |
| `app.services.release_service` | `ReleaseRefusal` |
| `fastapi` | `APIRouter`, `Body`, `Depends`, `Header`, `HTTPException`, `Request`, `status` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Annotated`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/routers/github.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/routers_github.md"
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
| `get_github_webhook_service` | *(async)* `(db: Annotated[AsyncSession, Depends(get_db, scope='function')]) -> GitHubWebhookService` | — | Dependency for GitHub webhook processing. |
| `get_github_status_automation_service` | *(async)* `(db: Annotated[AsyncSession, Depends(get_db, scope='function')]) -> GitHubStatusAutomationService` | — | Dependency for GitHub status automation rule management. |
| `list_project_github_repositories` | *(async)* `(project_id: int, db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.get('/projects/{project_id}/github-repositories', response_model=list[ProjectGitHubRepositoryResponse])` | List the GitHub repositories whose published releases ship this project's releases. |
| `replace_project_github_repositories` | *(async)* `(project_id: int, data: ProjectGitHubRepositoriesUpdate, db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.put('/projects/{project_id}/github-repositories', response_model=list[ProjectGitHubRepositoryResponse])` | Set the project's GitHub repositories. Needs project management permission. |
| `list_github_status_automation_rules` | *(async)* `(service: Annotated[GitHubStatusAutomationService, Depends(get_github_status_automation_service)])` | `@router.get('/github/status-automation-rules', response_model=list[GitHubStatusAutomationRuleResponse])` | List GitHub status automation rules. |
| `create_github_status_automation_rule` | *(async)* `(raw_data: Annotated[dict, Body(...)], service: Annotated[GitHubStatusAutomationService, Depends(get_github_status_automation_service)])` | `@router.post('/github/status-automation-rules', response_model=GitHubStatusAutomationRuleResponse, status_code=status.HTTP_201_CREATED)` | Create a GitHub status automation rule. |
| `update_github_status_automation_rule` | *(async)* `(rule_id: int, raw_data: Annotated[dict, Body(...)], service: Annotated[GitHubStatusAutomationService, Depends(get_github_status_automation_service)])` | `@router.put('/github/status-automation-rules/{rule_id}', response_model=GitHubStatusAutomationRuleResponse)` | Update a GitHub status automation rule. |
| `delete_github_status_automation_rule` | *(async)* `(rule_id: int, service: Annotated[GitHubStatusAutomationService, Depends(get_github_status_automation_service)])` | `@router.delete('/github/status-automation-rules/{rule_id}', response_model=MessageResponse)` | Delete a GitHub status automation rule. |
| `receive_github_webhook` | *(async)* `(request: Request, service: Annotated[GitHubWebhookService, Depends(get_github_webhook_service)], github_event: Annotated[Optional[str], Header(alias='X-GitHub-Event')] = None, github_delivery: Annotated[Optional[str], Header(alias='X-GitHub-Delivery')] = None, github_signature: Annotated[Optional[str], Header(alias='X-Hub-Signature-256')] = None)` | `@router.post('/github/webhooks', response_model=GitHubWebhookResponse)` | Receive and process a signed GitHub webhook delivery. |
