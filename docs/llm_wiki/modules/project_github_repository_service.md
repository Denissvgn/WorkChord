# project_github_repository_service Module

**Path:** `backend/app/services/project_github_repository_service.py`

## Description

Which GitHub repositories belong to which project.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AuthorityError`, `internal_authority`, `require_project` |
| `app.commands` | `atomic_command` |
| `app.models.github` | `ProjectGitHubRepository` |
| `app.models.project` | `Project` |
| `app.services.release_service` | `ReleaseRefusal` |
| `re` | `re` |
| `sqlalchemy` | `delete`, `select` |
| `sqlalchemy.exc` | `IntegrityError` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Optional`, `Sequence` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/authority.py"]
    n1["backend/app/commands.py"]
    n2["backend/app/models/github.py"]
    n3["backend/app/models/project.py"]
    n4["backend/app/routers/github.py"]
    n5["backend/app/services/github_webhook_service.py"]
    n6["backend/app/services/project_github_repository_service.py"]
    n7["backend/app/services/release_service.py"]
    n8["backend/tests/test_github_release_publication.py"]
    n0 --> n3
    n1 --> n0
    n1 --> n3
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n5 --> n1
    n5 --> n6
    n5 --> n7
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n7
    n7 --> n0
    n7 --> n1
    n7 --> n3
    n8 --> n0
    n8 --> n6
    n8 --> n7
    click n0 "../modules/app_authority.md"
    click n1 "../modules/commands.md"
    click n2 "../modules/models_github.md"
    click n3 "../modules/models_project.md"
    click n4 "../modules/routers_github.md"
    click n5 "../modules/github_webhook_service.md"
    click n6 "../modules/project_github_repository_service.md"
    click n7 "../modules/release_service.md"
    click n8 "../modules/test_github_release_publication.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [routers_github](../modules/routers_github.md) |
| Inbound | [github_webhook_service](../modules/github_webhook_service.md) |
| Inbound | [test_github_release_publication](../modules/test_github_release_publication.md) |
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [commands](../modules/commands.md) |
| Outbound | [models_github](../modules/models_github.md) |
| Outbound | [models_project](../modules/models_project.md) |
| Outbound | [release_service](../modules/release_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ProjectGitHubRepositoryService](../entities/ProjectGitHubRepositoryService.md) | 24 | — | Manage the repositories whose published GitHub releases ship a project's releases. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `repository_key` | `(full_name: str) -> str` | — | The case-insensitive identity of a GitHub repository. |
