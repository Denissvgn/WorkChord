# QueryErrorStateProps

**Location:** `frontend/src/components/feedback/QueryState.tsx:15`
**Kind:** Interface
**Bases:** `SharedStateProps`
**Module:** [QueryState](../modules/QueryState.md)

## Description

_Auto-generated from `QueryErrorStateProps` in `frontend/src/components/feedback/QueryState.tsx`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `children` | `ReactNode` | No | — | — |
| `error` | `unknown` | No | — | — |
| `fallback` | `string` | No | — | — |
| `headingLevel` | `2 \| 3` | No | — | — |
| `isRetrying` | `boolean` | No | — | — |
| `keepRetryFocus` | `boolean` | No | — | — |
| `message` | `string` | No | — | — |
| `onRetry` | `() => void` | No | — | — |
| `retryButtonRef` | `Ref<HTMLButtonElement>` | No | — | — |
| `retryLabel` | `string` | No | — | — |
| `title` | `string` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QueryErrorStateProps (frontend/src/components/feedback/QueryState.tsx)"]
    n1["SharedStateProps (frontend/src/components/feedback/QueryState.tsx)"]
    n2["QueryErrorState (frontend/src/components/feedback/QueryState.tsx)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/QueryState.md"
    click n1 "../modules/QueryState.md"
    click n2 "../modules/QueryState.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [QueryState](../modules/QueryState.md) | 0 | `children`, `error`, `fallback`, `headingLevel`, `isRetrying`, `keepRetryFocus`, `message`, `onRetry`, `retryButtonRef`, `retryLabel`, `title` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `SharedStateProps` | [QueryState](../modules/QueryState.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `QueryErrorState` | type_reference | [QueryState](../modules/QueryState.md) | — |
