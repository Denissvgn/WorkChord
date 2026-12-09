# identityBanners.test Module

**Path:** `frontend/src/components/layout/identityBanners.test.tsx`

## Description

_Auto-generated from `frontend/src/components/layout/identityBanners.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/IdentityProvider` | `IdentityProvider` | — | compiler-dependent |
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../services/api` | `IDENTITY_EXPIRED_EVENT` | — | compiler-dependent |
| `../../test/adminSession` | `revokeTestAdmin` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `./AppShell` | `AppShell` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen` | — | compiler-dependent |
| `node:fs` | `readFileSync` | — | compiler-dependent |
| `node:path` | `resolve` | — | compiler-dependent |
| `react` | `ReactNode` | Declaration | erased |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `service`, `css`, `person`, `expiredSession` |
| Module calls | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `css = readFileSync`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/layout/AppShell.tsx"]
    n1["frontend/src/components/layout/identityBanners.test.tsx"]
    n2["frontend/src/features/identity/IdentityProvider.tsx"]
    n3["frontend/src/i18n/i18n.ts"]
    n4["frontend/src/services/api.ts"]
    n5["frontend/src/test/adminSession.ts"]
    n6["frontend/src/test/renderWithProviders.tsx"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n2 --> n3
    n2 --> n4
    n6 --> n3
    n6 --> n5
    click n0 "../modules/AppShell.md"
    click n1 "../modules/identityBanners.test.md"
    click n2 "../modules/IdentityProvider.md"
    click n3 "../modules/i18n.md"
    click n4 "../modules/api.md"
    click n5 "../modules/adminSession.md"
    click n6 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [AppShell](../modules/AppShell.md) |
| Outbound | [IdentityProvider](../modules/IdentityProvider.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [api](../modules/api.md) |
| Outbound | [adminSession](../modules/adminSession.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |
