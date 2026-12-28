# useTriageSavedView Module

**Path:** `frontend/src/components/triage/useTriageSavedView.tsx`

## Description

_Auto-generated from `frontend/src/components/triage/useTriageSavedView.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/identityContext` | `useIdentity` | — | compiler-dependent |
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../i18n/seedDisplay` | `savedViewDisplay` | — | compiler-dependent |
| `../../services/savedViewService` | `savedViewService` | — | compiler-dependent |
| `../../services/sessionService` | `sessionService` | — | compiler-dependent |
| `../../types/savedView` | `SavedView` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage`, `getApiErrorStatus` | — | compiler-dependent |
| `../../utils/savedViewState` | `ownsSavedView` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/DisabledControl` | `DisabledControl` | — | compiler-dependent |
| `../tasks/SavedViewDialogs` | `DeleteViewDialog`, `SaveViewDialog` | — | compiler-dependent |
| `../tasks/SavedViewsControl` | `SavedViewMenu` | Specifier | compiler-dependent |
| `../tasks/SavedViewsControl` | `SavedViewPicker` | — | compiler-dependent |
| `./TriageViewMessages` | `TriageViewStatus` | Specifier | compiler-dependent |
| `./TriageViewMessages` | `TriageViewMeta`, `TriageViewNotices` | — | compiler-dependent |
| `./triageUtils` | `TriageViewState` | Specifier | compiler-dependent |
| `./triageUtils` | `DEFAULT_TRIAGE_STATE`, `partialTriageViewNote`, `sameTriageFilters`, `savedViewFiltersFromTriage`, `triageFiltersFromSavedView` | — | compiler-dependent |
| `./triageViewDraft` | `readTriageViewDraft`, `removeTriageViewDraft`, `writeTriageViewDraft` | — | compiler-dependent |
| `./triageViewList` | `NamedTriageView` | Specifier | compiler-dependent |
| `./triageViewList` | `nameTriageView`, `readTriageViews`, `TRIAGE_VIEWS_KEY`, `triageViewReads`, `triageViewReadStart` | — | compiler-dependent |
| `./useFocusAfterRender` | `useFocusAfterRender` | — | compiler-dependent |
| `./useViewAddress` | `useViewAddress` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `react` | `FormEvent` | Specifier | compiler-dependent |
| `react` | `useCallback`, `useEffect`, `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `useSearchParams` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `useTriageSavedView` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/triage/useTriageSavedView.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/useTriageSavedView.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (1) |
| Outbound | `frontend` (18) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

> All 19 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useTriageSavedView` | `()` | — | The filters of the Triage page and the saved views over them: the view named by the link, the |
