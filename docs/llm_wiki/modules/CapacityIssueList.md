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
| `../common/DisabledControl` | `DisabledControl` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQueryClient` | — | compiler-dependent |
| `react` | `ReactNode` | Declaration | erased |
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
    n1["frontend/src/components/common/DisabledControl.tsx"]
    n2["frontend/src/components/planning/CapacityIssueList.test.tsx"]
    n3["frontend/src/components/planning/CapacityIssueList.tsx"]
    n4["frontend/src/components/planning/PlanScheduleSection.tsx"]
    n5["frontend/src/services/iterationService.ts"]
    n6["frontend/src/types/gantt.ts"]
    n7["frontend/src/utils/apiError.ts"]
    n8["frontend/src/utils/formatDate.ts"]
    n2 --> n3
    n2 --> n6
    n2 --> n7
    n3 --> n0
    n3 --> n1
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n3 --> n8
    n4 --> n0
    n4 --> n1
    n4 --> n3
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n7 --> n6
    click n0 "../modules/Button.md"
    click n1 "../modules/DisabledControl.md"
    click n2 "../modules/CapacityIssueList.test.md"
    click n3 "../modules/CapacityIssueList.md"
    click n4 "../modules/PlanScheduleSection.md"
    click n5 "../modules/iterationService.md"
    click n6 "../modules/types_gantt.md"
    click n7 "../modules/apiError.md"
    click n8 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [CapacityIssueList.test](../modules/CapacityIssueList.test.md) |
| Inbound | [PlanScheduleSection](../modules/PlanScheduleSection.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [DisabledControl](../modules/DisabledControl.md) |
| Outbound | [iterationService](../modules/iterationService.md) |
| Outbound | [types_gantt](../modules/types_gantt.md) |
| Outbound | [apiError](../modules/apiError.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `CapacityIssueList` | <pre><code>&#40;&#123; issues&#44; onIterationClosed&#44; readOnlyReason&#44; rebaselineField&#44; title &#125;&#58; &#123;&#10;    issues&#58; CapacityIssue&#91;&#93;&#59;&#10;    &#47;&#42;&#42; Heading and accessible name of the list&#59; without one&#44; that capacity needs attention&#46; &#42;&#47;&#10;    title&#63;&#58; string&#59;&#10;    &#47;&#42;&#42; The rebaseline reason field&#44; drawn once&#44; under the first saved&#45;commitment refusal&#46; &#42;&#47;&#10;    rebaselineField&#63;&#58; ReactNode&#59;&#10;    &#47;&#42;&#42; Why this session may close nothing &#40;a read&#45;only session&#41;&#59; each close action says it&#46; &#42;&#47;&#10;    readOnlyReason&#63;&#58; string &#124; null&#59;&#10;    &#47;&#42;&#42; Called after a finished iteration named here is closed&#59; the shown schedule is then out of date&#46; &#42;&#47;&#10;    onIterationClosed&#63;&#58; &#40;name&#58; string&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | Lists what blocks a schedule: for a shared-capacity conflict the person, the days in conflict and the iterations |
