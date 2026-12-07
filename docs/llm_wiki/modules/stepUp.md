# stepUp Module

**Path:** `frontend/src/services/stepUp.ts`

## Description

/**
 * The one place that asks a person to confirm a sensitive admin change. The API client reports a
 * refused write here, the prompt component shows the question, and the write is sent again once the
 * person has confirmed, so the form that made it stays exactly as it was.
 */

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ELEVATION_COMPLETE_PATH`, `StepUpKind`, `StepUpRequest`, `currentStepUp`, `elevationSignInUrl`, `requestStepUp`, `settleStepUp`, `stepUpRequestFrom`, `subscribeStepUp` |
| Constants | `ELEVATION_COMPLETE_PATH`, `listeners` |
| Module calls | `listeners = Set` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/settings/AdminAccessPanel.test.tsx"]
    n1["frontend/src/components/settings/AdminAccessPanel.tsx"]
    n2["frontend/src/features/identity/AccountMenu.tsx"]
    n3["frontend/src/features/identity/IdentityProvider.tsx"]
    n4["frontend/src/features/identity/StepUpPrompt.test.tsx"]
    n5["frontend/src/features/identity/StepUpPrompt.tsx"]
    n6["frontend/src/services/api.stepUp.test.ts"]
    n7["frontend/src/services/api.ts"]
    n8["frontend/src/services/stepUp.ts"]
    n0 --> n1
    n0 --> n7
    n0 --> n8
    n1 --> n8
    n2 --> n7
    n2 --> n8
    n3 --> n5
    n3 --> n7
    n3 --> n8
    n4 --> n5
    n4 --> n7
    n4 --> n8
    n5 --> n8
    n6 --> n7
    n6 --> n8
    n7 --> n8
    click n0 "../modules/AdminAccessPanel.test.md"
    click n1 "../modules/AdminAccessPanel.md"
    click n2 "../modules/AccountMenu.md"
    click n3 "../modules/IdentityProvider.md"
    click n4 "../modules/StepUpPrompt.test.md"
    click n5 "../modules/StepUpPrompt.md"
    click n6 "../modules/api.stepUp.test.md"
    click n7 "../modules/api.md"
    click n8 "../modules/stepUp.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AdminAccessPanel.test](../modules/AdminAccessPanel.test.md) |
| Inbound | [AdminAccessPanel](../modules/AdminAccessPanel.md) |
| Inbound | [AccountMenu](../modules/AccountMenu.md) |
| Inbound | [IdentityProvider](../modules/IdentityProvider.md) |
| Inbound | [StepUpPrompt.test](../modules/StepUpPrompt.test.md) |
| Inbound | [StepUpPrompt](../modules/StepUpPrompt.md) |
| Inbound | [api.stepUp.test](../modules/api.stepUp.test.md) |
| Inbound | [api](../modules/api.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [StepUpRequest](../entities/StepUpRequest.md) | Interface | 12 | — | — |
| [Pending](../entities/Pending.md) | Interface | 37 | — | — |
| [StepUpKind](../entities/StepUpKind.md) | Type alias | 10 | `'sign_in' \| 'local_code'` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `stepUpRequestFrom` | `(error: unknown) -> StepUpRequest \| null` | — | What the server asks for when it refused a write with `step_up_required`; null for any other refusal. |
| `elevationSignInUrl` | `(elevateUrl?: string)` | — | The confirmation sign-in address, sent back to the completion page whatever page the server named. |
| `subscribeStepUp` | `(listener: () => void)` | — | — |
| `currentStepUp` | `() -> StepUpRequest \| null` | — | — |
| `requestStepUp` | `(request: StepUpRequest)` | — | Ask for confirmation; resolves true once the person confirmed and false if they set it aside. Concurrent asks share one prompt. |
| `settleStepUp` | `(confirmed: boolean)` | — | — |
