# LocalProfilePicker Module

**Path:** `frontend/src/features/identity/LocalProfilePicker.tsx`

## Description

Lets a trusted-local browser choose the person profile it works as, or add one with only a name ("Add me"), and clear the choice. It lists person profiles only, saves through `PUT /auth/local-profile`, and calls `onChosen` so the identity is re-read. Used by the account menu in `IdentityProvider.tsx` and by My Work when the queue has no profile. The choice is a label for that browser's queue, never a verified identity.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../components/common/Button` | `Button` | — | compiler-dependent |
| `../../components/common/DisabledControl` | `DisabledControl` | — | compiler-dependent |
| `../../components/common/DisabledReason` | `DisabledReason` | — | compiler-dependent |
| `../../components/common/Select` | `Select` | — | compiler-dependent |
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `./identityService` | `WorkProfile` | Declaration | erased |
| `./identityService` | `identityService` | — | compiler-dependent |
| `./useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery` | — | compiler-dependent |
| `react` | `FormEvent` | Declaration | erased |
| `react` | `useId`, `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `LocalProfilePicker` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/DisabledControl.tsx"]
    n2["frontend/src/components/common/DisabledReason.tsx"]
    n3["frontend/src/components/common/Select.tsx"]
    n4["frontend/src/features/firstRun/GetStartedPanel.tsx"]
    n5["frontend/src/features/identity/AccountMenu.tsx"]
    n6["frontend/src/features/identity/identityService.ts"]
    n7["frontend/src/features/identity/LocalProfilePicker.tsx"]
    n8["frontend/src/features/identity/useReadOnly.ts"]
    n9["frontend/src/pages/MyWorkPage.tsx"]
    n10["frontend/src/services/teamService.ts"]
    n11["frontend/src/utils/apiError.ts"]
    n1 --> n2
    n4 --> n0
    n4 --> n7
    n5 --> n0
    n5 --> n1
    n5 --> n3
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n5 --> n10
    n5 --> n11
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n6
    n7 --> n8
    n7 --> n10
    n7 --> n11
    n8 --> n6
    n9 --> n0
    n9 --> n1
    n9 --> n3
    n9 --> n7
    n9 --> n8
    n9 --> n11
    click n0 "../modules/Button.md"
    click n1 "../modules/DisabledControl.md"
    click n2 "../modules/DisabledReason.md"
    click n3 "../modules/Select.md"
    click n4 "../modules/GetStartedPanel.md"
    click n5 "../modules/AccountMenu.md"
    click n6 "../modules/identityService.md"
    click n7 "../modules/LocalProfilePicker.md"
    click n8 "../modules/useReadOnly.md"
    click n9 "../modules/MyWorkPage.md"
    click n10 "../modules/teamService.md"
    click n11 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [GetStartedPanel](../modules/GetStartedPanel.md) |
| Inbound | [AccountMenu](../modules/AccountMenu.md) |
| Inbound | [MyWorkPage](../modules/MyWorkPage.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [DisabledControl](../modules/DisabledControl.md) |
| Outbound | [DisabledReason](../modules/DisabledReason.md) |
| Outbound | [Select](../modules/Select.md) |
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [useReadOnly](../modules/useReadOnly.md) |
| Outbound | [teamService](../modules/teamService.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `LocalProfilePicker` | `({ current, onChosen }: { current: WorkProfile \| null; onChosen: () => void })` | — | Lets a trusted-local session say which person it works as. The choice is |
