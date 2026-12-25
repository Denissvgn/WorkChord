# CapacitySection Module

**Path:** `frontend/src/components/capacity/CapacitySection.tsx`

## Description

_Auto-generated from `frontend/src/components/capacity/CapacitySection.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/identityContext` | `useIdentity` | — | compiler-dependent |
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../services/operatingTeamService` | `operatingTeamService` | — | compiler-dependent |
| `../../services/projectService` | `projectService` | — | compiler-dependent |
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../types/iteration` | `Iteration`, `UndispatchableAgentRow`, `QuotaReview` | Declaration | erased |
| `../../types/quota` | `QuotaUtilization`, `SupplierQuotaIssue` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |
| `../../types/team` | `TeamMember` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/DisabledControl` | `DisabledControl` | — | compiler-dependent |
| `../team/ImportTeamModal` | `ImportTeamModal` | — | compiler-dependent |
| `../team/TeamConnect` | `TeamConnect` | — | compiler-dependent |
| `../team/VacationCsvImport` | `VacationCsvImport` | — | compiler-dependent |
| `../ui/OverflowMenu` | `OverflowMenu` | — | compiler-dependent |
| `../ui/SlideOverDrawer` | `SlideOverDrawer` | — | compiler-dependent |
| `./PlanQuickAddCapacity` | `PlanQuickAddCapacity` | — | compiler-dependent |
| `./QuotaReviewPanel` | `QuotaReviewPanel` | — | compiler-dependent |
| `./QuotaUtilizationPanel` | `QuotaUtilizationPanel` | — | compiler-dependent |
| `./TeamForm` | `TeamForm` | — | compiler-dependent |
| `./TeamList` | `TeamList` | — | compiler-dependent |
| `./UndispatchableAgentRows` | `UndispatchableAgentRows` | — | compiler-dependent |
| `./capacityMutations` | `addCapacityRows`, `refreshCapacity` | — | compiler-dependent |
| `./quotaPlanning` | `quotaByMember` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQueryClient` | — | compiler-dependent |
| `react` | `useMemo`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `useSearchParams` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `CapacitySection` |
| Constants | `CONNECT_PARAM` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/capacity/CapacitySection.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/CapacitySection.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (3) |
| Outbound | `frontend` (25) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

> All 28 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [CapacityCopyBlocked](../entities/CapacityCopyBlocked.md) | 34 | `Error` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `CapacitySection` | <pre><code>&#40;&#123; iteration&#44; iterations&#44; members&#44; primary&#44; undispatchable &#61; &#91;&#93;&#44; quota &#61; &#91;&#93;&#44; quotaIssues &#61; &#91;&#93;&#44; quotaReceivedAt &#61; 0&#44; quotaReview&#44; reviewTasks &#61; &#91;&#93;&#44; canManage &#61; true &#125;&#58; &#123;&#10;    iteration&#58; Iteration&#59; iterations&#58; Iteration&#91;&#93;&#59; members&#58; TeamMember&#91;&#93;&#59; primary&#58; boolean&#59;&#10;    &#47;&#42;&#42; Agent rows with open work that no agent can be dispatched for&#44; from planning readiness&#46; &#42;&#47;&#10;    undispatchable&#63;&#58; UndispatchableAgentRow&#91;&#93;&#59;&#10;    &#47;&#42;&#42; Agent rows that plan by supplier quota&#44; and the quota findings&#44; from planning readiness&#46; &#42;&#47;&#10;    quota&#63;&#58; QuotaUtilization&#91;&#93;&#59;&#10;    quotaIssues&#63;&#58; SupplierQuotaIssue&#91;&#93;&#59;&#10;    &#47;&#42;&#42; When planning readiness&#44; which holds them&#44; answered&#46; &#42;&#47;&#10;    quotaReceivedAt&#63;&#58; number&#59;&#10;    quotaReview&#63;&#58; QuotaReview &#124; null&#59;&#10;    reviewTasks&#63;&#58; Task&#91;&#93;&#59;&#10;    &#47;&#42;&#42; Whether the reader may manage the iteration &#40;set its model targets&#41;&#59; readers see the targets only&#46; &#42;&#47;&#10;    canManage&#63;&#58; boolean&#59;&#10;&#125;&#41;</code></pre> | — | — |
