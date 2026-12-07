# useAdminUnlock Module

**Path:** `frontend/src/components/admin/useAdminUnlock.tsx`

## Description

_Auto-generated from `frontend/src/components/admin/useAdminUnlock.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/adminUnlockPath` | `useAdminUnlockPath` | — | compiler-dependent |
| `../../hooks/useAdminView` | `useAgentAdminSession` | — | compiler-dependent |
| `../feedback/toast` | `ToastContext` | — | compiler-dependent |
| `../settings/AdminAccessPanel` | `AdminAccessPanel` | — | compiler-dependent |
| `react` | `useCallback`, `useContext`, `useId`, `useMemo`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AdminUnlockState`, `useAdminUnlock` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/admin/AdminLockedSurface.tsx"]
    n1["frontend/src/components/admin/AdminUnlockButton.tsx"]
    n2["frontend/src/components/admin/useAdminUnlock.tsx"]
    n3["frontend/src/components/feedback/toast.ts"]
    n4["frontend/src/components/settings/AdminAccessGate.tsx"]
    n5["frontend/src/components/settings/AdminAccessPanel.tsx"]
    n6["frontend/src/components/team/AgentModelAdministration.tsx"]
    n7["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n8["frontend/src/features/identity/adminUnlockPath.ts"]
    n9["frontend/src/hooks/useAdminView.ts"]
    n10["frontend/src/pages/SettingsPage.tsx"]
    n0 --> n1
    n0 --> n2
    n0 --> n8
    n0 --> n9
    n1 --> n2
    n1 --> n8
    n1 --> n9
    n2 --> n3
    n2 --> n5
    n2 --> n8
    n2 --> n9
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n5 --> n8
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n9
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n10 --> n1
    n10 --> n2
    n10 --> n4
    n10 --> n5
    click n0 "../modules/AdminLockedSurface.md"
    click n1 "../modules/AdminUnlockButton.md"
    click n2 "../modules/useAdminUnlock.md"
    click n3 "../modules/toast.md"
    click n4 "../modules/AdminAccessGate.md"
    click n5 "../modules/AdminAccessPanel.md"
    click n6 "../modules/AgentModelAdministration.md"
    click n7 "../modules/ConnectAgentSteps.md"
    click n8 "../modules/adminUnlockPath.md"
    click n9 "../modules/useAdminView.md"
    click n10 "../modules/SettingsPage.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AdminLockedSurface](../modules/AdminLockedSurface.md) |
| Inbound | [AdminUnlockButton](../modules/AdminUnlockButton.md) |
| Inbound | [AdminAccessGate](../modules/AdminAccessGate.md) |
| Inbound | [AgentModelAdministration](../modules/AgentModelAdministration.md) |
| Inbound | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) |
| Inbound | [SettingsPage](../modules/SettingsPage.md) |
| Outbound | [toast](../modules/toast.md) |
| Outbound | [AdminAccessPanel](../modules/AdminAccessPanel.md) |
| Outbound | [adminUnlockPath](../modules/adminUnlockPath.md) |
| Outbound | [useAdminView](../modules/useAdminView.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AdminUnlockOptions](../entities/AdminUnlockOptions.md) | Interface | 8 | — | — |
| [AdminUnlockState](../entities/AdminUnlockState.md) | Type alias | 60 | `ReturnType<typeof useAdminUnlock>` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useAdminUnlock` | `({ returnFocusTo, defaultOpen = false, headingLevel = 3, saveVariant, keepOpenAfterUnlock = false }: AdminUnlockOptions = {})` | — | The one entry point for turning the admin view on. Every locked surface and header control |
