# AdminMembersPanel Module

**Path:** `frontend/src/components/settings/AdminMembersPanel.tsx`

## Description

_Auto-generated from `frontend/src/components/settings/AdminMembersPanel.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/identityContext` | `useIdentity` | — | compiler-dependent |
| `../../features/identity/identityService` | `WorkspacePrincipal`, `WorkspaceRole` | Declaration | erased |
| `../../features/identity/identityService` | `identityService` | — | compiler-dependent |
| `../../utils/apiError` | `getApiErrorMessage`, `normalizeApiError` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Modal` | `Modal` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../common/Textarea` | `Textarea` | — | compiler-dependent |
| `../feedback/toast` | `ToastContext` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `lucide-react` | `UserCog` | — | compiler-dependent |
| `react` | `FormEvent` | Declaration | erased |
| `react` | `useContext`, `useId`, `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AdminMembersPanel` |
| Constants | `ROLES` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/Modal.tsx"]
    n2["frontend/src/components/common/Select.tsx"]
    n3["frontend/src/components/common/Textarea.tsx"]
    n4["frontend/src/components/feedback/toast.ts"]
    n5["frontend/src/components/settings/AdminMembersPanel.test.tsx"]
    n6["frontend/src/components/settings/AdminMembersPanel.tsx"]
    n7["frontend/src/features/identity/identityContext.ts"]
    n8["frontend/src/features/identity/identityService.ts"]
    n9["frontend/src/pages/SettingsPage.tsx"]
    n10["frontend/src/utils/apiError.ts"]
    n5 --> n6
    n5 --> n8
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n6 --> n7
    n6 --> n8
    n6 --> n10
    n7 --> n8
    n9 --> n0
    n9 --> n6
    click n0 "../modules/Button.md"
    click n1 "../modules/Modal.md"
    click n2 "../modules/Select.md"
    click n3 "../modules/Textarea.md"
    click n4 "../modules/toast.md"
    click n5 "../modules/AdminMembersPanel.test.md"
    click n6 "../modules/AdminMembersPanel.md"
    click n7 "../modules/identityContext.md"
    click n8 "../modules/identityService.md"
    click n9 "../modules/SettingsPage.md"
    click n10 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AdminMembersPanel.test](../modules/AdminMembersPanel.test.md) |
| Inbound | [SettingsPage](../modules/SettingsPage.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Modal](../modules/Modal.md) |
| Outbound | [Select](../modules/Select.md) |
| Outbound | [Textarea](../modules/Textarea.md) |
| Outbound | [toast](../modules/toast.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Change](../entities/Change.md) | Interface | 22 | — | — |
| [GrantableRole](../entities/GrantableRole.md) | Type alias | 16 | `'owner' \| 'operator' \| 'member'` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AdminMembersPanel` | `()` | — | An owner grants and revokes admin access here. Each change is confirmed in a dialog that names the |
