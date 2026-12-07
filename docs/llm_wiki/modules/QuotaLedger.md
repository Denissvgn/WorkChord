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
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/feedback/QueryState.tsx"]
    n2["frontend/src/components/team/QuotaAccountPanel.tsx"]
    n3["frontend/src/components/team/quotaAdminModel.ts"]
    n4["frontend/src/components/team/QuotaLedger.tsx"]
    n5["frontend/src/services/supplierQuotaService.ts"]
    n6["frontend/src/types/supplierQuota.ts"]
    n7["frontend/src/utils/formatDate.ts"]
    n8["frontend/src/utils/protectedQueries.ts"]
    n1 --> n0
    n2 --> n0
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n3 --> n6
    n4 --> n0
    n4 --> n1
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n5 --> n6
    click n0 "../modules/Button.md"
    click n1 "../modules/QueryState.md"
    click n2 "../modules/QuotaAccountPanel.md"
    click n3 "../modules/quotaAdminModel.md"
    click n4 "../modules/QuotaLedger.md"
    click n5 "../modules/supplierQuotaService.md"
    click n6 "../modules/supplierQuota.md"
    click n7 "../modules/formatDate.md"
    click n8 "../modules/protectedQueries.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [QuotaAccountPanel](../modules/QuotaAccountPanel.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [quotaAdminModel](../modules/quotaAdminModel.md) |
| Outbound | [supplierQuotaService](../modules/supplierQuotaService.md) |
| Outbound | [supplierQuota](../modules/supplierQuota.md) |
| Outbound | [formatDate](../modules/formatDate.md) |
| Outbound | [protectedQueries](../modules/protectedQueries.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `QuotaLedger` | `({ account }: { account: SupplierAccount })` | — | The account's append-only ledger, newest first, read only when it is opened. Admin only: the server withholds it from planning readers. |
