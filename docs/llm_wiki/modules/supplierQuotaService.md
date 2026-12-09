# supplierQuotaService Module

**Path:** `frontend/src/services/supplierQuotaService.ts`

## Description

_Auto-generated from `frontend/src/services/supplierQuotaService.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../types/supplierQuota` | `SupplierAccount`, `SupplierAccountCreate`, `SupplierCapacity`, `SupplierCapacityRead`, `SupplierLedgerPage`, `SupplierObservationCreate` | Declaration | erased |
| `./api` | `api` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `supplierQuotaService` |
| Constants | `supplierQuotaService` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/QuotaAccountPanel.tsx"]
    n1["frontend/src/components/team/QuotaAdministration.tsx"]
    n2["frontend/src/components/team/QuotaCostLimits.tsx"]
    n3["frontend/src/components/team/QuotaLedger.tsx"]
    n4["frontend/src/components/team/QuotaModelWeights.tsx"]
    n5["frontend/src/services/api.ts"]
    n6["frontend/src/services/supplierQuotaService.contract.test.ts"]
    n7["frontend/src/services/supplierQuotaService.ts"]
    n8["frontend/src/types/supplierQuota.ts"]
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n7
    n0 --> n8
    n1 --> n0
    n1 --> n7
    n1 --> n8
    n2 --> n7
    n2 --> n8
    n3 --> n7
    n3 --> n8
    n4 --> n7
    n4 --> n8
    n6 --> n7
    n7 --> n5
    n7 --> n8
    click n0 "../modules/QuotaAccountPanel.md"
    click n1 "../modules/QuotaAdministration.md"
    click n2 "../modules/QuotaCostLimits.md"
    click n3 "../modules/QuotaLedger.md"
    click n4 "../modules/QuotaModelWeights.md"
    click n5 "../modules/api.md"
    click n6 "../modules/supplierQuotaService.contract.test.md"
    click n7 "../modules/supplierQuotaService.md"
    click n8 "../modules/supplierQuota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [QuotaAccountPanel](../modules/QuotaAccountPanel.md) |
| Inbound | [QuotaAdministration](../modules/QuotaAdministration.md) |
| Inbound | [QuotaCostLimits](../modules/QuotaCostLimits.md) |
| Inbound | [QuotaLedger](../modules/QuotaLedger.md) |
| Inbound | [QuotaModelWeights](../modules/QuotaModelWeights.md) |
| Inbound | [supplierQuotaService.contract.test](../modules/supplierQuotaService.contract.test.md) |
| Outbound | [api](../modules/api.md) |
| Outbound | [supplierQuota](../modules/supplierQuota.md) |
