# AdminAccessGate Module

**Path:** `frontend/src/components/settings/AdminAccessGate.tsx`

## Description

_Auto-generated from `frontend/src/components/settings/AdminAccessGate.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../hooks/useAdminAccess` | `useAdminAccess`, `useKeylessReader` | — | compiler-dependent |
| `../admin/AdminLockedSurface` | `AdminSurface` | Specifier | compiler-dependent |
| `../admin/AdminLockedSurface` | `AdminLockedSurface` | — | compiler-dependent |
| `../admin/AdminUnlockButton` | `AdminUnlockButton` | — | compiler-dependent |
| `../admin/useAdminUnlock` | `useAdminUnlock` | — | compiler-dependent |
| `./sharedUnlock` | `SettingsReadOnlyContext`, `useSharedUnlock` | — | compiler-dependent |
| `lucide-react` | `LockKeyhole` | — | compiler-dependent |
| `react` | `ReactNode` | Declaration | erased |
| `react` | `useId` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AdminAccessGate` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/admin/AdminLockedSurface.tsx"]
    n1["frontend/src/components/admin/AdminUnlockButton.tsx"]
    n2["frontend/src/components/admin/AgentAdminSession.test.tsx"]
    n3["frontend/src/components/admin/useAdminUnlock.tsx"]
    n4["frontend/src/components/settings/AdminAccessGate.test.tsx"]
    n5["frontend/src/components/settings/AdminAccessGate.tsx"]
    n6["frontend/src/components/settings/GitHubSettingsPanel.tsx"]
    n7["frontend/src/components/settings/sharedUnlock.ts"]
    n8["frontend/src/components/tasks/PipelineView.tsx"]
    n9["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n10["frontend/src/hooks/useAdminAccess.ts"]
    n11["frontend/src/pages/SettingsPage.tsx"]
    n0 --> n1
    n0 --> n3
    n1 --> n3
    n2 --> n0
    n2 --> n5
    n2 --> n10
    n4 --> n5
    n5 --> n0
    n5 --> n1
    n5 --> n3
    n5 --> n7
    n5 --> n10
    n6 --> n5
    n6 --> n7
    n8 --> n5
    n9 --> n5
    n9 --> n10
    n11 --> n1
    n11 --> n3
    n11 --> n5
    n11 --> n6
    n11 --> n7
    n11 --> n10
    click n0 "../modules/AdminLockedSurface.md"
    click n1 "../modules/AdminUnlockButton.md"
    click n2 "../modules/AgentAdminSession.test.md"
    click n3 "../modules/useAdminUnlock.md"
    click n4 "../modules/AdminAccessGate.test.md"
    click n5 "../modules/AdminAccessGate.md"
    click n6 "../modules/GitHubSettingsPanel.md"
    click n7 "../modules/sharedUnlock.md"
    click n8 "../modules/PipelineView.md"
    click n9 "../modules/AgentManifestWorkflow.md"
    click n10 "../modules/useAdminAccess.md"
    click n11 "../modules/SettingsPage.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentAdminSession.test](../modules/AgentAdminSession.test.md) |
| Inbound | [AdminAccessGate.test](../modules/AdminAccessGate.test.md) |
| Inbound | [GitHubSettingsPanel](../modules/GitHubSettingsPanel.md) |
| Inbound | [PipelineView](../modules/PipelineView.md) |
| Inbound | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) |
| Inbound | [SettingsPage](../modules/SettingsPage.md) |
| Outbound | [AdminLockedSurface](../modules/AdminLockedSurface.md) |
| Outbound | [AdminUnlockButton](../modules/AdminUnlockButton.md) |
| Outbound | [useAdminUnlock](../modules/useAdminUnlock.md) |
| Outbound | [sharedUnlock](../modules/sharedUnlock.md) |
| Outbound | [useAdminAccess](../modules/useAdminAccess.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AdminAccessGateProps](../entities/AdminAccessGateProps.md) | Interface | 11 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AdminAccessGate` | <pre><code>&#40;&#123;&#10;    children&#44;&#10;    showPanel &#61; true&#44;&#10;    recovery&#44;&#10;    accessGranted&#44;&#10;    headingLevel &#61; 3&#44;&#10;    saveVariant &#61; &#39;primary&#39;&#44;&#10;    readable &#61; false&#44;&#10;    managesReadOnly &#61; false&#44;&#10;    surface &#61; &#39;settings&#39;&#44;&#10;&#125;&#58; AdminAccessGateProps&#41;</code></pre> | — | — |
