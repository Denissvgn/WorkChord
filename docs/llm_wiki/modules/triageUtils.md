# triageUtils Module

**Path:** `frontend/src/components/triage/triageUtils.ts`

## Description

_Auto-generated from `frontend/src/components/triage/triageUtils.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `i18n` | — | compiler-dependent |
| `../../types/savedView` | `SavedView` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |
| `../../types/triage` | `TriageItem`, `TriageItemStatus`, `TriageTaskDraftResponse` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AGENT_SOURCE_LABEL_KEYS`, `DEFAULT_TRIAGE_STATE`, `DuplicateActionDefaults`, `SOURCE_LINK_ERROR_CODE`, `TriageLifecycleAction`, `TriageViewState`, `flattenTasks`, `formatDraftDescription`, `formatSuggestionScore`, `getErrorMessage`, `getSourceLinkError`, `isDueSnoozed`, `makeLookup`, `needsDetailsOpen`, `optionalText`, `parseOptionalNumber`, `partialTriageViewNote`, `sameTriageFilters`, `savedViewFiltersFromTriage`, `statusClassName`, `statusLabelKeys`, `statusOptions`, `t`, `toLocalDateTimeInputValue`, `triageFiltersFromSavedView` |
| Constants | `t`, `statusOptions`, `statusLabelKeys`, `DEFAULT_TRIAGE_STATE`, `OPEN_TRIAGE_STATUSES`, `SOURCE_LINK_ERROR_CODE`, `AGENT_SOURCE_LABEL_KEYS` |
| Module calls | `t = bind` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/triage/triageUtils.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/triageUtils.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (15) |
| Outbound | `frontend` (4) |

> All 19 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [TriageViewState](../entities/TriageViewState.md) | Interface | 60 | — | The filters the Triage page holds, in the shape a saved view reads to. |
| [TaskListOption](../entities/TaskListOption.md) | Interface | 185 | — | — |
| [DuplicateActionDefaults](../entities/DuplicateActionDefaults.md) | Interface | 213 | — | — |
| [TriageLifecycleAction](../entities/TriageLifecycleAction.md) | Type alias | 205 | `'accept' \| 'decline' \| 'snooze' \| 'clarify' \| 'duplicate'` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `statusClassName` | `(status: TriageItemStatus)` | — | — |
| `triageFiltersFromSavedView` | `(view: SavedView)` | — | — |
| `savedViewFiltersFromTriage` | `(state: TriageViewState)` | — | The filters a saved Triage view stores; `triageFiltersFromSavedView` reads them back. |
| `sameTriageFilters` | `(left: TriageViewState, right: TriageViewState)` | — | — |
| `partialTriageViewNote` | `(view: SavedView)` | — | The sentence that names what a view holds beyond the page's filters; null when the page shows all of it. |
| `toLocalDateTimeInputValue` | `(date: Date)` | — | — |
| `optionalText` | `(value: string)` | — | — |
| `parseOptionalNumber` | `(value: string)` | — | — |
| `formatSuggestionScore` | `(score: number)` | — | — |
| `formatDraftDescription` | `(draft: TriageTaskDraftResponse)` | — | — |
| `needsDetailsOpen` | `(item: TriageItem)` | — | An open item the server flags as missing project, labels or priority. |
| `isDueSnoozed` | `(item: TriageItem)` | — | — |
| `getSourceLinkError` | `(error: unknown) -> string \| null` | — | The named source-link refusal as one sentence (what is wrong plus the next step), or null for any other error. |
| `getErrorMessage` | `(error: unknown, fallback: string)` | — | — |
| `flattenTasks` | `(tasks: Task[] = [], depth = 0) -> TaskListOption[]` | — | — |
| `makeLookup` | `<T extends { id: number; name: string }>(items: T[])` | — | — |
