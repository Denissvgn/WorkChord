# CapacityIssueList Module

**Path:** `frontend/src/components/planning/CapacityIssueList.tsx`

## Description

_Auto-generated from `frontend/src/components/planning/CapacityIssueList.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/iterationService` | `iterationService` | — | compiler-dependent |
| `../../types/gantt` | `CapacityIssue`, `CapacityIssueIteration` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage`, `getApiErrorStatus` | — | compiler-dependent |
| `../../utils/formatDate` | `formatDate` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQueryClient` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `CapacityIssueList` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/planning/CapacityIssueList.test.tsx"]
    n2["frontend/src/components/planning/CapacityIssueList.tsx"]
    n3["frontend/src/components/planning/PlanScheduleSection.tsx"]
    n4["frontend/src/services/iterationService.ts"]
    n5["frontend/src/types/gantt.ts"]
    n6["frontend/src/utils/apiError.ts"]
    n7["frontend/src/utils/formatDate.ts"]
    n1 --> n2
    n1 --> n5
    n1 --> n6
    n2 --> n0
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n3 --> n0
    n3 --> n2
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n6 --> n5
    click n0 "../modules/Button.md"
    click n1 "../modules/CapacityIssueList.test.md"
    click n2 "../modules/CapacityIssueList.md"
    click n3 "../modules/PlanScheduleSection.md"
    click n4 "../modules/iterationService.md"
    click n5 "../modules/types_gantt.md"
    click n6 "../modules/apiError.md"
    click n7 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [CapacityIssueList.test](../modules/CapacityIssueList.test.md) |
| Inbound | [PlanScheduleSection](../modules/PlanScheduleSection.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [iterationService](../modules/iterationService.md) |
| Outbound | [types_gantt](../modules/types_gantt.md) |
| Outbound | [apiError](../modules/apiError.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `CapacityIssueList` | <pre><code>&#40;&#123; issues&#44; onIterationClosed &#125;&#58; &#123;&#10;    issues&#58; CapacityIssue&#91;&#93;&#59;&#10;    &#47;&#42;&#42; Called after a finished iteration named here is closed&#59; the shown schedule is then out of date&#46; &#42;&#47;&#10;    onIterationClosed&#63;&#58; &#40;name&#58; string&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | Lists what blocks a schedule: for a shared-capacity conflict the person, the days in conflict and the iterations |
