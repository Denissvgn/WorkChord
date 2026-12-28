# useSavedViewManager Module

**Path:** `frontend/src/components/tasks/useSavedViewManager.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/useSavedViewManager.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `i18n` | — | compiler-dependent |
| `../../i18n/seedDisplay` | `savedViewDisplay` | — | compiler-dependent |
| `../../services/savedViewService` | `savedViewService` | — | compiler-dependent |
| `../../services/sessionService` | `sessionService` | — | compiler-dependent |
| `../../types/savedView` | `SavedView` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../../utils/savedViewState` | `savedViewFilters`, `savedViewModified`, `ownsSavedView` | — | compiler-dependent |
| `./SavedViewDialogs` | `EditableScope` | Specifier | compiler-dependent |
| `./SavedViewDialogs` | `DeleteViewDialog`, `SaveViewDialog` | — | compiler-dependent |
| `./TaskFiltersBar` | `TaskFilters` | Declaration | erased |
| `./TaskList` | `SortKey` | Declaration | erased |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `react` | `FormEvent` | Declaration | erased |
| `react` | `useMemo`, `useRef`, `useState` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `SavedViewManager`, `useSavedViewManager` |
| Constants | `t` |
| Module calls | `t = bind` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/SavedViewDialogs.tsx"]
    n1["frontend/src/components/tasks/TaskFiltersBar.tsx"]
    n2["frontend/src/components/tasks/TaskList.tsx"]
    n3["frontend/src/components/tasks/useSavedViewManager.tsx"]
    n4["frontend/src/i18n/i18n.ts"]
    n5["frontend/src/i18n/seedDisplay.ts"]
    n6["frontend/src/pages/TasksPage.tsx"]
    n7["frontend/src/services/savedViewService.ts"]
    n8["frontend/src/services/sessionService.ts"]
    n9["frontend/src/types/savedView.ts"]
    n10["frontend/src/utils/apiError.ts"]
    n11["frontend/src/utils/savedViewState.ts"]
    n0 --> n4
    n0 --> n9
    n1 --> n5
    n2 --> n1
    n2 --> n10
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n7
    n3 --> n8
    n3 --> n9
    n3 --> n10
    n3 --> n11
    n5 --> n4
    n5 --> n9
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n5
    n6 --> n7
    n6 --> n9
    n7 --> n9
    n10 --> n4
    n11 --> n1
    n11 --> n9
    click n0 "../modules/SavedViewDialogs.md"
    click n1 "../modules/TaskFiltersBar.md"
    click n2 "../modules/TaskList.md"
    click n3 "../modules/useSavedViewManager.md"
    click n4 "../modules/i18n.md"
    click n5 "../modules/seedDisplay.md"
    click n6 "../modules/TasksPage.md"
    click n7 "../modules/savedViewService.md"
    click n8 "../modules/sessionService.md"
    click n9 "../modules/savedView.md"
    click n10 "../modules/apiError.md"
    click n11 "../modules/savedViewState.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TasksPage](../modules/TasksPage.md) |
| Outbound | [SavedViewDialogs](../modules/SavedViewDialogs.md) |
| Outbound | [TaskFiltersBar](../modules/TaskFiltersBar.md) |
| Outbound | [TaskList](../modules/TaskList.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [seedDisplay](../modules/seedDisplay.md) |
| Outbound | [savedViewService](../modules/savedViewService.md) |
| Outbound | [sessionService](../modules/sessionService.md) |
| Outbound | [savedView](../modules/savedView.md) |
| Outbound | [apiError](../modules/apiError.md) |
| Outbound | [savedViewState](../modules/savedViewState.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [SavedViewManagerOptions](../entities/SavedViewManagerOptions.md) | Interface | 20 | — | — |
| [FormMode](../entities/FormMode.md) | Type alias | 18 | `'create' \| 'duplicate'` | — |
| [SavedViewManager](../entities/SavedViewManager.md) | Type alias | 291 | `ReturnType<typeof useSavedViewManager>` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useSavedViewManager` | <pre><code>&#40;&#123;&#10;    filters&#44;&#10;    sortKey&#44;&#10;    systemFilters&#44;&#10;    selectedViewId&#44;&#10;    onSelectedViewIdChange&#44;&#10;    onApplyView&#44;&#10;&#125;&#58; SavedViewManagerOptions&#41;</code></pre> | — | The saved views of the Tasks page and what can be done with the one shown: choose, save as, |
