# QuotaWindowRow Module

**Path:** `frontend/src/components/team/QuotaWindowRow.tsx`

## Description

_Auto-generated from `frontend/src/components/team/QuotaWindowRow.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/supplierQuota` | `SupplierAccount`, `SupplierWindow` | Declaration | erased |
| `../../utils/formatDate` | `formatDateTime` | — | compiler-dependent |
| `../ui/Pill` | `Pill` | — | compiler-dependent |
| `./quotaAdminModel` | `ageParts`, `formatQuotaAmount`, `toNumber` | — | compiler-dependent |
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
    n1["frontend/src/components/team/QuotaAccountPanel.tsx"]
    n2["frontend/src/components/team/quotaAdminModel.ts"]
    n3["frontend/src/components/team/QuotaWindowRow.tsx"]
    n4["frontend/src/components/ui/Pill.tsx"]
    n5["frontend/src/types/supplierQuota.ts"]
    n6["frontend/src/utils/formatDate.ts"]
    n0 --> n2
    n0 --> n3
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n2 --> n5
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n6
    click n0 "../modules/PlanQuotaWindows.md"
    click n1 "../modules/QuotaAccountPanel.md"
    click n2 "../modules/quotaAdminModel.md"
    click n3 "../modules/QuotaWindowRow.md"
    click n4 "../modules/Pill.md"
    click n5 "../modules/supplierQuota.md"
    click n6 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [PlanQuotaWindows](../modules/PlanQuotaWindows.md) |
| Inbound | [QuotaAccountPanel](../modules/QuotaAccountPanel.md) |
| Outbound | [quotaAdminModel](../modules/quotaAdminModel.md) |
| Outbound | [Pill](../modules/Pill.md) |
| Outbound | [supplierQuota](../modules/supplierQuota.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `QuotaWindowRow` | `({ account, item }: { account: SupplierAccount; item: SupplierWindow })` | — | — |
