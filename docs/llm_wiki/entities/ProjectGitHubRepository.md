# ProjectGitHubRepository

**Location:** `backend/app/models/github.py:73`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_github](../modules/models_github.md)

## Description

A GitHub repository whose published releases ship this project's releases.

A repository belongs to at most one project, so a published release never has
to choose between projects.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `project_id` | `Mapped[int]` | `mapped_column(ForeignKey('projects.id', name='fk_project_github_repositories_project', ondelete='CASCADE'), nullable=False)` | — |
| `repo_full_name` | `Mapped[str]` | `mapped_column(String(255), nullable=False)` | — |
| `repo_key` | `Mapped[str]` | `mapped_column(String(255), nullable=False, unique=True)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ProjectGitHubRepository (backend/app/models/github.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["ProjectGitHubRepositoryService.list_for_project (backend/app/services/project_github_repository_service.py)"]
    n4["ProjectGitHubRepositoryService.replace_for_project (backend/app/services/project_github_repository_service.py)"]
    n5["backend/tests/migrations/test_project_github_repositories_migration.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/models_github.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/project_github_repository_service.md"
    click n4 "../modules/project_github_repository_service.md"
    click n5 "../modules/test_project_github_repositories_migration.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_github](../modules/models_github.md) | 0 | `created_at`, `id`, `project_id`, `repo_full_name`, `repo_key` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `ProjectGitHubRepositoryService.list_for_project` | type_reference | [project_github_repository_service](../modules/project_github_repository_service.md) | — |
| `ProjectGitHubRepositoryService.replace_for_project` | call | [project_github_repository_service](../modules/project_github_repository_service.md) | 1 |
| `ProjectGitHubRepositoryService.replace_for_project` | type_reference | [project_github_repository_service](../modules/project_github_repository_service.md) | — |
| `test_project_github_repositories_migration` | import | [test_project_github_repositories_migration](../modules/test_project_github_repositories_migration.md) | — |
