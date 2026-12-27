# TaskModelPicker Module

**Path:** `frontend/src/components/team/TaskModelPicker.tsx`

## Description

_Auto-generated from `frontend/src/components/team/TaskModelPicker.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../hooks/useAgentAccess` | `useAgentAccess` | — | compiler-dependent |
| `../../navigation/teamRecords` | `taskReturnHref` | — | compiler-dependent |
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../types/task` | `ModelTask`, `TaskModelOption`, `TaskModelOptions`, `TaskRouting` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorStatus` | — | compiler-dependent |
| `../../utils/protectedQueries` | `protectedQueryRetry` | — | compiler-dependent |
| `../capacity/QuotaReading` | `QuotaReading` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryEmptyState`, `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `../tasks/RoutingCheckNotice` | `RoutingCheckNotice` | — | compiler-dependent |
| `./ModelCardsView` | `ModelCardsView` | — | compiler-dependent |
| `./modelCardsModel` | `taskCardDomain` | — | compiler-dependent |
| `@tanstack/react-query` | `useInfiniteQuery`, `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `i18next` | `TFunction` | Declaration | erased |
| `react` | `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `Link` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TaskModelPicker` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/TaskModelPicker.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/TaskModelPicker.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (3) |
| Outbound | `frontend` (14) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 5 | 0 |

> All 17 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TaskModelPicker` | <pre><code>&#40;&#123; taskId&#44; projectId&#44; onSelect &#125;&#58; &#123;&#10;    taskId&#63;&#58; number&#59; projectId&#63;&#58; number&#59; onSelect&#58; &#40;id&#63;&#58; number&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | — |
