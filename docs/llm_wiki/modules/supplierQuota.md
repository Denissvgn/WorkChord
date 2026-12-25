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
| Exports | `AgentQuotaCoverage`, `AgentQuotaMode`, `AgentQuotaSource`, `ProfileSupplierQuota`, `QuotaObservation`, `SupplierAccount`, `SupplierAccountCreate`, `SupplierAccountKind`, `SupplierActorSummary`, `SupplierAllocation`, `SupplierCapacity`, `SupplierCapacityRead`, `SupplierCapacityWeight`, `SupplierCostLimits`, `SupplierDispatchHold`, `SupplierLedgerEntry`, `SupplierLedgerPage`, `SupplierObservationCreate`, `SupplierWindow`, `SupplierWindowSource`, `SupplierWindowState` |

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
| Inbound | `frontend` (23) |
| Outbound | `frontend` (1) |

> All 24 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [QuotaObservation](../entities/supplierQuota_QuotaObservation.md) | Interface | 7 | — | How far the recorded quota evidence can be trusted for a start. Only `current` and `not_applicable` allow one. |
| [SupplierWindowState](../entities/SupplierWindowState.md) | Interface | 22 | — | — |
| [SupplierWindow](../entities/SupplierWindow.md) | Interface | 39 | — | — |
| [SupplierActorSummary](../entities/supplierQuota_SupplierActorSummary.md) | Interface | 48 | — | — |
| [SupplierAllocation](../entities/SupplierAllocation.md) | Interface | 57 | — | — |
| [SupplierCostLimits](../entities/supplierQuota_SupplierCostLimits.md) | Interface | 71 | — | — |
| [SupplierDispatchHold](../entities/supplierQuota_SupplierDispatchHold.md) | Interface | 88 | — | — |
| [SupplierAccount](../entities/supplierQuota_SupplierAccount.md) | Interface | 98 | — | — |
| [SupplierAccountCreate](../entities/supplierQuota_SupplierAccountCreate.md) | Interface | 123 | — | — |
| [SupplierObservationCreate](../entities/supplierQuota_SupplierObservationCreate.md) | Interface | 134 | — | — |
| [SupplierLedgerEntry](../entities/SupplierLedgerEntry.md) | Interface | 141 | — | — |
| [SupplierLedgerPage](../entities/supplierQuota_SupplierLedgerPage.md) | Interface | 155 | — | — |
| [SupplierCapacityWeight](../entities/supplierQuota_SupplierCapacityWeight.md) | Interface | 162 | — | — |
| [SupplierCapacity](../entities/supplierQuota_SupplierCapacity.md) | Interface | 179 | — | — |
| [ProfileSupplierQuota](../entities/ProfileSupplierQuota.md) | Interface | 198 | — | The quota an agent profile plans by, as the profile capacity read states it. |
| [SupplierCapacityRead](../entities/supplierQuota_SupplierCapacityRead.md) | Interface | 205 | — | — |
| [AgentQuotaSource](../entities/supplierQuota_AgentQuotaSource.md) | Interface | 213 | — | — |
| [AgentQuotaCoverage](../entities/supplierQuota_AgentQuotaCoverage.md) | Interface | 218 | `AgentQuotaSource` | — |
| [SupplierAccountKind](../entities/SupplierAccountKind.md) | Type alias | 3 | `'subscription' \| 'api'` | — |
| [SupplierWindowSource](../entities/SupplierWindowSource.md) | Type alias | 4 | `'measured' \| 'person' \| 'estimated' \| 'window_reset'` | — |
| [AgentQuotaMode](../entities/AgentQuotaMode.md) | Type alias | 211 | `SupplierAccountKind \| 'free_local'` | — |
