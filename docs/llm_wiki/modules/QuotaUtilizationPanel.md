# QuotaUtilizationPanel Module

**Path:** `frontend/src/components/capacity/QuotaUtilizationPanel.tsx`

## Description

_Auto-generated from `frontend/src/components/capacity/QuotaUtilizationPanel.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/scope/useScopeLink` | `useScopeLink` | — | compiler-dependent |
| `../../types/quota` | `QuotaUtilization`, `SupplierQuotaIssue`, `SupplierQuotaIssueParams` | Declaration | erased |
| `../../utils/formatDate` | `formatDate` | — | compiler-dependent |
| `../../utils/workNumbers` | `formatDecimal` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../team/quotaAdminModel` | `quotaModelName` | — | compiler-dependent |
| `./PlanQuotaWindows` | `PlanQuotaWindows` | — | compiler-dependent |
| `./QuotaReading` | `QuotaReading` | — | compiler-dependent |
| `./quotaPlanning` | `accountShare`, `currentEffect`, `PLANNED_SHARE_WARNING_PERCENT`, `quotaKey`, `quotaNumber` | — | compiler-dependent |
| `i18next` | `TFunction` | Declaration | erased |
| `lucide-react` | `ArrowRight` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `Link` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `QuotaUtilizationPanel` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/CapacitySection.tsx"]
    n1["frontend/src/components/capacity/PlanQuotaWindows.tsx"]
    n2["frontend/src/components/capacity/quotaPlanning.ts"]
    n3["frontend/src/components/capacity/QuotaReading.test.tsx"]
    n4["frontend/src/components/capacity/QuotaReading.tsx"]
    n5["frontend/src/components/capacity/QuotaUtilizationPanel.tsx"]
    n6["frontend/src/components/common/Button.tsx"]
    n7["frontend/src/components/team/quotaAdminModel.ts"]
    n8["frontend/src/features/scope/useScopeLink.ts"]
    n9["frontend/src/types/quota.ts"]
    n10["frontend/src/utils/formatDate.ts"]
    n11["frontend/src/utils/workNumbers.ts"]
    n0 --> n2
    n0 --> n5
    n0 --> n6
    n0 --> n9
    n1 --> n6
    n1 --> n7
    n2 --> n9
    n3 --> n1
    n3 --> n4
    n3 --> n5
    n3 --> n7
    n3 --> n9
    n4 --> n7
    n4 --> n8
    n5 --> n1
    n5 --> n2
    n5 --> n4
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n5 --> n10
    n5 --> n11
    n7 --> n9
    click n0 "../modules/CapacitySection.md"
    click n1 "../modules/PlanQuotaWindows.md"
    click n2 "../modules/quotaPlanning.md"
    click n3 "../modules/QuotaReading.test.md"
    click n4 "../modules/frontend_src_components_capacity_QuotaReading.md"
    click n5 "../modules/QuotaUtilizationPanel.md"
    click n6 "../modules/Button.md"
    click n7 "../modules/quotaAdminModel.md"
    click n8 "../modules/useScopeLink.md"
    click n9 "../modules/quota.md"
    click n10 "../modules/formatDate.md"
    click n11 "../modules/workNumbers.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [CapacitySection](../modules/CapacitySection.md) |
| Inbound | [QuotaReading.test](../modules/QuotaReading.test.md) |
| Outbound | [PlanQuotaWindows](../modules/PlanQuotaWindows.md) |
| Outbound | [quotaPlanning](../modules/quotaPlanning.md) |
| Outbound | [frontend_src_components_capacity_QuotaReading](../modules/frontend_src_components_capacity_QuotaReading.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [quotaAdminModel](../modules/quotaAdminModel.md) |
| Outbound | [useScopeLink](../modules/useScopeLink.md) |
| Outbound | [quota](../modules/quota.md) |
| Outbound | [formatDate](../modules/formatDate.md) |
| Outbound | [workNumbers](../modules/workNumbers.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `QuotaUtilizationPanel` | <pre><code>&#40;&#123; quota&#44; issues&#44; onEditTarget&#44; receivedAt &#125;&#58; &#123;&#10;    quota&#58; QuotaUtilization&#91;&#93;&#59; issues&#58; SupplierQuotaIssue&#91;&#93;&#59;&#10;    &#47;&#42;&#42; When planning readiness answered&#59; the readings&#39; ages grow from it&#46; &#42;&#47;&#10;    receivedAt&#58; number&#59;&#10;    &#47;&#42;&#42; Absent for a reader who may not manage the iteration&#58; the targets are then read&#45;only&#46; &#42;&#47;&#10;    onEditTarget&#63;&#58; &#40;key&#58; string&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | Planned work against what each supplier model allows in this iteration, with the over-commitment, sharing, |
