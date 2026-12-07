# StepUpPrompt Module

**Path:** `frontend/src/features/identity/StepUpPrompt.tsx`

## Description

_Auto-generated from `frontend/src/features/identity/StepUpPrompt.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../components/common/Button` | `Button` | — | compiler-dependent |
| `../../components/common/Modal` | `Modal` | — | compiler-dependent |
| `../../services/stepUp` | `currentStepUp`, `elevationSignInUrl`, `settleStepUp`, `subscribeStepUp` | — | compiler-dependent |
| `./LocalAdminCodeForm` | `LocalAdminCodeForm` | — | compiler-dependent |
| `./identityContext` | `useIdentity` | — | compiler-dependent |
| `./identityService` | `identityService` | — | compiler-dependent |
| `lucide-react` | `LogIn` | — | compiler-dependent |
| `react` | `useCallback`, `useEffect`, `useRef`, `useState`, `useSyncExternalStore` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `StepUpPrompt` |
| Constants | `POLL_MS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/Modal.tsx"]
    n2["frontend/src/components/team/IdentityChangeRemedy.test.tsx"]
    n3["frontend/src/features/identity/identityContext.ts"]
    n4["frontend/src/features/identity/IdentityProvider.tsx"]
    n5["frontend/src/features/identity/identityService.ts"]
    n6["frontend/src/features/identity/LocalAdminCodeForm.tsx"]
    n7["frontend/src/features/identity/StepUpPrompt.test.tsx"]
    n8["frontend/src/features/identity/StepUpPrompt.tsx"]
    n9["frontend/src/services/stepUp.ts"]
    n2 --> n8
    n2 --> n9
    n3 --> n5
    n4 --> n0
    n4 --> n3
    n4 --> n5
    n4 --> n8
    n4 --> n9
    n6 --> n0
    n6 --> n3
    n6 --> n5
    n7 --> n8
    n7 --> n9
    n8 --> n0
    n8 --> n1
    n8 --> n3
    n8 --> n5
    n8 --> n6
    n8 --> n9
    click n0 "../modules/Button.md"
    click n1 "../modules/Modal.md"
    click n2 "../modules/IdentityChangeRemedy.test.md"
    click n3 "../modules/identityContext.md"
    click n4 "../modules/IdentityProvider.md"
    click n5 "../modules/identityService.md"
    click n6 "../modules/LocalAdminCodeForm.md"
    click n7 "../modules/StepUpPrompt.test.md"
    click n8 "../modules/StepUpPrompt.md"
    click n9 "../modules/stepUp.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [IdentityChangeRemedy.test](../modules/IdentityChangeRemedy.test.md) |
| Inbound | [IdentityProvider](../modules/IdentityProvider.md) |
| Inbound | [StepUpPrompt.test](../modules/StepUpPrompt.test.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Modal](../modules/Modal.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [LocalAdminCodeForm](../modules/LocalAdminCodeForm.md) |
| Outbound | [stepUp](../modules/stepUp.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [SignInState](../entities/SignInState.md) | Type alias | 15 | `'idle' \| 'waiting' \| 'blocked' \| 'closed' \| 'failed'` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `StepUpPrompt` | `()` | — | Asks for confirmation of a sensitive admin change the server refused: a fresh sign-in for a |
