# ConnectSupplierAccount Module

**Path:** `frontend/src/components/team/ConnectSupplierAccount.tsx`

## Description

_Auto-generated from `frontend/src/components/team/ConnectSupplierAccount.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/supplierQuotaService` | `supplierQuotaService` | — | compiler-dependent |
| `../../types/supplierQuota` | `SupplierAccount` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage`, `getApiErrorStatus` | — | compiler-dependent |
| `../../utils/protectedQueries` | `protectedQueryRetry` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `./TeamRecordLink` | `TeamRecordLink` | — | compiler-dependent |
| `./quotaAdminModel` | `invalidateSupplierAssignments`, `supplierAccountLabel` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ConnectSupplierAccount` |
| Constants | `prefix` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/Select.tsx"]
    n2["frontend/src/components/feedback/QueryState.tsx"]
    n3["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n4["frontend/src/components/team/ConnectSupplierAccount.tsx"]
    n5["frontend/src/components/team/QuotaAdministration.test.tsx"]
    n6["frontend/src/components/team/quotaAdminModel.ts"]
    n7["frontend/src/components/team/TeamRecordLink.tsx"]
    n8["frontend/src/services/supplierQuotaService.ts"]
    n9["frontend/src/types/supplierQuota.ts"]
    n10["frontend/src/utils/apiError.ts"]
    n11["frontend/src/utils/protectedQueries.ts"]
    n2 --> n0
    n2 --> n10
    n3 --> n0
    n3 --> n1
    n3 --> n4
    n3 --> n7
    n3 --> n10
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n4 --> n10
    n4 --> n11
    n5 --> n4
    n5 --> n6
    n5 --> n9
    n6 --> n9
    n8 --> n9
    n11 --> n10
    click n0 "../modules/Button.md"
    click n1 "../modules/Select.md"
    click n2 "../modules/QueryState.md"
    click n3 "../modules/ConnectAgentSteps.md"
    click n4 "../modules/ConnectSupplierAccount.md"
    click n5 "../modules/QuotaAdministration.test.md"
    click n6 "../modules/quotaAdminModel.md"
    click n7 "../modules/TeamRecordLink.md"
    click n8 "../modules/supplierQuotaService.md"
    click n9 "../modules/supplierQuota.md"
    click n10 "../modules/apiError.md"
    click n11 "../modules/protectedQueries.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) |
| Inbound | [QuotaAdministration.test](../modules/QuotaAdministration.test.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Select](../modules/Select.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [quotaAdminModel](../modules/quotaAdminModel.md) |
| Outbound | [TeamRecordLink](../modules/TeamRecordLink.md) |
| Outbound | [supplierQuotaService](../modules/supplierQuotaService.md) |
| Outbound | [supplierQuota](../modules/supplierQuota.md) |
| Outbound | [apiError](../modules/apiError.md) |
| Outbound | [protectedQueries](../modules/protectedQueries.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ConnectSupplierAccount` | `({ actorId, provider }: { actorId: number; provider?: string })` | — | Supplier assignment follows creation of the actor, so this save can be retried on its own. |
