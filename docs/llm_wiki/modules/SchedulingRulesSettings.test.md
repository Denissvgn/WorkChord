# SchedulingRulesSettings.test Module

**Path:** `frontend/src/components/settings/SchedulingRulesSettings.test.tsx`

## Description

_Auto-generated from `frontend/src/components/settings/SchedulingRulesSettings.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../test/adminAccessMock` | `adminAccess` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/schedulingRules` | `SchedulingRules`, `SchedulingRulesResponse` | Declaration | erased |
| `./SchedulingRulesSettings` | `SchedulingRulesSettings` | — | compiler-dependent |
| `@testing-library/react` | `act`, `fireEvent`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `adminAccessMock`, `schedulingRulesServiceMock` |
| Module calls | `adminAccessMock = hoisted`, `schedulingRulesServiceMock = hoisted`, `mock`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/settings/SchedulingRulesSettings.test.tsx"]
    n1["frontend/src/components/settings/SchedulingRulesSettings.tsx"]
    n2["frontend/src/test/adminAccessMock.ts"]
    n3["frontend/src/test/renderWithProviders.tsx"]
    n4["frontend/src/types/schedulingRules.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n1 --> n4
    click n0 "../modules/SchedulingRulesSettings.test.md"
    click n1 "../modules/SchedulingRulesSettings.md"
    click n2 "../modules/adminAccessMock.md"
    click n3 "../modules/renderWithProviders.md"
    click n4 "../modules/schedulingRules.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [SchedulingRulesSettings](../modules/SchedulingRulesSettings.md) |
| Outbound | [adminAccessMock](../modules/adminAccessMock.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [schedulingRules](../modules/schedulingRules.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
