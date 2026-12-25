# quotaAdminModel Module

**Path:** `frontend/src/components/team/quotaAdminModel.ts`

## Description

_Auto-generated from `frontend/src/components/team/quotaAdminModel.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/quotaReading` | `refreshQuotaReadings` | — | compiler-dependent |
| `../../types/quota` | `QuotaDecimal`, `QuotaModelIdentity` | Declaration | erased |
| `../../types/supplierQuota` | `SupplierAccount`, `SupplierWindow` | Declaration | erased |
| `./directoryModel` | `catalogModelName` | — | compiler-dependent |
| `@tanstack/react-query` | `QueryClient` | Declaration | erased |
| `i18next` | `TFunction` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AgeParts`, `AllocationCheck`, `QUOTA_POLL_MS`, `ageParts`, `checkAllocations`, `formatQuotaAmount`, `formatReadingTime`, `invalidateSupplierAssignments`, `monthWindow`, `parseAmount`, `quotaModelName`, `sessionLimited`, `supplierAccountLabel`, `supplierCapacityKey`, `toNumber` |
| Constants | `QUOTA_POLL_MS`, `CENT` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/quotaAdminModel.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/quotaAdminModel.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (18) |
| Outbound | `frontend` (4) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

> All 22 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AllocationCheck](../entities/AllocationCheck.md) | Interface | 64 | — | — |
| [AgeParts](../entities/AgeParts.md) | Interface | 111 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `invalidateSupplierAssignments` | *(async)* `(queryClient: QueryClient)` | — | — |
| `supplierAccountLabel` | `(account: SupplierAccount)` | — | — |
| `supplierCapacityKey` | `(account: SupplierAccount)` | — | The capacity of an account's models and agents. It is read again when the account list, which is |
| `toNumber` | `(value: QuotaDecimal \| null \| undefined) -> number \| null` | — | — |
| `parseAmount` | `(text: string) -> number \| null` | — | A typed amount as a number, or null when it is empty, not a number or negative. |
| `formatQuotaAmount` | `(value: number \| null \| undefined, unit: 'percent' \| 'cost' \| null \| undefined, currency: string \| null \| undefined, locale: string) -> string \| null` | — | An amount of an account's own unit: money in the account currency, or a percent of the window. |
| `checkAllocations` | `(total: number \| null, saved: Array<{ actorId: number; amount: number \| null }>, drafts: Record<number, string>) -> AllocationCheck` | — | The client-side sum check: the saved shares of every agent, replaced by the typed draft where there is |
| `monthWindow` | `(account: SupplierAccount) -> SupplierWindow \| undefined` | — | — |
| `sessionLimited` | `(until: string \| null \| undefined, now: number)` | — | An actor whose session limit has not passed yet. |
| `formatReadingTime` | `(value: string, language: string)` | — | A reading time in the reader's own zone, which it names. |
| `ageParts` | `(seconds: number) -> AgeParts` | — | — |
| `quotaModelName` | `(model: QuotaModelIdentity, t: TFunction)` | — | Older servers supply only the storage key. Keep it as a fallback and a link target. |
