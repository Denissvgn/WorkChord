# PlanPage.test Module

**Path:** `frontend/src/pages/PlanPage.test.tsx`

## Description

_Auto-generated from `frontend/src/pages/PlanPage.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../features/scope/scopeStore` | `useScopeStore` | — | compiler-dependent |
| `../features/scope/useWorkScope` | `useSetWorkScope` | — | compiler-dependent |
| `../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../navigation/LegacyRedirect` | `LegacyRedirect` | — | compiler-dependent |
| `../test/identityFixtures` | `memberIdentity` | — | compiler-dependent |
| `../test/pageChrome` | `expectPageChrome` | — | compiler-dependent |
| `../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../types/gantt` | `CapacityIssue`, `GanttTask`, `RowDays`, `SchedulePreviewResponse` | Declaration | erased |
| `../types/iteration` | `IterationPlanningReadinessSummary`, `PlanCheckpoint` | Declaration | erased |
| `../types/quota` | `QuotaUtilization` | Declaration | erased |
| `../types/supplierQuota` | `QuotaObservation` | Declaration | erased |
| `../types/task` | `Task`, `TaskBulkOperationRequest` | Declaration | erased |
| `../types/team` | `TeamMember`, `TeamMemberCreate`, `TeamMemberProfile` | Declaration | erased |
| `./PlanPage` | `PlanPage` | — | compiler-dependent |
| `./PlanPage.tsx?raw` | `planPageSource` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `react-router-dom` | `Route`, `Routes`, `useLocation`, `useNavigate` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `services`, `planning`, `ITERATION`, `PLAN_ENTRY`, `FIXTURES`, `TITLES`, `IDS`, `BLOCKERS_ENTRY`, `scheduleReady` |
| Module calls | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `planning = hoisted`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe`, `describe`, `scheduleReady = summary`, `describe`, `describe`, `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/pages/PlanPage.test.tsx"]
    n1 --> n0
    click n1 "../modules/PlanPage.test.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `frontend` (14) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.
