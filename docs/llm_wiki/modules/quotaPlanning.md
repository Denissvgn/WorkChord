# quotaPlanning Module

**Path:** `frontend/src/components/capacity/quotaPlanning.ts`

## Description

_Auto-generated from `frontend/src/components/capacity/quotaPlanning.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/quota` | `QuotaDecimal`, `QuotaUtilization` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AccountShare`, `PLANNED_SHARE_WARNING_PERCENT`, `QuotaEffect`, `TARGET_SUM_LIMIT_PERCENT`, `accountShare`, `currentEffect`, `effectAtTarget`, `quotaByMember`, `quotaKey`, `quotaNumber`, `targetSumExceeds` |
| Constants | `PLANNED_SHARE_WARNING_PERCENT`, `EPSILON`, `TARGET_SUM_LIMIT_PERCENT` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/CapacitySection.tsx"]
    n1["frontend/src/components/capacity/CapacityTable.tsx"]
    n2["frontend/src/components/capacity/QuotaCapacity.test.tsx"]
    n3["frontend/src/components/capacity/quotaPlanning.ts"]
    n4["frontend/src/components/capacity/QuotaTargetEditor.tsx"]
    n5["frontend/src/components/capacity/QuotaUtilizationPanel.tsx"]
    n6["frontend/src/types/quota.ts"]
    n0 --> n3
    n0 --> n5
    n0 --> n6
    n1 --> n3
    n1 --> n4
    n1 --> n6
    n2 --> n0
    n2 --> n3
    n2 --> n6
    n3 --> n6
    n4 --> n3
    n4 --> n6
    n5 --> n3
    n5 --> n6
    click n0 "../modules/CapacitySection.md"
    click n1 "../modules/CapacityTable.md"
    click n2 "../modules/QuotaCapacity.test.md"
    click n3 "../modules/quotaPlanning.md"
    click n4 "../modules/QuotaTargetEditor.md"
    click n5 "../modules/QuotaUtilizationPanel.md"
    click n6 "../modules/quota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [CapacitySection](../modules/CapacitySection.md) |
| Inbound | [CapacityTable](../modules/CapacityTable.md) |
| Inbound | [QuotaCapacity.test](../modules/QuotaCapacity.test.md) |
| Inbound | [QuotaTargetEditor](../modules/QuotaTargetEditor.md) |
| Inbound | [QuotaUtilizationPanel](../modules/QuotaUtilizationPanel.md) |
| Outbound | [quota](../modules/quota.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [QuotaEffect](../entities/QuotaEffect.md) | Interface | 14 | — | — |
| [AccountShare](../entities/AccountShare.md) | Interface | 61 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `quotaNumber` | `(value: QuotaDecimal \| null \| undefined) -> number \| null` | — | — |
| `effectAtTarget` | `(item: QuotaUtilization, target: number) -> QuotaEffect \| null` | — | What the model's quota would look like at another target, from the figures the server already returned. |
| `currentEffect` | `(item: QuotaUtilization) -> QuotaEffect \| null` | — | The effect at the stored target. |
| `quotaKey` | `(item: Pick<QuotaUtilization, 'account_id' \| 'catalog_key'>)` | — | — |
| `quotaByMember` | `(items: QuotaUtilization[] \| undefined)` | — | The row of each capacity member that plans by quota, by the member's id. |
| `accountShare` | `(items: QuotaUtilization[], accountId: number, draft?: { catalogKey: string; target: number \| null }) -> AccountShare` | — | One supplier account across its models. A model's planned units over the account's projected units is its |
| `targetSumExceeds` | `(share: AccountShare)` | — | — |
