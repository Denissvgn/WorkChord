# TriageViewState

**Location:** `frontend/src/components/triage/triageUtils.ts:60`
**Kind:** Interface
**Bases:** —
**Module:** [triageUtils](../modules/triageUtils.md)

## Description

The filters the Triage page holds, in the shape a saved view reads to.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `active` | `boolean` | Yes | — | — |
| `status` | `TriageItemStatus \| ''` | Yes | — | — |
| `q` | `string` | Yes | — | — |
| `source` | `string` | Yes | — | — |
| `label` | `string` | Yes | — | — |
| `needsDetails` | `boolean` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TriageViewState (frontend/src/components/triage/triageUtils.ts)"]
    n1["frontend/src/components/triage/triageUtils.test.ts"]
    n2["sameTriageFilters (frontend/src/components/triage/triageUtils.ts)"]
    n3["savedViewFiltersFromTriage (frontend/src/components/triage/triageUtils.ts)"]
    n4["frontend/src/components/triage/triageViewDraft.ts"]
    n5["frontend/src/components/triage/useTriageSavedView.tsx"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/triageUtils.md"
    click n1 "../modules/triageUtils.test.md"
    click n2 "../modules/triageUtils.md"
    click n3 "../modules/triageUtils.md"
    click n4 "../modules/triageViewDraft.md"
    click n5 "../modules/useTriageSavedView.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [triageUtils](../modules/triageUtils.md) | 0 | `active`, `label`, `needsDetails`, `q`, `source`, `status` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `triageUtils.test` | import | [triageUtils.test](../modules/triageUtils.test.md) | — |
| `sameTriageFilters` | type_reference | [triageUtils](../modules/triageUtils.md) | — |
| `savedViewFiltersFromTriage` | type_reference | [triageUtils](../modules/triageUtils.md) | — |
| `triageViewDraft` | import | [triageViewDraft](../modules/triageViewDraft.md) | — |
| `useTriageSavedView` | import | [useTriageSavedView](../modules/useTriageSavedView.md) | — |
