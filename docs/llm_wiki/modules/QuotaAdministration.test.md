# QuotaAdministration.test Module

**Path:** `frontend/src/components/team/QuotaAdministration.test.tsx`

## Description

_Auto-generated from `frontend/src/components/team/QuotaAdministration.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../test/identityFixtures` | `adminIdentity`, `confirmedLocalIdentity`, `localIdentity`, `memberIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/supplierQuota` | `QuotaObservation`, `SupplierAccount`, `SupplierCapacityRead` | Declaration | erased |
| `../capacity/PlanQuotaWindows` | `PlanQuotaWindows` | — | compiler-dependent |
| `./ConnectSupplierAccount` | `ConnectSupplierAccount` | — | compiler-dependent |
| `./QuotaAdministration` | `QuotaAdministration` | — | compiler-dependent |
| `./quotaAdminModel` | `checkAllocations`, `formatReadingTime` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `service`, `roster`, `NOW` |
| Module calls | `service = hoisted`, `mock`, `roster = hoisted`, `mock`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/PlanQuotaWindows.tsx"]
    n1["frontend/src/components/team/ConnectSupplierAccount.tsx"]
    n2["frontend/src/components/team/QuotaAdministration.test.tsx"]
    n3["frontend/src/components/team/QuotaAdministration.tsx"]
    n4["frontend/src/components/team/quotaAdminModel.ts"]
    n5["frontend/src/i18n/i18n.ts"]
    n6["frontend/src/test/identityFixtures.ts"]
    n7["frontend/src/test/renderWithProviders.tsx"]
    n8["frontend/src/types/supplierQuota.ts"]
    n0 --> n4
    n1 --> n4
    n1 --> n8
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n3 --> n4
    n3 --> n8
    n4 --> n8
    n7 --> n5
    click n0 "../modules/PlanQuotaWindows.md"
    click n1 "../modules/ConnectSupplierAccount.md"
    click n2 "../modules/QuotaAdministration.test.md"
    click n3 "../modules/QuotaAdministration.md"
    click n4 "../modules/quotaAdminModel.md"
    click n5 "../modules/i18n.md"
    click n6 "../modules/identityFixtures.md"
    click n7 "../modules/renderWithProviders.md"
    click n8 "../modules/supplierQuota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [PlanQuotaWindows](../modules/PlanQuotaWindows.md) |
| Outbound | [ConnectSupplierAccount](../modules/ConnectSupplierAccount.md) |
| Outbound | [QuotaAdministration](../modules/QuotaAdministration.md) |
| Outbound | [quotaAdminModel](../modules/quotaAdminModel.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [supplierQuota](../modules/supplierQuota.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
