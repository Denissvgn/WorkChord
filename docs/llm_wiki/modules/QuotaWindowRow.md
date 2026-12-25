# QuotaWindowRow Module

**Path:** `frontend/src/components/team/QuotaWindowRow.tsx`

## Description

_Auto-generated from `frontend/src/components/team/QuotaWindowRow.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/supplierQuota` | `SupplierAccount`, `SupplierWindow` | Declaration | erased |
| `../capacity/QuotaReading` | `QuotaReading` | — | compiler-dependent |
| `./quotaAdminModel` | `formatQuotaAmount`, `toNumber` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `QuotaWindowRow` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/PlanQuotaWindows.tsx"]
    n1["frontend/src/components/capacity/QuotaReading.tsx"]
    n2["frontend/src/components/team/QuotaAccountPanel.tsx"]
    n3["frontend/src/components/team/quotaAdminModel.ts"]
    n4["frontend/src/components/team/QuotaWindowRow.tsx"]
    n5["frontend/src/types/supplierQuota.ts"]
    n0 --> n3
    n0 --> n4
    n1 --> n3
    n1 --> n5
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n3 --> n5
    n4 --> n1
    n4 --> n3
    n4 --> n5
    click n0 "../modules/PlanQuotaWindows.md"
    click n1 "../modules/frontend_src_components_capacity_QuotaReading.md"
    click n2 "../modules/QuotaAccountPanel.md"
    click n3 "../modules/quotaAdminModel.md"
    click n4 "../modules/QuotaWindowRow.md"
    click n5 "../modules/supplierQuota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [PlanQuotaWindows](../modules/PlanQuotaWindows.md) |
| Inbound | [QuotaAccountPanel](../modules/QuotaAccountPanel.md) |
| Outbound | [frontend_src_components_capacity_QuotaReading](../modules/frontend_src_components_capacity_QuotaReading.md) |
| Outbound | [quotaAdminModel](../modules/quotaAdminModel.md) |
| Outbound | [supplierQuota](../modules/supplierQuota.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `QuotaWindowRow` | <pre><code>&#40;&#123; account&#44; item&#44; receivedAt&#44; onQuotas &#125;&#58; &#123;&#10;    account&#58; SupplierAccount&#59; item&#58; SupplierWindow&#59; receivedAt&#58; number&#59; onQuotas&#63;&#58; boolean&#59;&#10;&#125;&#41;</code></pre> | — | — |
