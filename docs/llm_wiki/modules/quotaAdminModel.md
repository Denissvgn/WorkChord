# quotaAdminModel Module

**Path:** `frontend/src/components/team/quotaAdminModel.ts`

## Description

_Auto-generated from `frontend/src/components/team/quotaAdminModel.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/quota` | `QuotaDecimal` | Declaration | erased |
| `../../types/supplierQuota` | `SupplierAccount`, `SupplierWindow` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AgeParts`, `AllocationCheck`, `QUOTA_POLL_MS`, `ageParts`, `checkAllocations`, `formatQuotaAmount`, `monthWindow`, `parseAmount`, `sessionLimited`, `toNumber` |
| Constants | `QUOTA_POLL_MS`, `CENT` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/QuotaAccountPanel.tsx"]
    n1["frontend/src/components/team/QuotaAdministration.test.tsx"]
    n2["frontend/src/components/team/QuotaAdministration.tsx"]
    n3["frontend/src/components/team/quotaAdminModel.ts"]
    n4["frontend/src/components/team/QuotaCostLimits.tsx"]
    n5["frontend/src/components/team/QuotaLedger.tsx"]
    n6["frontend/src/components/team/QuotaModelWeights.tsx"]
    n7["frontend/src/types/quota.ts"]
    n8["frontend/src/types/supplierQuota.ts"]
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n8
    n1 --> n2
    n1 --> n3
    n1 --> n8
    n2 --> n0
    n2 --> n3
    n2 --> n8
    n3 --> n7
    n3 --> n8
    n4 --> n3
    n4 --> n8
    n5 --> n3
    n5 --> n8
    n6 --> n3
    n6 --> n8
    n8 --> n7
    click n0 "../modules/QuotaAccountPanel.md"
    click n1 "../modules/QuotaAdministration.test.md"
    click n2 "../modules/QuotaAdministration.md"
    click n3 "../modules/quotaAdminModel.md"
    click n4 "../modules/QuotaCostLimits.md"
    click n5 "../modules/QuotaLedger.md"
    click n6 "../modules/QuotaModelWeights.md"
    click n7 "../modules/quota.md"
    click n8 "../modules/supplierQuota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [QuotaAccountPanel](../modules/QuotaAccountPanel.md) |
| Inbound | [QuotaAdministration.test](../modules/QuotaAdministration.test.md) |
| Inbound | [QuotaAdministration](../modules/QuotaAdministration.md) |
| Inbound | [QuotaCostLimits](../modules/QuotaCostLimits.md) |
| Inbound | [QuotaLedger](../modules/QuotaLedger.md) |
| Inbound | [QuotaModelWeights](../modules/QuotaModelWeights.md) |
| Outbound | [quota](../modules/quota.md) |
| Outbound | [supplierQuota](../modules/supplierQuota.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AllocationCheck](../entities/AllocationCheck.md) | Interface | 41 | — | — |
| [AgeParts](../entities/AgeParts.md) | Interface | 78 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `toNumber` | `(value: QuotaDecimal \| null \| undefined) -> number \| null` | — | — |
| `parseAmount` | `(text: string) -> number \| null` | — | A typed amount as a number, or null when it is empty, not a number or negative. |
| `formatQuotaAmount` | `(value: number \| null \| undefined, unit: 'percent' \| 'cost' \| null \| undefined, currency: string \| null \| undefined, locale: string) -> string \| null` | — | An amount of an account's own unit: money in the account currency, or a percent of the window. |
| `checkAllocations` | `(total: number \| null, saved: Array<{ actorId: number; amount: number \| null }>, drafts: Record<number, string>) -> AllocationCheck` | — | The client-side sum check: the saved shares of every agent, replaced by the typed draft where there is |
| `monthWindow` | `(account: SupplierAccount) -> SupplierWindow \| undefined` | — | — |
| `sessionLimited` | `(until: string \| null \| undefined, now: number)` | — | An actor whose session limit has not passed yet. |
| `ageParts` | `(seconds: number) -> AgeParts` | — | — |
