# triageUtils.test Module

**Path:** `frontend/src/components/triage/triageUtils.test.ts`

## Description

_Auto-generated from `frontend/src/components/triage/triageUtils.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/savedView` | `SavedView` | Declaration | erased |
| `./triageUtils` | `TriageViewState` | Specifier | compiler-dependent |
| `./triageUtils` | `DEFAULT_TRIAGE_STATE`, `savedViewFiltersFromTriage`, `triageFiltersFromSavedView` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `stored` |
| Module calls | `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/triage/triageUtils.test.ts"]
    n1["frontend/src/components/triage/triageUtils.ts"]
    n2["frontend/src/types/savedView.ts"]
    n0 --> n1
    n0 --> n2
    n1 --> n2
    click n0 "../modules/triageUtils.test.md"
    click n1 "../modules/triageUtils.md"
    click n2 "../modules/savedView.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [triageUtils](../modules/triageUtils.md) |
| Outbound | [savedView](../modules/savedView.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |
