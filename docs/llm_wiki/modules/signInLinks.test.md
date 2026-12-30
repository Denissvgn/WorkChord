# signInLinks.test Module

**Path:** `frontend/src/features/identity/signInLinks.test.tsx`

## Description

_Auto-generated from `frontend/src/features/identity/signInLinks.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../components/tasks/TaskForm` | `TaskForm` | — | compiler-dependent |
| `../../test/identityFixtures` | `memberIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `./AccountMenu` | `IdentityBadge` | — | compiler-dependent |
| `./IdentityBanners` | `IdentityBanners` | — | compiler-dependent |
| `./identityContext` | `IdentityContext` | — | compiler-dependent |
| `@testing-library/react` | `fireEvent`, `screen`, `within` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `expired`, `DRAWN`, `LATER`, `LINKS` |
| Module calls | `mock`, `mock`, `mock`, `expired = memberIdentity`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/tasks/TaskForm.tsx"]
    n1["frontend/src/features/identity/AccountMenu.tsx"]
    n2["frontend/src/features/identity/IdentityBanners.tsx"]
    n3["frontend/src/features/identity/identityContext.ts"]
    n4["frontend/src/features/identity/signInLinks.test.tsx"]
    n5["frontend/src/test/identityFixtures.ts"]
    n6["frontend/src/test/renderWithProviders.tsx"]
    n0 --> n3
    n1 --> n3
    n2 --> n3
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n6 --> n3
    click n0 "../modules/TaskForm.md"
    click n1 "../modules/AccountMenu.md"
    click n2 "../modules/IdentityBanners.md"
    click n3 "../modules/identityContext.md"
    click n4 "../modules/signInLinks.test.md"
    click n5 "../modules/identityFixtures.md"
    click n6 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [TaskForm](../modules/TaskForm.md) |
| Outbound | [AccountMenu](../modules/AccountMenu.md) |
| Outbound | [IdentityBanners](../modules/IdentityBanners.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
