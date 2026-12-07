# adminUnlockPath Module

**Path:** `frontend/src/features/identity/adminUnlockPath.ts`

## Description

_Auto-generated from `frontend/src/features/identity/adminUnlockPath.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./adminState` | `isAdminIdentity` | — | compiler-dependent |
| `./identityContext` | `useIdentity` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AdminUnlockPath`, `AdminUnlockReason`, `signInAgainUrl`, `useAdminUnlockPath` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/admin/AdminLockedSurface.tsx"]
    n1["frontend/src/components/admin/AdminUnlockButton.tsx"]
    n2["frontend/src/components/admin/useAdminUnlock.tsx"]
    n3["frontend/src/components/settings/AdminAccessPanel.tsx"]
    n4["frontend/src/features/identity/AccountMenu.tsx"]
    n5["frontend/src/features/identity/adminState.ts"]
    n6["frontend/src/features/identity/adminUnlockPath.ts"]
    n7["frontend/src/features/identity/identityContext.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n6
    n1 --> n2
    n1 --> n6
    n2 --> n3
    n2 --> n6
    n3 --> n6
    n3 --> n7
    n4 --> n6
    n4 --> n7
    n6 --> n5
    n6 --> n7
    click n0 "../modules/AdminLockedSurface.md"
    click n1 "../modules/AdminUnlockButton.md"
    click n2 "../modules/useAdminUnlock.md"
    click n3 "../modules/AdminAccessPanel.md"
    click n4 "../modules/AccountMenu.md"
    click n5 "../modules/adminState.md"
    click n6 "../modules/adminUnlockPath.md"
    click n7 "../modules/identityContext.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AdminLockedSurface](../modules/AdminLockedSurface.md) |
| Inbound | [AdminUnlockButton](../modules/AdminUnlockButton.md) |
| Inbound | [useAdminUnlock](../modules/useAdminUnlock.md) |
| Inbound | [AdminAccessPanel](../modules/AdminAccessPanel.md) |
| Inbound | [AccountMenu](../modules/AccountMenu.md) |
| Outbound | [adminState](../modules/adminState.md) |
| Outbound | [identityContext](../modules/identityContext.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AdminUnlockPath](../entities/AdminUnlockPath.md) | Type alias | 11 | `'local_code' \| 'sign_in' \| 'none'` | How a session could turn the admin view on, as the server's own answer allows it. |
| [AdminUnlockReason](../entities/AdminUnlockReason.md) | Type alias | 12 | `'on' \| 'observer' \| 'not_admin' \| 'local' \| 'signed_out'` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useAdminUnlockPath` | `() -> { path: AdminUnlockPath; reason: AdminUnlockReason }` | — | — |
| `signInAgainUrl` | `()` | — | Address that signs the person in again and returns them to this page. |
