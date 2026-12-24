# QuotaReviewPanel Module

**Path:** `frontend/src/components/capacity/QuotaReviewPanel.tsx`

## Description

_Auto-generated from `frontend/src/components/capacity/QuotaReviewPanel.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/planningMasters/usePlanningNavigationSummary` | `planningNavigationSummaryKey` | — | compiler-dependent |
| `../../services/iterationService` | `iterationService` | — | compiler-dependent |
| `../../types/iteration` | `QuotaReview` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../../utils/formatDate` | `formatDateTime` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQueryClient` | — | compiler-dependent |
| `react` | `useEffect`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `QuotaReviewPanel` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/CapacitySection.tsx"]
    n1["frontend/src/components/capacity/QuotaReviewPanel.test.tsx"]
    n2["frontend/src/components/capacity/QuotaReviewPanel.tsx"]
    n3["frontend/src/components/common/Button.tsx"]
    n4["frontend/src/components/common/Input.tsx"]
    n5["frontend/src/components/common/Select.tsx"]
    n6["frontend/src/features/planningMasters/usePlanningNavigationSummary.ts"]
    n7["frontend/src/services/iterationService.ts"]
    n8["frontend/src/types/iteration.ts"]
    n9["frontend/src/types/task.ts"]
    n10["frontend/src/utils/apiError.ts"]
    n11["frontend/src/utils/formatDate.ts"]
    n0 --> n2
    n0 --> n3
    n0 --> n8
    n0 --> n9
    n0 --> n10
    n1 --> n2
    n1 --> n9
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n2 --> n9
    n2 --> n10
    n2 --> n11
    n5 --> n4
    n6 --> n7
    n6 --> n8
    n7 --> n8
    n8 --> n9
    n10 --> n9
    click n0 "../modules/CapacitySection.md"
    click n1 "../modules/QuotaReviewPanel.test.md"
    click n2 "../modules/QuotaReviewPanel.md"
    click n3 "../modules/Button.md"
    click n4 "../modules/Input.md"
    click n5 "../modules/Select.md"
    click n6 "../modules/usePlanningNavigationSummary.md"
    click n7 "../modules/iterationService.md"
    click n8 "../modules/types_iteration.md"
    click n9 "../modules/types_task.md"
    click n10 "../modules/apiError.md"
    click n11 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [CapacitySection](../modules/CapacitySection.md) |
| Inbound | [QuotaReviewPanel.test](../modules/QuotaReviewPanel.test.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Input](../modules/Input.md) |
| Outbound | [Select](../modules/Select.md) |
| Outbound | [usePlanningNavigationSummary](../modules/usePlanningNavigationSummary.md) |
| Outbound | [iterationService](../modules/iterationService.md) |
| Outbound | [types_iteration](../modules/types_iteration.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [apiError](../modules/apiError.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `QuotaReviewPanel` | <pre><code>&#40;&#123; review&#44; tasks&#44; iterationId&#44; canDecide &#125;&#58; &#123;&#10;    review&#58; QuotaReview&#59; tasks&#58; Task&#91;&#93;&#59; iterationId&#58; number&#59; canDecide&#58; boolean&#59;&#10;&#125;&#41;</code></pre> | — | — |
