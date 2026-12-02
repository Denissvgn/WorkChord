# ReleaseArchiveRequest

**Location:** `frontend/src/types/release.ts:57`
**Kind:** Interface
**Bases:** —
**Module:** [types_release](../modules/types_release.md)

## Description

_Auto-generated from `ReleaseArchiveRequest` in `frontend/src/types/release.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `reason` | `string` | Yes | — | — |
| `superseded_by_release_id` | `number \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseArchiveRequest (frontend/src/types/release.ts)"]
    n1["frontend/src/services/releaseService.ts"]
    n1 --> n0
    click n0 "../modules/types_release.md"
    click n1 "../modules/releaseService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_release](../modules/types_release.md) | 0 | `reason`, `superseded_by_release_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `releaseService` | import | [releaseService](../modules/releaseService.md) | — |
