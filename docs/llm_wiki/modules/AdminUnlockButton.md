# AdminUnlockButton Module

**Path:** `frontend/src/components/admin/AdminUnlockButton.tsx`

## Description

_Auto-generated from `frontend/src/components/admin/AdminUnlockButton.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/adminUnlockPath` | `useAdminUnlockPath` | — | compiler-dependent |
| `../../hooks/useAdminView` | `useAgentAdminSession` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `./useAdminUnlock` | `AdminUnlockState` | Declaration | erased |
| `react` | `ReactNode` | Declaration | erased |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AdminUnlockButton` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/admin/AdminLockedSurface.tsx"]
    n1["frontend/src/components/admin/AdminUnlockButton.tsx"]
    n2["frontend/src/components/admin/useAdminUnlock.tsx"]
    n3["frontend/src/components/common/Button.tsx"]
    n4["frontend/src/components/settings/AdminAccessGate.tsx"]
    n5["frontend/src/components/team/AgentModelAdministration.tsx"]
    n6["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n7["frontend/src/features/identity/adminUnlockPath.ts"]
    n8["frontend/src/hooks/useAdminView.ts"]
    n9["frontend/src/pages/SettingsPage.tsx"]
    n0 --> n1
    n0 --> n2
    n0 --> n7
    n0 --> n8
    n1 --> n2
    n1 --> n3
    n1 --> n7
    n1 --> n8
    n2 --> n7
    n2 --> n8
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n8
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n9 --> n1
    n9 --> n2
    n9 --> n3
    n9 --> n4
    click n0 "../modules/AdminLockedSurface.md"
    click n1 "../modules/AdminUnlockButton.md"
    click n2 "../modules/useAdminUnlock.md"
    click n3 "../modules/Button.md"
    click n4 "../modules/AdminAccessGate.md"
    click n5 "../modules/AgentModelAdministration.md"
    click n6 "../modules/ConnectAgentSteps.md"
    click n7 "../modules/adminUnlockPath.md"
    click n8 "../modules/useAdminView.md"
    click n9 "../modules/SettingsPage.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AdminLockedSurface](../modules/AdminLockedSurface.md) |
| Inbound | [AdminAccessGate](../modules/AdminAccessGate.md) |
| Inbound | [AgentModelAdministration](../modules/AgentModelAdministration.md) |
| Inbound | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) |
| Inbound | [SettingsPage](../modules/SettingsPage.md) |
| Outbound | [useAdminUnlock](../modules/useAdminUnlock.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [adminUnlockPath](../modules/adminUnlockPath.md) |
| Outbound | [useAdminView](../modules/useAdminView.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AdminUnlockButton` | <pre><code>&#40;&#123; controls&#44; variant &#61; &#39;secondary&#39;&#44; size&#44; describedBy&#44; children &#125;&#58; &#123;&#10;    controls&#58; AdminUnlockState&#91;&#39;controls&#39;&#93;&#59;&#10;    variant&#63;&#58; &#39;primary&#39; &#124; &#39;secondary&#39;&#59;&#10;    size&#63;&#58; &#39;sm&#39;&#59;&#10;    describedBy&#63;&#58; string&#59;&#10;    children&#63;&#58; ReactNode&#59;&#10;&#125;&#41;</code></pre> | — | The button that opens the unlock. `describedBy` names the explanation it belongs to. Absent when no unlock could succeed, except in an agent's read-only admin session, where it shows disabled with its reason. |
