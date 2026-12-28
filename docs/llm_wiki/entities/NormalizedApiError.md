# NormalizedApiError

**Location:** `frontend/src/utils/apiError.ts:14`
**Kind:** Interface
**Bases:** —
**Module:** [apiError](../modules/apiError.md)

## Description

_Auto-generated from `NormalizedApiError` in `frontend/src/utils/apiError.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `kind` | `ApiErrorKind` | Yes | — | — |
| `status` | `number` | No | — | — |
| `code` | `string` | No | — | — |
| `message` | `string` | Yes | — | — |
| `fieldErrors` | `ApiFieldError[]` | Yes | — | — |
| `details` | `unknown` | No | — | — |
| `serverMessage` | `string` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["NormalizedApiError (frontend/src/utils/apiError.ts)"]
    n1["normalizeApiError (frontend/src/utils/apiError.ts)"]
    n1 --> n0
    click n0 "../modules/apiError.md"
    click n1 "../modules/apiError.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [apiError](../modules/apiError.md) | 0 | `code`, `details`, `fieldErrors`, `kind`, `message`, `serverMessage`, `status` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `normalizeApiError` | type_reference | [apiError](../modules/apiError.md) | — |
