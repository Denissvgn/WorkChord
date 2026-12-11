# quotaAdminModel Module

**Path:** `frontend/src/components/team/quotaAdminModel.ts`

## Description

_Auto-generated from `frontend/src/components/team/quotaAdminModel.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/quota` | `QuotaDecimal` | Declaration | erased |
| `../../types/supplierQuota` | `SupplierAccount`, `SupplierWindow` | Declaration | erased |
| `@tanstack/react-query` | `QueryClient` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AgeParts`, `AllocationCheck`, `QUOTA_POLL_MS`, `ageParts`, `checkAllocations`, `formatQuotaAmount`, `invalidateSupplierAssignments`, `monthWindow`, `parseAmount`, `sessionLimited`, `supplierAccountLabel`, `toNumber` |
| Constants | `QUOTA_POLL_MS`, `CENT` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/ConnectSupplierAccount.tsx"]
    n1["frontend/src/components/team/QuotaAccountAgents.tsx"]
    n2["frontend/src/components/team/QuotaAccountPanel.tsx"]
    n3["frontend/src/components/team/QuotaAdministration.test.tsx"]
    n4["frontend/src/components/team/QuotaAdministration.tsx"]
    n5["frontend/src/components/team/quotaAdminModel.ts"]
    n6["frontend/src/components/team/QuotaCostLimits.tsx"]
    n7["frontend/src/components/team/QuotaLedger.tsx"]
    n8["frontend/src/components/team/QuotaModelWeights.tsx"]
    n9["frontend/src/components/team/TeamProfileManager.tsx"]
    n10["frontend/src/types/quota.ts"]
    n11["frontend/src/types/supplierQuota.ts"]
    n0 --> n5
    n0 --> n11
    n1 --> n5
    n1 --> n11
    n2 --> n1
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n2 --> n11
    n3 --> n0
    n3 --> n4
    n3 --> n5
    n3 --> n11
    n4 --> n2
    n4 --> n5
    n4 --> n11
    n5 --> n10
    n5 --> n11
    n6 --> n5
    n6 --> n11
    n7 --> n5
    n7 --> n11
    n8 --> n5
    n8 --> n11
    n9 --> n5
    n9 --> n11
    n11 --> n10
    click n0 "../modules/ConnectSupplierAccount.md"
    click n1 "../modules/QuotaAccountAgents.md"
    click n2 "../modules/QuotaAccountPanel.md"
    click n3 "../modules/QuotaAdministration.test.md"
    click n4 "../modules/QuotaAdministration.md"
    click n5 "../modules/quotaAdminModel.md"
    click n6 "../modules/QuotaCostLimits.md"
    click n7 "../modules/QuotaLedger.md"
    click n8 "../modules/QuotaModelWeights.md"
    click n9 "../modules/TeamProfileManager.md"
    click n10 "../modules/quota.md"
    click n11 "../modules/supplierQuota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ConnectSupplierAccount](../modules/ConnectSupplierAccount.md) |
| Inbound | [QuotaAccountAgents](../modules/QuotaAccountAgents.md) |
| Inbound | [QuotaAccountPanel](../modules/QuotaAccountPanel.md) |
| Inbound | [QuotaAdministration.test](../modules/QuotaAdministration.test.md) |
| Inbound | [QuotaAdministration](../modules/QuotaAdministration.md) |
| Inbound | [QuotaCostLimits](../modules/QuotaCostLimits.md) |
| Inbound | [QuotaLedger](../modules/QuotaLedger.md) |
| Inbound | [QuotaModelWeights](../modules/QuotaModelWeights.md) |
| Inbound | [TeamProfileManager](../modules/TeamProfileManager.md) |
| Outbound | [quota](../modules/quota.md) |
| Outbound | [supplierQuota](../modules/supplierQuota.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AllocationCheck](../entities/AllocationCheck.md) | Interface | 53 | — | — |
| [AgeParts](../entities/AgeParts.md) | Interface | 90 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `invalidateSupplierAssignments` | *(async)* `(queryClient: QueryClient)` | — | — |
| `supplierAccountLabel` | `(account: SupplierAccount)` | — | — |
| `toNumber` | `(value: QuotaDecimal \| null \| undefined) -> number \| null` | — | — |
| `parseAmount` | `(text: string) -> number \| null` | — | A typed amount as a number, or null when it is empty, not a number or negative. |
| `formatQuotaAmount` | `(value: number \| null \| undefined, unit: 'percent' \| 'cost' \| null \| undefined, currency: string \| null \| undefined, locale: string) -> string \| null` | — | An amount of an account's own unit: money in the account currency, or a percent of the window. |
| `checkAllocations` | `(total: number \| null, saved: Array<{ actorId: number; amount: number \| null }>, drafts: Record<number, string>) -> AllocationCheck` | — | The client-side sum check: the saved shares of every agent, replaced by the typed draft where there is |
| `monthWindow` | `(account: SupplierAccount) -> SupplierWindow \| undefined` | — | — |
| `sessionLimited` | `(until: string \| null \| undefined, now: number)` | — | An actor whose session limit has not passed yet. |
| `ageParts` | `(seconds: number) -> AgeParts` | — | — |
