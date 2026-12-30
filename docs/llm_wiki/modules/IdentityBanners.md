# IdentityBanners Module

**Path:** `frontend/src/features/identity/IdentityBanners.tsx`

## Description

_Auto-generated from `frontend/src/features/identity/IdentityBanners.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./adminUnlockPath` | `refreshSignInAgain` | — | compiler-dependent |
| `./identityContext` | `useIdentity` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `IdentityBanners` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/layout/AppShell.tsx"]
    n1["frontend/src/features/identity/adminUnlockPath.ts"]
    n2["frontend/src/features/identity/IdentityBanners.tsx"]
    n3["frontend/src/features/identity/identityContext.ts"]
    n4["frontend/src/features/identity/IdentityProvider.tsx"]
    n5["frontend/src/features/identity/signInLinks.test.tsx"]
    n0 --> n2
    n0 --> n3
    n1 --> n3
    n2 --> n1
    n2 --> n3
    n4 --> n2
    n4 --> n3
    n5 --> n2
    n5 --> n3
    click n0 "../modules/AppShell.md"
    click n1 "../modules/adminUnlockPath.md"
    click n2 "../modules/IdentityBanners.md"
    click n3 "../modules/identityContext.md"
    click n4 "../modules/IdentityProvider.md"
    click n5 "../modules/signInLinks.test.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AppShell](../modules/AppShell.md) |
| Inbound | [IdentityProvider](../modules/IdentityProvider.md) |
| Inbound | [signInLinks.test](../modules/signInLinks.test.md) |
| Outbound | [adminUnlockPath](../modules/adminUnlockPath.md) |
| Outbound | [identityContext](../modules/identityContext.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `IdentityBanners` | `()` | — | The notices about the person's session: it expired, signing out failed, or the account has no |
