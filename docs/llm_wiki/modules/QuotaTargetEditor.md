# QuotaTargetEditor Module

**Path:** `frontend/src/components/capacity/QuotaTargetEditor.tsx`

## Description

_Auto-generated from `frontend/src/components/capacity/QuotaTargetEditor.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/iterationService` | `iterationService` | — | compiler-dependent |
| `../../types/quota` | `QuotaUtilization` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage`, `getApiErrorStatus` | — | compiler-dependent |
| `../../utils/workNumbers` | `formatDecimal` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../team/quotaAdminModel` | `quotaModelName` | — | compiler-dependent |
| `./capacityMutations` | `refreshCapacity` | — | compiler-dependent |
| `./quotaPlanning` | `accountShare`, `effectAtTarget`, `PLANNED_SHARE_WARNING_PERCENT`, `quotaNumber`, `TARGET_SUM_LIMIT_PERCENT`, `targetSumExceeds` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQueryClient` | — | compiler-dependent |
| `react` | `FormEvent` | Declaration | erased |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `QuotaTargetEditor` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/capacityMutations.ts"]
    n1["frontend/src/components/capacity/CapacityTable.tsx"]
    n2["frontend/src/components/capacity/quotaPlanning.ts"]
    n3["frontend/src/components/capacity/QuotaTargetEditor.tsx"]
    n4["frontend/src/components/common/Button.tsx"]
    n5["frontend/src/components/common/Input.tsx"]
    n6["frontend/src/components/team/quotaAdminModel.ts"]
    n7["frontend/src/services/iterationService.ts"]
    n8["frontend/src/types/quota.ts"]
    n9["frontend/src/utils/apiError.ts"]
    n10["frontend/src/utils/workNumbers.ts"]
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n6
    n1 --> n8
    n1 --> n9
    n1 --> n10
    n2 --> n8
    n3 --> n0
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n3 --> n8
    n3 --> n9
    n3 --> n10
    n6 --> n8
    n7 --> n8
    click n0 "../modules/capacityMutations.md"
    click n1 "../modules/CapacityTable.md"
    click n2 "../modules/quotaPlanning.md"
    click n3 "../modules/QuotaTargetEditor.md"
    click n4 "../modules/Button.md"
    click n5 "../modules/Input.md"
    click n6 "../modules/quotaAdminModel.md"
    click n7 "../modules/iterationService.md"
    click n8 "../modules/quota.md"
    click n9 "../modules/apiError.md"
    click n10 "../modules/workNumbers.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [CapacityTable](../modules/CapacityTable.md) |
| Outbound | [capacityMutations](../modules/capacityMutations.md) |
| Outbound | [quotaPlanning](../modules/quotaPlanning.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Input](../modules/Input.md) |
| Outbound | [quotaAdminModel](../modules/quotaAdminModel.md) |
| Outbound | [iterationService](../modules/iterationService.md) |
| Outbound | [quota](../modules/quota.md) |
| Outbound | [apiError](../modules/apiError.md) |
| Outbound | [workNumbers](../modules/workNumbers.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `QuotaTargetEditor` | <pre><code>&#40;&#123; iterationId&#44; item&#44; accountItems &#61; &#91;item&#93;&#44; onClose &#125;&#58; &#123;&#10;    iterationId&#58; number&#59; item&#58; QuotaUtilization&#59; onClose&#58; &#40;&#41; &#61;&#62; void&#59;&#10;    &#47;&#42;&#42; Every quota model of the iteration&#44; for the account&#39;s targets added up&#46; &#42;&#47;&#10;    accountItems&#63;&#58; QuotaUtilization&#91;&#93;&#59;&#10;&#125;&#41;</code></pre> | — | The iteration's target for one supplier model, with its effect shown before anything is saved. |
