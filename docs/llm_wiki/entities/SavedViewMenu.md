# SavedViewMenu

**Location:** `frontend/src/components/tasks/SavedViewsControl.tsx:19`
**Kind:** Interface
**Bases:** —
**Module:** [SavedViewsControl](../modules/SavedViewsControl.md)

## Description

What the picker needs from a page's saved views: the list, the one shown and the actions on it.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `savedViews` | `SavedView[]` | Yes | — | — |
| `selectedView` | `SavedView \| null` | Yes | — | — |
| `modified` | `boolean` | Yes | — | — |
| `canMutateSelected` | `boolean` | Yes | — | — |
| `isLoading` | `boolean` | Yes | — | — |
| `loadError` | `Error \| null` | Yes | — | — |
| `retryLoad` | `() => void` | Yes | — | — |
| `isSaving` | `boolean` | Yes | — | — |
| `isDeleting` | `boolean` | Yes | — | — |
| `chooseView` | `(viewId: number \| null) => void` | Yes | — | — |
| `openSaveAs` | `() => void` | Yes | — | — |
| `saveChanges` | `() => void \| Promise<void>` | Yes | — | — |
| `openDuplicate` | `() => void` | No | — | — |
| `requestDelete` | `() => void` | Yes | — | — |
| `resetView` | `() => void` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SavedViewMenu (frontend/src/components/tasks/SavedViewsControl.tsx)"]
    n1["SavedViewPicker (frontend/src/components/tasks/SavedViewsControl.tsx)"]
    n2["frontend/src/components/triage/useTriageSavedView.tsx"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/SavedViewsControl.md"
    click n1 "../modules/SavedViewsControl.md"
    click n2 "../modules/useTriageSavedView.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [SavedViewsControl](../modules/SavedViewsControl.md) | 0 | `canMutateSelected`, `chooseView`, `isDeleting`, `isLoading`, `isSaving`, `loadError`, `modified`, `openDuplicate`, `openSaveAs`, `requestDelete`, `resetView`, `retryLoad` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `SavedViewPicker` | type_reference | [SavedViewsControl](../modules/SavedViewsControl.md) | — |
| `useTriageSavedView` | import | [useTriageSavedView](../modules/useTriageSavedView.md) | — |
