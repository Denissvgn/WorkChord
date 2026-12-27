# PersonCapacity.test Module

**Path:** `frontend/src/components/tasks/PersonCapacity.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/PersonCapacity.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../test/identityFixtures` | `memberIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `./PersonCapacity` | `PersonCapacity` | — | compiler-dependent |
| `@testing-library/react` | `act`, `fireEvent`, `screen`, `waitFor` | — | compiler-dependent |
| `vitest` | `beforeEach`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `api` |
| Module calls | `api = hoisted`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it`, `it`, `it`, `it`, `it.each([
    ['observe', true],
    ['full', false],
] as const)`, `it` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/tasks/PersonCapacity.test.tsx"]
    n1["frontend/src/components/tasks/PersonCapacity.tsx"]
    n2["frontend/src/i18n/i18n.ts"]
    n3["frontend/src/test/identityFixtures.ts"]
    n4["frontend/src/test/renderWithProviders.tsx"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n4 --> n2
    click n0 "../modules/PersonCapacity.test.md"
    click n1 "../modules/PersonCapacity.md"
    click n2 "../modules/i18n.md"
    click n3 "../modules/identityFixtures.md"
    click n4 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [PersonCapacity](../modules/PersonCapacity.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
