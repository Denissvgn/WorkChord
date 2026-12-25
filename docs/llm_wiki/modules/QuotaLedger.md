# QuotaLedger Module

**Path:** `frontend/src/components/team/QuotaLedger.tsx`

## Description

_Auto-generated from `frontend/src/components/team/QuotaLedger.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/supplierQuotaService` | `supplierQuotaService` | — | compiler-dependent |
| `../../types/supplierQuota` | `SupplierAccount` | Declaration | erased |
| `../../utils/formatDate` | `formatDateTime` | — | compiler-dependent |
| `../../utils/protectedQueries` | `protectedQueryRetry` | — | compiler-dependent |
| `../../utils/workNumbers` | `formatDecimal` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `./quotaAdminModel` | `formatQuotaAmount`, `toNumber` | — | compiler-dependent |
| `@tanstack/react-query` | `useInfiniteQuery` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `QuotaLedger` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/QuotaReading.test.tsx"]
    n1["frontend/src/components/common/Button.tsx"]
    n2["frontend/src/components/feedback/QueryState.tsx"]
    n3["frontend/src/components/team/QuotaAccountPanel.tsx"]
    n4["frontend/src/components/team/quotaAdminModel.ts"]
    n5["frontend/src/components/team/QuotaLedger.tsx"]
    n6["frontend/src/services/supplierQuotaService.ts"]
    n7["frontend/src/types/supplierQuota.ts"]
    n8["frontend/src/utils/formatDate.ts"]
    n9["frontend/src/utils/protectedQueries.ts"]
    n10["frontend/src/utils/workNumbers.ts"]
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n7
    n2 --> n1
    n3 --> n1
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n4 --> n7
    n5 --> n1
    n5 --> n2
    n5 --> n4
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n5 --> n10
    n6 --> n7
    click n0 "../modules/QuotaReading.test.md"
    click n1 "../modules/Button.md"
    click n2 "../modules/QueryState.md"
    click n3 "../modules/QuotaAccountPanel.md"
    click n4 "../modules/quotaAdminModel.md"
    click n5 "../modules/QuotaLedger.md"
    click n6 "../modules/supplierQuotaService.md"
    click n7 "../modules/supplierQuota.md"
    click n8 "../modules/formatDate.md"
    click n9 "../modules/protectedQueries.md"
    click n10 "../modules/workNumbers.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [QuotaReading.test](../modules/QuotaReading.test.md) |
| Inbound | [QuotaAccountPanel](../modules/QuotaAccountPanel.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [quotaAdminModel](../modules/quotaAdminModel.md) |
| Outbound | [supplierQuotaService](../modules/supplierQuotaService.md) |
| Outbound | [supplierQuota](../modules/supplierQuota.md) |
| Outbound | [formatDate](../modules/formatDate.md) |
| Outbound | [protectedQueries](../modules/protectedQueries.md) |
| Outbound | [workNumbers](../modules/workNumbers.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `QuotaLedger` | `({ account }: { account: SupplierAccount })` | — | The account's append-only ledger, newest first, read only when it is opened. Admin only: the server withholds it from planning readers. |
