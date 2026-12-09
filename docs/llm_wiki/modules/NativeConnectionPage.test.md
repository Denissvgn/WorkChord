# NativeConnectionPage.test Module

**Path:** `frontend/src/pages/NativeConnectionPage.test.tsx`

## Description

_Auto-generated from `frontend/src/pages/NativeConnectionPage.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../features/identity/identityContext` | `IdentityContext` | — | compiler-dependent |
| `../test/identityFixtures` | `memberIdentity` | — | compiler-dependent |
| `../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `./NativeConnectionPage` | `NativeConnectionPage` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `waitFor` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `service`, `request` |
| Module calls | `service = hoisted`, `mock`, `request = repeat`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/features/identity/identityContext.ts"]
    n1["frontend/src/pages/NativeConnectionPage.test.tsx"]
    n2["frontend/src/pages/NativeConnectionPage.tsx"]
    n3["frontend/src/test/identityFixtures.ts"]
    n4["frontend/src/test/renderWithProviders.tsx"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n2 --> n0
    n4 --> n0
    click n0 "../modules/identityContext.md"
    click n1 "../modules/NativeConnectionPage.test.md"
    click n2 "../modules/NativeConnectionPage.md"
    click n3 "../modules/identityFixtures.md"
    click n4 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [NativeConnectionPage](../modules/NativeConnectionPage.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
