# ReleasePublicationResult

**Location:** `backend/app/services/release_service.py:35`
**Kind:** Class
**Bases:** —
**Module:** [release_service](../modules/release_service.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

What recording a published GitHub release did to one WorkChord release.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `release` | `Release` | *required* | — |
| `shipped` | `bool` | *required* | — |
| `link_created` | `bool` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleasePublicationResult (backend/app/services/release_service.py)"]
    n1["ReleaseService.record_github_publication (backend/app/services/release_service.py)"]
    n1 --> n0
    click n0 "../modules/release_service.md"
    click n1 "../modules/release_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [release_service](../modules/release_service.md) | 0 | `link_created`, `release`, `shipped` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ReleaseService.record_github_publication` | call | [release_service](../modules/release_service.md) | 1 |
| `ReleaseService.record_github_publication` | type_reference | [release_service](../modules/release_service.md) | — |
