# triageViewList Module

**Path:** `frontend/src/components/triage/triageViewList.ts`

## Description

_Auto-generated from `frontend/src/components/triage/triageViewList.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/savedViewService` | `savedViewService` | — | compiler-dependent |
| `../../types/savedView` | `SavedView` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `NamedTriageView`, `TRIAGE_VIEWS_KEY`, `nameTriageView`, `readTriageViews`, `triageViewReadStart`, `triageViewReads` |
| Constants | `TRIAGE_VIEWS_KEY`, `readStarts` |
| Module calls | `readStarts = WeakMap` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/triage/triageViewList.ts"]
    n1["frontend/src/components/triage/useTriageSavedView.tsx"]
    n2["frontend/src/services/savedViewService.ts"]
    n3["frontend/src/types/savedView.ts"]
    n0 --> n2
    n0 --> n3
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n2 --> n3
    click n0 "../modules/triageViewList.md"
    click n1 "../modules/useTriageSavedView.md"
    click n2 "../modules/savedViewService.md"
    click n3 "../modules/savedView.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [useTriageSavedView](../modules/useTriageSavedView.md) |
| Outbound | [savedViewService](../modules/savedViewService.md) |
| Outbound | [savedView](../modules/savedView.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [NamedTriageView](../entities/NamedTriageView.md) | Interface | 26 | — | What the link's `view` asks for, and how far the page got with it. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `readTriageViews` | *(async)* `()` | — | — |
| `triageViewReads` | `()` | — | How many list reads have started; a link names a view after this many. |
| `triageViewReadStart` | `(views: SavedView[] \| undefined)` | — | When the read that brought this list started; 0 for a list no read brought. |
| `nameTriageView` | `(raw: string \| null) -> NamedTriageView` | — | — |
