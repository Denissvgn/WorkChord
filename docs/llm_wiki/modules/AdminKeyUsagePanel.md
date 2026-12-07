# AdminKeyUsagePanel Module

**Path:** `frontend/src/components/settings/AdminKeyUsagePanel.tsx`

## Description

_Auto-generated from `frontend/src/components/settings/AdminKeyUsagePanel.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/identityService` | `identityService` | — | compiler-dependent |
| `../../hooks/useAdminAccess` | `useAdminAccess` | — | compiler-dependent |
| `../../utils/formatDate` | `formatDateTime` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `lucide-react` | `KeyRound` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AdminKeyUsagePanel` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/settings/AdminKeyUsagePanel.test.tsx"]
    n2["frontend/src/components/settings/AdminKeyUsagePanel.tsx"]
    n3["frontend/src/features/identity/identityService.ts"]
    n4["frontend/src/hooks/useAdminAccess.ts"]
    n5["frontend/src/pages/SettingsPage.tsx"]
    n6["frontend/src/utils/formatDate.ts"]
    n1 --> n2
    n1 --> n3
    n2 --> n0
    n2 --> n3
    n2 --> n4
    n2 --> n6
    n5 --> n0
    n5 --> n2
    n5 --> n4
    click n0 "../modules/Button.md"
    click n1 "../modules/AdminKeyUsagePanel.test.md"
    click n2 "../modules/AdminKeyUsagePanel.md"
    click n3 "../modules/identityService.md"
    click n4 "../modules/useAdminAccess.md"
    click n5 "../modules/SettingsPage.md"
    click n6 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AdminKeyUsagePanel.test](../modules/AdminKeyUsagePanel.test.md) |
| Inbound | [SettingsPage](../modules/SettingsPage.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [useAdminAccess](../modules/useAdminAccess.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AdminKeyUsagePanel` | `()` | — | For admins: whether the static admin key is set and when, and from what kind of client, it was last used. |
