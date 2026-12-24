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
    n0["backend/app/authority.py"]
    n1["backend/app/models/agent.py"]
    n2["backend/app/services/github_reconciliation_service.py"]
    n3["backend/app/utils/github_links.py"]
    n4["backend/tests/support/merge.py"]
    n5["backend/tests/test_delivery_prerequisite_tools.py"]
    n6["backend/tests/test_release_disconnected_work.py"]
    n7["backend/tests/test_release_review_verdicts.py"]
    n8["backend/tests/test_review_provenance_transports.py"]
    n9["backend/tests/test_reviewer_feasibility.py"]
    n10["backend/tests/test_scoped_review_evidence.py"]
    n11["backend/tests/test_task_replacement.py"]
    n0 --> n1
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n5 --> n4
    n6 --> n1
    n6 --> n4
    n6 --> n9
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n4
    n7 --> n5
    n7 --> n8
    n7 --> n10
    n8 --> n1
    n8 --> n4
    n9 --> n1
    n9 --> n2
    n9 --> n4
    n9 --> n8
    n10 --> n0
    n10 --> n1
    n10 --> n4
    n11 --> n0
    n11 --> n1
    n11 --> n4
    n11 --> n8
    n11 --> n10
    click n0 "../modules/app_authority.md"
    click n1 "../modules/models_agent.md"
    click n2 "../modules/github_reconciliation_service.md"
    click n3 "../modules/github_links.md"
    click n4 "../modules/merge.md"
    click n5 "../modules/test_delivery_prerequisite_tools.md"
    click n6 "../modules/test_release_disconnected_work.md"
    click n7 "../modules/test_release_review_verdicts.md"
    click n8 "../modules/test_review_provenance_transports.md"
    click n9 "../modules/test_reviewer_feasibility.md"
    click n10 "../modules/test_scoped_review_evidence.md"
    click n11 "../modules/test_task_replacement.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_delivery_prerequisite_tools](../modules/test_delivery_prerequisite_tools.md) |
| Inbound | [test_release_disconnected_work](../modules/test_release_disconnected_work.md) |
| Inbound | [test_release_review_verdicts](../modules/test_release_review_verdicts.md) |
| Inbound | [test_review_provenance_transports](../modules/test_review_provenance_transports.md) |
| Inbound | [test_reviewer_feasibility](../modules/test_reviewer_feasibility.md) |
| Inbound | [test_scoped_review_evidence](../modules/test_scoped_review_evidence.md) |
| Inbound | [test_task_replacement](../modules/test_task_replacement.md) |
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [github_reconciliation_service](../modules/github_reconciliation_service.md) |
| Outbound | [github_links](../modules/github_links.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `record_verified_merge` | *(async)* `(db, task_id, *, base = 'main', head = None)` | — | Mark each linked pull request merged into ``base`` at its latest submitted commit, as an observation would. |
