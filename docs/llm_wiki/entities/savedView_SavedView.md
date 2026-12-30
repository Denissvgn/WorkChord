# SavedView

**Location:** `frontend/src/types/savedView.ts:4`
**Kind:** Interface
**Bases:** —
**Module:** [savedView](../modules/savedView.md)

## Description

_Auto-generated from `SavedView` in `frontend/src/types/savedView.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `name` | `string` | Yes | — | — |
| `description` | `string \| null` | No | — | — |
| `seed_key` | `string \| null` | No | — | — |
| `view_type` | `SavedViewType` | Yes | — | — |
| `scope` | `SavedViewScope` | Yes | — | — |
| `filters_json` | `Record<string, unknown>` | Yes | — | — |
| `sort_json` | `Record<string, unknown>` | Yes | — | — |
| `columns_json` | `Record<string, unknown>` | Yes | — | — |
| `created_by_session_id` | `number \| null` | No | — | — |
| `schema_version` | `number` | Yes | — | — |
| `metric_migration_note` | `string \| null` | No | — | — |
| `owner_principal_id` | `number \| null` | No | — | — |
| `is_valid` | `boolean` | Yes | — | — |
| `invalid_reason` | `string \| null` | No | — | — |
| `created_at` | `string` | Yes | — | — |
| `updated_at` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SavedView (frontend/src/types/savedView.ts)"]
    n1["frontend/src/components/layout/CommandMenu.tsx"]
    n2["SavedViewPicker (frontend/src/components/tasks/SavedViewsControl.tsx)"]
    n3["useSavedViewManager (frontend/src/components/tasks/useSavedViewManager.tsx)"]
    n4["frontend/src/components/triage/triageUtils.test.ts"]
    n5["partialTriageViewNote (frontend/src/components/triage/triageUtils.ts)"]
    n6["triageFiltersFromSavedView (frontend/src/components/triage/triageUtils.ts)"]
    n7["triageViewReadStart (frontend/src/components/triage/triageViewList.ts)"]
    n8["frontend/src/components/triage/useTriageSavedView.tsx"]
    n9["filtersFromSavedView (frontend/src/features/savedViews/taskViewState.ts)"]
    n10["sortKeyFromSavedView (frontend/src/features/savedViews/taskViewState.ts)"]
    n11["frontend/src/i18n/seedDisplay.test.ts"]
    n12["savedViewDisplay (frontend/src/i18n/seedDisplay.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/savedView.md"
    click n1 "../modules/CommandMenu.md"
    click n2 "../modules/SavedViewsControl.md"
    click n3 "../modules/useSavedViewManager.md"
    click n4 "../modules/triageUtils.test.md"
    click n5 "../modules/triageUtils.md"
    click n6 "../modules/triageUtils.md"
    click n7 "../modules/triageViewList.md"
    click n8 "../modules/useTriageSavedView.md"
    click n9 "../modules/taskViewState.md"
    click n10 "../modules/taskViewState.md"
    click n11 "../modules/seedDisplay.test.md"
    click n12 "../modules/seedDisplay.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [savedView](../modules/savedView.md) | 0 | `columns_json`, `created_at`, `created_by_session_id`, `description`, `filters_json`, `id`, `invalid_reason`, `is_valid`, `metric_migration_note`, `name`, `owner_principal_id`, `schema_version` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `CommandMenu` | import | [CommandMenu](../modules/CommandMenu.md) | — |
| `SavedViewPicker` | type_reference | [SavedViewsControl](../modules/SavedViewsControl.md) | — |
| `useSavedViewManager` | type_reference | [useSavedViewManager](../modules/useSavedViewManager.md) | — |
| `triageUtils.test` | import | [triageUtils.test](../modules/triageUtils.test.md) | — |
| `partialTriageViewNote` | type_reference | [triageUtils](../modules/triageUtils.md) | — |
| `triageFiltersFromSavedView` | type_reference | [triageUtils](../modules/triageUtils.md) | — |
| `triageViewReadStart` | type_reference | [triageViewList](../modules/triageViewList.md) | — |
| `useTriageSavedView` | import | [useTriageSavedView](../modules/useTriageSavedView.md) | — |
| `filtersFromSavedView` | type_reference | [taskViewState](../modules/taskViewState.md) | — |
| `sortKeyFromSavedView` | type_reference | [taskViewState](../modules/taskViewState.md) | — |
| `seedDisplay.test` | import | [seedDisplay.test](../modules/seedDisplay.test.md) | — |
| `savedViewDisplay` | type_reference | [seedDisplay](../modules/seedDisplay.md) | — |

> References: showing 12 of 22 logical references; 10 omitted by the 12-row generated summary limit.
