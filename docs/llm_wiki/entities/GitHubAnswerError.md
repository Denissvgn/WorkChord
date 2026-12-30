# GitHubAnswerError

**Location:** `backend/app/services/github_status_service.py:95`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [github_status_service](../modules/github_status_service.md)

## Description

GitHub answered, but not with what was asked for. Its message holds nothing from the answer.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitHubAnswerError (backend/app/services/github_status_service.py)"]
    n1["ValueError"]
    n2["GitHubStatusService._fetch_pull_request (backend/app/services/github_status_service.py)"]
    n3["GitHubStatusService.fetch_pull_request (backend/app/services/github_status_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/github_status_service.md"
    click n2 "../modules/github_status_service.md"
    click n3 "../modules/github_status_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [github_status_service](../modules/github_status_service.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `GitHubStatusService._fetch_pull_request` | call | [github_status_service](../modules/github_status_service.md) | 1 |
| `GitHubStatusService.fetch_pull_request` | call | [github_status_service](../modules/github_status_service.md) | 1 |
