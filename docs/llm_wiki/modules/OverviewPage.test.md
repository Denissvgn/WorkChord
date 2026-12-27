# OverviewPage.test Module

**Path:** `frontend/src/pages/OverviewPage.test.tsx`

## Description

_Auto-generated from `frontend/src/pages/OverviewPage.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../components/layout/CommandMenu` | `CommandMenu` | — | compiler-dependent |
| `../features/firstRun/getStartedVisibility` | `useGetStartedVisibility` | — | compiler-dependent |
| `../features/scope/scopeStore` | `useScopeStore` | — | compiler-dependent |
| `../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../test/adminAccessMock` | `adminAccess`, `keylessReader` | — | compiler-dependent |
| `../test/identityFixtures` | `memberIdentity` | — | compiler-dependent |
| `../test/pageChrome` | `expectPageChrome` | — | compiler-dependent |
| `../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../types/agent` | `AgentPipeline`, `AgentPipelinePage` | Specifier | compiler-dependent |
| `../types/agent` | `PIPELINE_COLUMNS` | — | compiler-dependent |
| `../types/iteration` | `Iteration`, `PlanCheckpoint` | Declaration | erased |
| `../types/task` | `Task`, `TaskReference` | Declaration | erased |
| `./OverviewPage` | `OverviewPage` | — | compiler-dependent |
| `./TasksPage` | `TasksPage` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `react-router-dom` | `Route`, `Routes`, `useLocation` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `api`, `access`, `TODAY`, `ITERATIONS`, `ALPHA_TASKS`, `BETA_TASKS`, `PAST_TASKS`, `TASKS_BY_ITERATION`, `STAGES`, `BACKLOG` |
| Module calls | `api = hoisted`, `access = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/pages/OverviewPage.test.tsx"]
    n1 --> n0
    click n1 "../modules/OverviewPage.test.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `frontend` (13) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.
