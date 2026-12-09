# ReleaseRefusal

**Location:** `backend/app/services/release_service.py:43`
**Kind:** Class
**Bases:** `PlanningConflict`
**Module:** [release_service](../modules/release_service.md)

## Description

An explicit, machine-readable refusal of a release move, archive or lookup.

Nothing has changed when it is raised. ``status`` is the HTTP status REST
answers with; MCP returns the same ``detail()`` payload.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(code: str, message: str, *, status: int = 409, **details: Any)` | — | — |
| `detail` | `() -> dict[str, Any]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseRefusal (backend/app/services/release_service.py)"]
    n1["PlanningConflict (backend/app/commands.py)"]
    n2["backend/app/routers/github.py"]
    n3["_release_refusal (backend/app/routers/projects.py)"]
    n4["backend/app/services/github_webhook_service.py"]
    n5["ProjectGitHubRepositoryService.replace_for_project (backend/app/services/project_github_repository_service.py)"]
    n6["ReleaseService._assess_move (backend/app/services/release_service.py)"]
    n7["ReleaseService._refuse_duplicate_eligible_version (backend/app/services/release_service.py)"]
    n8["ReleaseService.archive (backend/app/services/release_service.py)"]
    n9["ReleaseService.check_move (backend/app/services/release_service.py)"]
    n10["ReleaseService.find_eligible_by_version (backend/app/services/release_service.py)"]
    n11["ReleaseService.move (backend/app/services/release_service.py)"]
    n12["ReleaseService.record_github_publication (backend/app/services/release_service.py)"]
    n13["ReleaseService.update (backend/app/services/release_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/release_service.md"
    click n1 "../modules/commands.md"
    click n2 "../modules/routers_github.md"
    click n3 "../modules/projects.md"
    click n4 "../modules/github_webhook_service.md"
    click n5 "../modules/project_github_repository_service.md"
    click n6 "../modules/release_service.md"
    click n7 "../modules/release_service.md"
    click n8 "../modules/release_service.md"
    click n9 "../modules/release_service.md"
    click n10 "../modules/release_service.md"
    click n11 "../modules/release_service.md"
    click n12 "../modules/release_service.md"
    click n13 "../modules/release_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [release_service](../modules/release_service.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `PlanningConflict` | [commands](../modules/commands.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `github` | import | [routers_github](../modules/routers_github.md) | — |
| `_release_refusal` | type_reference | [projects](../modules/projects.md) | — |
| `github_webhook_service` | import | [github_webhook_service](../modules/github_webhook_service.md) | — |
| `ProjectGitHubRepositoryService.replace_for_project` | call | [project_github_repository_service](../modules/project_github_repository_service.md) | 3 |
| `ReleaseService._assess_move` | call | [release_service](../modules/release_service.md) | 6 |
| `ReleaseService._refuse_duplicate_eligible_version` | call | [release_service](../modules/release_service.md) | 1 |
| `ReleaseService.archive` | call | [release_service](../modules/release_service.md) | 5 |
| `ReleaseService.check_move` | call | [release_service](../modules/release_service.md) | 2 |
| `ReleaseService.find_eligible_by_version` | call | [release_service](../modules/release_service.md) | 4 |
| `ReleaseService.move` | call | [release_service](../modules/release_service.md) | 1 |
| `ReleaseService.record_github_publication` | call | [release_service](../modules/release_service.md) | 2 |
| `ReleaseService.update` | call | [release_service](../modules/release_service.md) | 1 |

> References: showing 12 of 14 logical references; 2 omitted by the 12-row generated summary limit.
