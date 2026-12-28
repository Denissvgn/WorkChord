# NamedTriageView

**Location:** `frontend/src/components/triage/triageViewList.ts:26`
**Kind:** Interface
**Bases:** —
**Module:** [triageViewList](../modules/triageViewList.md)

## Description

What the link's `view` asks for, and how far the page got with it.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `raw` | `string \| null` | Yes | — | — |
| `after` | `number` | Yes | — | — |
| `phase` | `'none' \| 'pending' \| 'applied' \| 'unavailable'` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["NamedTriageView (frontend/src/components/triage/triageViewList.ts)"]
    n1["nameTriageView (frontend/src/components/triage/triageViewList.ts)"]
    n2["frontend/src/components/triage/useTriageSavedView.tsx"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/triageViewList.md"
    click n1 "../modules/triageViewList.md"
    click n2 "../modules/useTriageSavedView.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [triageViewList](../modules/triageViewList.md) | 0 | `after`, `phase`, `raw` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `nameTriageView` | type_reference | [triageViewList](../modules/triageViewList.md) | — |
| `useTriageSavedView` | import | [useTriageSavedView](../modules/useTriageSavedView.md) | — |
