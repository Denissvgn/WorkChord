# github Module

**Path:** `backend/app/models/github.py`

## Description

GitHub integration models.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `Base` |
| `app.utils.time` | `UTCDateTime`, `utc_now` |
| `datetime` | `datetime` |
| `sqlalchemy` | `Boolean`, `CheckConstraint`, `ForeignKey`, `Index`, `Integer`, `String`, `Text` |
| `sqlalchemy.orm` | `Mapped`, `mapped_column` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/database.py"]
    n1["backend/app/models/__init__.py"]
    n2["backend/app/models/github.py"]
    n3["backend/app/services/delivery_merge_gate.py"]
    n4["backend/app/services/github_status_automation_service.py"]
    n5["backend/app/services/project_github_repository_service.py"]
    n6["backend/app/utils/time.py"]
    n7["backend/tests/migrations/test_project_github_repositories_migration.py"]
    n8["backend/tests/test_closed_acceptance_record.py"]
    n9["backend/tests/test_live_attempt_updates.py"]
    n1 --> n2
    n2 --> n0
    n2 --> n6
    n3 --> n2
    n4 --> n2
    n5 --> n2
    n7 --> n2
    n7 --> n6
    n8 --> n2
    n8 --> n4
    n9 --> n2
    n9 --> n6
    click n0 "../modules/app_database.md"
    click n1 "../modules/models___init__.md"
    click n2 "../modules/models_github.md"
    click n3 "../modules/delivery_merge_gate.md"
    click n4 "../modules/github_status_automation_service.md"
    click n5 "../modules/project_github_repository_service.md"
    click n6 "../modules/time.md"
    click n7 "../modules/test_project_github_repositories_migration.md"
    click n8 "../modules/test_closed_acceptance_record.md"
    click n9 "../modules/test_live_attempt_updates.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [models___init__](../modules/models___init__.md) |
| Inbound | [delivery_merge_gate](../modules/delivery_merge_gate.md) |
| Inbound | [github_status_automation_service](../modules/github_status_automation_service.md) |
| Inbound | [project_github_repository_service](../modules/project_github_repository_service.md) |
| Inbound | [test_project_github_repositories_migration](../modules/test_project_github_repositories_migration.md) |
| Inbound | [test_closed_acceptance_record](../modules/test_closed_acceptance_record.md) |
| Inbound | [test_live_attempt_updates](../modules/test_live_attempt_updates.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [GitHubStatusAutomationRule](../entities/models_github_GitHubStatusAutomationRule.md) | 23 | `Base` | Opt-in rule that maps GitHub PR activity to task status changes. |
| [ProjectGitHubRepository](../entities/ProjectGitHubRepository.md) | 73 | `Base` | A GitHub repository whose published releases ship this project's releases. |
