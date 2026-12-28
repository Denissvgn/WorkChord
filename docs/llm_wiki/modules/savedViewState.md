# savedViewState Module

**Path:** `frontend/src/utils/savedViewState.ts`

## Description

Compares effective saved-view filters and ordering against current defaults, treating label selections as sets. This supports explicit modified-state disclosure instead of implying that local filters are saved or shared.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../components/tasks/TaskFiltersBar` | `TaskFilters` | Declaration | erased |
| `../types/savedView` | `SavedView` | Declaration | erased |
| `./taskFilterDefaults` | `defaultFilters` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `filterSignature`, `ownsSavedView`, `savedViewFilters`, `savedViewModified` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/TaskFiltersBar.tsx"]
    n1["frontend/src/components/tasks/useSavedViewManager.tsx"]
    n2["frontend/src/components/triage/useTriageSavedView.tsx"]
    n3["frontend/src/types/savedView.ts"]
    n4["frontend/src/utils/savedViewState.test.ts"]
    n5["frontend/src/utils/savedViewState.ts"]
    n6["frontend/src/utils/taskFilterDefaults.ts"]
    n0 --> n6
    n1 --> n0
    n1 --> n3
    n1 --> n5
    n2 --> n3
    n2 --> n5
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n5 --> n0
    n5 --> n3
    n5 --> n6
    n6 --> n0
    click n0 "../modules/TaskFiltersBar.md"
    click n1 "../modules/useSavedViewManager.md"
    click n2 "../modules/useTriageSavedView.md"
    click n3 "../modules/savedView.md"
    click n4 "../modules/savedViewState.test.md"
    click n5 "../modules/savedViewState.md"
    click n6 "../modules/taskFilterDefaults.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [useSavedViewManager](../modules/useSavedViewManager.md) |
| Inbound | [useTriageSavedView](../modules/useTriageSavedView.md) |
| Inbound | [savedViewState.test](../modules/savedViewState.test.md) |
| Outbound | [TaskFiltersBar](../modules/TaskFiltersBar.md) |
| Outbound | [savedView](../modules/savedView.md) |
| Outbound | [taskFilterDefaults](../modules/taskFilterDefaults.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ownsSavedView` | `(view: SavedView, session: { id: number; principal_id?: number \| null } \| null \| undefined)` | — | Whether this session's person, or for a view without an owner this session, made the view. |
| `savedViewFilters` | `(filters: TaskFilters) -> Record<string, unknown>` | — | The filters a saved view stores. |
| `filterSignature` | `(raw: Record<string, unknown> \| TaskFilters)` | — | — |
| `savedViewModified` | `(view: SavedView \| null \| undefined, filters: TaskFilters, sortKey: string, systemFilters: Partial<TaskFilters> = {})` | — | Whether the shown filters or sort differ from the saved view (or from no filters when none is chosen). |
