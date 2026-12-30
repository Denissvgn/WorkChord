# merge Module

**Path:** `backend/tests/support/merge.py`

## Description

Record a provider-confirmed merge of a task's pull requests, so its review can accept it.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `internal_authority` |
| `app.models.agent` | `AgentRun` |
| `app.services.github_reconciliation_service` | `GitHubReconciliationService` |
| `app.utils.github_links` | `commit_url_sha`, `pull_request_key` |
| `sqlalchemy` | `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/support/merge.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/merge.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (8) |
| Outbound | `backend` (4) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `record_verified_merge` | *(async)* `(db, task_id, *, base = 'main', head = None)` | — | Mark each linked pull request merged into ``base`` at its latest submitted commit, as an observation would. |
