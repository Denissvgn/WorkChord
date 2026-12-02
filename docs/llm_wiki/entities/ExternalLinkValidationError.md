# ExternalLinkValidationError

**Location:** `backend/app/services/external_link_service.py:70`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [external_link_service](../modules/external_link_service.md)

## Description

Raised when a provider-specific link cannot be parsed.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ExternalLinkValidationError (backend/app/services/external_link_service.py)"]
    n1["ValueError"]
    n2["backend/app/routers/tasks.py"]
    n3["ExternalLinkService.parse_github_url (backend/app/services/external_link_service.py)"]
    n4["ExternalLinkService.update (backend/app/services/external_link_service.py)"]
    n5["backend/app/services/github_reconciliation_service.py"]
    n6["GitHubStatusService._pr_metadata (backend/app/services/github_status_service.py)"]
    n7["GitHubStatusService._record_fetched (backend/app/services/github_status_service.py)"]
    n8["backend/tests/test_delivery_merge_prerequisites.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/external_link_service.md"
    click n2 "../modules/tasks.md"
    click n3 "../modules/external_link_service.md"
    click n4 "../modules/external_link_service.md"
    click n5 "../modules/github_reconciliation_service.md"
    click n6 "../modules/github_status_service.md"
    click n7 "../modules/github_status_service.md"
    click n8 "../modules/test_delivery_merge_prerequisites.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [external_link_service](../modules/external_link_service.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `tasks` | import | [tasks](../modules/tasks.md) | — |
| `ExternalLinkService.parse_github_url` | call | [external_link_service](../modules/external_link_service.md) | 1 |
| `ExternalLinkService.update` | call | [external_link_service](../modules/external_link_service.md) | 1 |
| `github_reconciliation_service` | import | [github_reconciliation_service](../modules/github_reconciliation_service.md) | — |
| `GitHubStatusService._pr_metadata` | call | [github_status_service](../modules/github_status_service.md) | 2 |
| `GitHubStatusService._record_fetched` | call | [github_status_service](../modules/github_status_service.md) | 1 |
| `test_delivery_merge_prerequisites` | import | [test_delivery_merge_prerequisites](../modules/test_delivery_merge_prerequisites.md) | — |
