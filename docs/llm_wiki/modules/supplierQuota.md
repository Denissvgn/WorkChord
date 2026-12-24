# supplierQuota Module

**Path:** `frontend/src/types/supplierQuota.ts`

## Description

_Auto-generated from `frontend/src/types/supplierQuota.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./quota` | `QuotaDecimal`, `QuotaModelIdentity` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AgentQuotaCoverage`, `AgentQuotaMode`, `AgentQuotaSource`, `SupplierAccount`, `SupplierAccountCreate`, `SupplierAccountKind`, `SupplierActorSummary`, `SupplierAllocation`, `SupplierCapacity`, `SupplierCapacityRead`, `SupplierCapacityWeight`, `SupplierCostLimits`, `SupplierDispatchHold`, `SupplierLedgerEntry`, `SupplierLedgerPage`, `SupplierObservationCreate`, `SupplierWindow`, `SupplierWindowSource`, `SupplierWindowState` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/types/supplierQuota.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/supplierQuota.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (16) |
| Outbound | `frontend` (1) |

> All 17 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [SupplierWindowState](../entities/SupplierWindowState.md) | Interface | 6 | — | — |
| [SupplierWindow](../entities/SupplierWindow.md) | Interface | 23 | — | — |
| [SupplierActorSummary](../entities/supplierQuota_SupplierActorSummary.md) | Interface | 31 | — | — |
| [SupplierAllocation](../entities/SupplierAllocation.md) | Interface | 40 | — | — |
| [SupplierCostLimits](../entities/supplierQuota_SupplierCostLimits.md) | Interface | 54 | — | — |
| [SupplierDispatchHold](../entities/supplierQuota_SupplierDispatchHold.md) | Interface | 71 | — | — |
| [SupplierAccount](../entities/supplierQuota_SupplierAccount.md) | Interface | 81 | — | — |
| [SupplierAccountCreate](../entities/supplierQuota_SupplierAccountCreate.md) | Interface | 106 | — | — |
| [SupplierObservationCreate](../entities/supplierQuota_SupplierObservationCreate.md) | Interface | 117 | — | — |
| [SupplierLedgerEntry](../entities/SupplierLedgerEntry.md) | Interface | 124 | — | — |
| [SupplierLedgerPage](../entities/supplierQuota_SupplierLedgerPage.md) | Interface | 138 | — | — |
| [SupplierCapacityWeight](../entities/supplierQuota_SupplierCapacityWeight.md) | Interface | 145 | — | — |
| [SupplierCapacity](../entities/supplierQuota_SupplierCapacity.md) | Interface | 162 | — | — |
| [SupplierCapacityRead](../entities/supplierQuota_SupplierCapacityRead.md) | Interface | 177 | — | — |
| [AgentQuotaSource](../entities/supplierQuota_AgentQuotaSource.md) | Interface | 185 | — | — |
| [AgentQuotaCoverage](../entities/supplierQuota_AgentQuotaCoverage.md) | Interface | 190 | `AgentQuotaSource` | — |
| [SupplierAccountKind](../entities/SupplierAccountKind.md) | Type alias | 3 | `'subscription' \| 'api'` | — |
| [SupplierWindowSource](../entities/SupplierWindowSource.md) | Type alias | 4 | `'measured' \| 'person' \| 'estimated' \| 'window_reset'` | — |
| [AgentQuotaMode](../entities/AgentQuotaMode.md) | Type alias | 183 | `SupplierAccountKind \| 'free_local'` | — |
