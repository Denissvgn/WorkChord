# QuotaCapacity.test Module

**Path:** `frontend/src/components/capacity/QuotaCapacity.test.tsx`

## Description

_Auto-generated from `frontend/src/components/capacity/QuotaCapacity.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/iteration` | `Iteration` | Declaration | erased |
| `../../types/quota` | `QuotaUtilization`, `SupplierQuotaIssue` | Declaration | erased |
| `../../types/team` | `TeamMember` | Declaration | erased |
| `./CapacitySection` | `CapacitySection` | — | compiler-dependent |
| `./TeamList` | `TeamList` | — | compiler-dependent |
| `./quotaPlanning` | `quotaByMember`, `effectAtTarget` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it`, `vi`, `beforeEach` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `team`, `iterations`, `subscription`, `account`, `overcommitIssue` |
| Module calls | `team = hoisted`, `mock`, `iterations = hoisted`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/CapacitySection.tsx"]
    n1["frontend/src/components/capacity/QuotaCapacity.test.tsx"]
    n2["frontend/src/components/capacity/quotaPlanning.ts"]
    n3["frontend/src/components/capacity/TeamList.tsx"]
    n4["frontend/src/i18n/i18n.ts"]
    n5["frontend/src/test/renderWithProviders.tsx"]
    n6["frontend/src/types/iteration.ts"]
    n7["frontend/src/types/quota.ts"]
    n8["frontend/src/types/team.ts"]
    n0 --> n2
    n0 --> n3
    n0 --> n6
    n0 --> n7
    n0 --> n8
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n2 --> n7
    n3 --> n7
    n3 --> n8
    n5 --> n4
    n6 --> n7
    click n0 "../modules/CapacitySection.md"
    click n1 "../modules/QuotaCapacity.test.md"
    click n2 "../modules/quotaPlanning.md"
    click n3 "../modules/TeamList.md"
    click n4 "../modules/i18n.md"
    click n5 "../modules/renderWithProviders.md"
    click n6 "../modules/types_iteration.md"
    click n7 "../modules/quota.md"
    click n8 "../modules/types_team.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [CapacitySection](../modules/CapacitySection.md) |
| Outbound | [quotaPlanning](../modules/quotaPlanning.md) |
| Outbound | [TeamList](../modules/TeamList.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_iteration](../modules/types_iteration.md) |
| Outbound | [quota](../modules/quota.md) |
| Outbound | [types_team](../modules/types_team.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
