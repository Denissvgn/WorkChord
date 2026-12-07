# AdminAccessPanel Module

**Path:** `frontend/src/components/settings/AdminAccessPanel.tsx`

## Description

_Auto-generated from `frontend/src/components/settings/AdminAccessPanel.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/LocalAdminCodeForm` | `LocalAdminCodeForm` | — | compiler-dependent |
| `../../features/identity/adminUnlockPath` | `signInAgainUrl`, `useAdminUnlockPath` | — | compiler-dependent |
| `../../features/identity/identityContext` | `useIdentity` | — | compiler-dependent |
| `../../hooks/useAdminAccess` | `useAdminAccess` | — | compiler-dependent |
| `../../services/stepUp` | `requestStepUp` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/buttonStyles` | `buttonClassName` | — | compiler-dependent |
| `lucide-react` | `LogIn`, `ShieldCheck` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AdminAccessPanel` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/admin/AgentAdminSession.test.tsx"]
    n1["frontend/src/components/admin/useAdminUnlock.tsx"]
    n2["frontend/src/components/common/Button.tsx"]
    n3["frontend/src/components/common/buttonStyles.ts"]
    n4["frontend/src/components/settings/AdminAccessPanel.test.tsx"]
    n5["frontend/src/components/settings/AdminAccessPanel.tsx"]
    n6["frontend/src/features/identity/adminUnlockPath.ts"]
    n7["frontend/src/features/identity/identityContext.ts"]
    n8["frontend/src/features/identity/LocalAdminCodeForm.tsx"]
    n9["frontend/src/hooks/useAdminAccess.ts"]
    n10["frontend/src/pages/SettingsPage.tsx"]
    n11["frontend/src/services/stepUp.ts"]
    n0 --> n5
    n0 --> n9
    n1 --> n5
    n1 --> n6
    n2 --> n3
    n4 --> n5
    n4 --> n11
    n5 --> n2
    n5 --> n3
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n5 --> n11
    n6 --> n7
    n8 --> n2
    n8 --> n7
    n9 --> n7
    n10 --> n1
    n10 --> n2
    n10 --> n5
    n10 --> n9
    click n0 "../modules/AgentAdminSession.test.md"
    click n1 "../modules/useAdminUnlock.md"
    click n2 "../modules/Button.md"
    click n3 "../modules/buttonStyles.md"
    click n4 "../modules/AdminAccessPanel.test.md"
    click n5 "../modules/AdminAccessPanel.md"
    click n6 "../modules/adminUnlockPath.md"
    click n7 "../modules/identityContext.md"
    click n8 "../modules/LocalAdminCodeForm.md"
    click n9 "../modules/useAdminAccess.md"
    click n10 "../modules/SettingsPage.md"
    click n11 "../modules/stepUp.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentAdminSession.test](../modules/AgentAdminSession.test.md) |
| Inbound | [useAdminUnlock](../modules/useAdminUnlock.md) |
| Inbound | [AdminAccessPanel.test](../modules/AdminAccessPanel.test.md) |
| Inbound | [SettingsPage](../modules/SettingsPage.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [buttonStyles](../modules/buttonStyles.md) |
| Outbound | [adminUnlockPath](../modules/adminUnlockPath.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [LocalAdminCodeForm](../modules/LocalAdminCodeForm.md) |
| Outbound | [useAdminAccess](../modules/useAdminAccess.md) |
| Outbound | [stepUp](../modules/stepUp.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AdminAccessPanel` | <pre><code>&#40;&#123;&#10;    headingLevel &#61; 2&#44;&#10;    saveVariant &#61; &#39;primary&#39;&#44;&#10;    onAccepted&#44;&#10;&#125;&#58; &#123;&#10;    headingLevel&#63;&#58; 2 &#124; 3&#59;&#10;    &#47;&#42;&#42; Secondary when the page around the panel already leads with a primary action&#46; &#42;&#47;&#10;    saveVariant&#63;&#58; &#39;primary&#39; &#124; &#39;secondary&#39;&#59;&#10;    &#47;&#42;&#42; Called once the server has confirmed this browser&#44; for a host that closes the panel and moves focus&#46; &#42;&#47;&#10;    onAccepted&#63;&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | Settings → Access, admin part: whether the admin view is on for this session and what a person |
