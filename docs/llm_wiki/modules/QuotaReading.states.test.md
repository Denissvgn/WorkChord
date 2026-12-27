# QuotaReading.states.test Module

**Path:** `frontend/src/components/capacity/QuotaReading.states.test.tsx`

## Description

_Auto-generated from `frontend/src/components/capacity/QuotaReading.states.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../test/identityFixtures` | `confirmedLocalIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/supplierQuota` | `QuotaObservation` | Declaration | erased |
| `../team/quotaAdminModel` | `formatReadingTime` | — | compiler-dependent |
| `./QuotaReading` | `QuotaReading` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `NOW`, `RESET`, `nothingRead`, `booked`, `M`, `B`, `SEEN`, `CMD`, `OPEN_LINK`, `NEXT`, `WAITS`, `STATE`, `AGO`, `L`, `ROWS`, `RAN_OUT` |
| Module calls | `beforeEach`, `afterEach`, `describe.each(['en', 'ru'] as const)` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/QuotaReading.states.test.tsx"]
    n1["frontend/src/components/capacity/QuotaReading.tsx"]
    n2["frontend/src/components/team/quotaAdminModel.ts"]
    n3["frontend/src/i18n/i18n.ts"]
    n4["frontend/src/test/identityFixtures.ts"]
    n5["frontend/src/test/renderWithProviders.tsx"]
    n6["frontend/src/types/supplierQuota.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n1 --> n2
    n1 --> n6
    n2 --> n6
    n5 --> n3
    click n0 "../modules/QuotaReading.states.test.md"
    click n1 "../modules/frontend_src_components_capacity_QuotaReading.md"
    click n2 "../modules/quotaAdminModel.md"
    click n3 "../modules/i18n.md"
    click n4 "../modules/identityFixtures.md"
    click n5 "../modules/renderWithProviders.md"
    click n6 "../modules/supplierQuota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [frontend_src_components_capacity_QuotaReading](../modules/frontend_src_components_capacity_QuotaReading.md) |
| Outbound | [quotaAdminModel](../modules/quotaAdminModel.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [supplierQuota](../modules/supplierQuota.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Words](../entities/Words.md) | Interface | 29 | — | — |
| [Row](../entities/QuotaReading.states.test_Row.md) | Interface | 30 | — | — |
| [Lang](../entities/Lang.md) | Type alias | 125 | `'en' \| 'ru'` | — |
