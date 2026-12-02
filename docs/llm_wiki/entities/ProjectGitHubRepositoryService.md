# ProjectGitHubRepositoryService

**Location:** `backend/app/services/project_github_repository_service.py:24`
**Kind:** Class
**Bases:** —
**Module:** [project_github_repository_service](../modules/project_github_repository_service.md)

## Description

Manage the repositories whose published GitHub releases ship a project's releases.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db: AsyncSession)` | — | — |
| `list_for_project` | *(async)* `(project_id: int) -> Optional[Sequence[ProjectGitHubRepository]]` | — | The project's repositories, or None when the project does not exist. |
| `projects_for_repository` | *(async)* `(full_name: str) -> list[int]` | — | Every project mapped to the repository. The mapping is unique, so at most one. |
| `replace_for_project` | *(async)* `(project_id: int, full_names: Sequence[str]) -> Optional[Sequence[ProjectGitHubRepository]]` | `@atomic_command` | Make the given repositories the project's complete set. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ProjectGitHubRepositoryService (backend/app/services/project_github_repository_service.py)"]
    n1["list_project_github_repositories (backend/app/routers/github.py)"]
    n2["replace_project_github_repositories (backend/app/routers/github.py)"]
    n3["GitHubWebhookService._process_release (backend/app/services/github_webhook_service.py)"]
    n4["test_repository_mapping_is_unique_case_insensitive_and_needs_management_permission (backend/tests/test_github_release_publication.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/project_github_repository_service.md"
    click n1 "../modules/routers_github.md"
    click n2 "../modules/routers_github.md"
    click n3 "../modules/github_webhook_service.md"
    click n4 "../modules/test_github_release_publication.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [project_github_repository_service](../modules/project_github_repository_service.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `list_project_github_repositories` | call | [routers_github](../modules/routers_github.md) | 1 |
| `replace_project_github_repositories` | call | [routers_github](../modules/routers_github.md) | 1 |
| `GitHubWebhookService._process_release` | call | [github_webhook_service](../modules/github_webhook_service.md) | 1 |
| `test_repository_mapping_is_unique_case_insensitive_and_needs_management_permission` | call | [test_github_release_publication](../modules/test_github_release_publication.md) | 1 |
