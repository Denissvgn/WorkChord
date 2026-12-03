# test_project_github_repositories_migration Module

**Path:** `backend/tests/migrations/test_project_github_repositories_migration.py`

## Description

The repository mapping table upgrades a populated database, enforces one project per repository, and rolls back.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `command` |
| `app.models.github` | `ProjectGitHubRepository` |
| `app.models.project` | `Project` |
| `app.services.upgrade_service` | `alembic_config` |
| `app.utils.time` | `utc_now` |
| `importlib` | `importlib` |
| `pytest` | `pytest` |
| `sqlalchemy` | `create_engine`, `inspect`, `select` |
| `sqlalchemy.exc` | `IntegrityError` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/github.py"]
    n1["backend/app/models/project.py"]
    n2["backend/app/services/upgrade_service.py"]
    n3["backend/app/utils/time.py"]
    n4["backend/tests/migrations/test_project_github_repositories_migration.py"]
    n0 --> n3
    n1 --> n3
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    click n0 "../modules/models_github.md"
    click n1 "../modules/models_project.md"
    click n2 "../modules/upgrade_service.md"
    click n3 "../modules/time.md"
    click n4 "../modules/test_project_github_repositories_migration.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_github](../modules/models_github.md) |
| Outbound | [models_project](../modules/models_project.md) |
| Outbound | [upgrade_service](../modules/upgrade_service.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_repository_mapping_upgrades_enforces_one_project_per_repository_and_rolls_back` | `(dialect, request, tmp_path, configure_database)` | `@pytest.mark.parametrize('dialect', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network])])` | — |
