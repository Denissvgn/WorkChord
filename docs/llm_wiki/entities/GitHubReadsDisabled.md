# GitHubReadsDisabled

**Location:** `backend/app/services/github_status_service.py:137`
**Kind:** Class
**Bases:** `PlanningConflict`
**Module:** [github_status_service](../modules/github_status_service.md)

## Description

A read was refused before any request, because this server is not set up to read GitHub.

It is neither an ``httpx`` error nor a ``ValueError``, so no caller can mistake it for an
outage or for evidence that failed a check.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(reads: Optional[GitHubReads])` | — | — |
| `cause` | `() -> str` | `@property` | demo, off, or unreadable where the saved settings cannot be read. |
| `explanation` | `() -> str` | `@property` | Why a pull request stays as last observed, for a text that cannot recommend a read. |
| `detail` | `() -> dict[str, Any]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitHubReadsDisabled (backend/app/services/github_status_service.py)"]
    n1["PlanningConflict (backend/app/commands.py)"]
    n2["_refusal (backend/app/services/github_status_service.py)"]
    n3["github_reads_refusal (backend/app/services/github_status_service.py)"]
    n4["backend/app/services/review_provenance.py"]
    n5["backend/tests/test_delivery_time_catch_up.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/github_status_service.md"
    click n1 "../modules/commands.md"
    click n2 "../modules/github_status_service.md"
    click n3 "../modules/github_status_service.md"
    click n4 "../modules/review_provenance.md"
    click n5 "../modules/test_delivery_time_catch_up.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [github_status_service](../modules/github_status_service.md) | 4 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `PlanningConflict` | [commands](../modules/commands.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_refusal` | call | [github_status_service](../modules/github_status_service.md) | 1 |
| `_refusal` | type_reference | [github_status_service](../modules/github_status_service.md) | — |
| `github_reads_refusal` | type_reference | [github_status_service](../modules/github_status_service.md) | — |
| `review_provenance` | import | [review_provenance](../modules/review_provenance.md) | — |
| `test_delivery_time_catch_up` | import | [test_delivery_time_catch_up](../modules/test_delivery_time_catch_up.md) | — |
