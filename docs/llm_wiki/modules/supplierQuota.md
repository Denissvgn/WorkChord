# supplierQuota Module

**Path:** `frontend/src/types/supplierQuota.ts`

## Description

_Auto-generated from `frontend/src/types/supplierQuota.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./quota` | `QuotaDecimal` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `SupplierAccount`, `SupplierAccountCreate`, `SupplierAccountKind`, `SupplierActorSummary`, `SupplierAllocation`, `SupplierCapacity`, `SupplierCapacityRead`, `SupplierCapacityWeight`, `SupplierCostLimits`, `SupplierDispatchHold`, `SupplierLedgerEntry`, `SupplierLedgerPage`, `SupplierObservationCreate`, `SupplierWindow`, `SupplierWindowSource`, `SupplierWindowState` |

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
    n7["frontend/src/services/supplierQuotaService.ts"]
    n8["frontend/src/types/quota.ts"]
    n9["frontend/src/types/supplierQuota.ts"]
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n0 --> n9
    n1 --> n2
    n1 --> n3
    n1 --> n9
    n2 --> n0
    n2 --> n3
    n2 --> n7
    n2 --> n9
    n3 --> n8
    n3 --> n9
    n4 --> n3
    n4 --> n7
    n4 --> n9
    n5 --> n3
    n5 --> n7
    n5 --> n9
    n6 --> n3
    n6 --> n7
    n6 --> n9
    n7 --> n9
    n9 --> n8
    click n0 "../modules/QuotaAccountPanel.md"
    click n1 "../modules/QuotaAdministration.test.md"
    click n2 "../modules/QuotaAdministration.md"
    click n3 "../modules/quotaAdminModel.md"
    click n4 "../modules/QuotaCostLimits.md"
    click n5 "../modules/QuotaLedger.md"
    click n6 "../modules/QuotaModelWeights.md"
    click n7 "../modules/supplierQuotaService.md"
    click n8 "../modules/quota.md"
    click n9 "../modules/supplierQuota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [QuotaAccountPanel](../modules/QuotaAccountPanel.md) |
| Inbound | [QuotaAdministration.test](../modules/QuotaAdministration.test.md) |
| Inbound | [QuotaAdministration](../modules/QuotaAdministration.md) |
| Inbound | [quotaAdminModel](../modules/quotaAdminModel.md) |
| Inbound | [QuotaCostLimits](../modules/QuotaCostLimits.md) |
| Inbound | [QuotaLedger](../modules/QuotaLedger.md) |
| Inbound | [QuotaModelWeights](../modules/QuotaModelWeights.md) |
| Inbound | [supplierQuotaService](../modules/supplierQuotaService.md) |
| Outbound | [quota](../modules/quota.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [SupplierWindowState](../entities/SupplierWindowState.md) | Interface | 6 | — | — |
| [SupplierWindow](../entities/SupplierWindow.md) | Interface | 23 | — | — |
| [SupplierActorSummary](../entities/supplierQuota_SupplierActorSummary.md) | Interface | 31 | — | — |
| [SupplierAllocation](../entities/SupplierAllocation.md) | Interface | 39 | — | — |
| [SupplierCostLimits](../entities/supplierQuota_SupplierCostLimits.md) | Interface | 53 | — | — |
| [SupplierDispatchHold](../entities/supplierQuota_SupplierDispatchHold.md) | Interface | 70 | — | — |
| [SupplierAccount](../entities/supplierQuota_SupplierAccount.md) | Interface | 80 | — | — |
| [SupplierAccountCreate](../entities/supplierQuota_SupplierAccountCreate.md) | Interface | 105 | — | — |
| [SupplierObservationCreate](../entities/supplierQuota_SupplierObservationCreate.md) | Interface | 116 | — | — |
| [SupplierLedgerEntry](../entities/SupplierLedgerEntry.md) | Interface | 123 | — | — |
| [SupplierLedgerPage](../entities/supplierQuota_SupplierLedgerPage.md) | Interface | 137 | — | — |
| [SupplierCapacityWeight](../entities/supplierQuota_SupplierCapacityWeight.md) | Interface | 144 | — | — |
| [SupplierCapacity](../entities/supplierQuota_SupplierCapacity.md) | Interface | 154 | — | — |
| [SupplierCapacityRead](../entities/supplierQuota_SupplierCapacityRead.md) | Interface | 167 | — | — |
| [SupplierAccountKind](../entities/SupplierAccountKind.md) | Type alias | 3 | `'subscription' \| 'api'` | — |
| [SupplierWindowSource](../entities/SupplierWindowSource.md) | Type alias | 4 | `'measured' \| 'person' \| 'estimated' \| 'window_reset'` | — |
