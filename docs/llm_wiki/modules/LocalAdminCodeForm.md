# LocalAdminCodeForm Module

**Path:** `frontend/src/features/identity/LocalAdminCodeForm.tsx`

## Description

_Auto-generated from `frontend/src/features/identity/LocalAdminCodeForm.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../components/common/Button` | `Button` | — | compiler-dependent |
| `../../components/common/Input` | `Input` | — | compiler-dependent |
| `../../components/settings/protectedQueryKeys` | `protectedQueryKeys` | — | compiler-dependent |
| `../../services/api` | `setSessionIntegrity` | — | compiler-dependent |
| `../../utils/apiError` | `getApiErrorStatus` | — | compiler-dependent |
| `./identityContext` | `useIdentity` | — | compiler-dependent |
| `./identityService` | `identityService` | — | compiler-dependent |
| `@tanstack/react-query` | `useQueryClient` | — | compiler-dependent |
| `lucide-react` | `KeyRound` | — | compiler-dependent |
| `react` | `FormEvent` | Declaration | erased |
| `react` | `useId`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `LocalAdminCodeForm` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/Input.tsx"]
    n2["frontend/src/components/settings/AdminAccessPanel.tsx"]
    n3["frontend/src/components/settings/protectedQueryKeys.ts"]
    n4["frontend/src/features/identity/identityContext.ts"]
    n5["frontend/src/features/identity/identityService.ts"]
    n6["frontend/src/features/identity/LocalAdminCodeForm.tsx"]
    n7["frontend/src/features/identity/StepUpPrompt.tsx"]
    n8["frontend/src/services/api.ts"]
    n9["frontend/src/utils/apiError.ts"]
    n2 --> n0
    n2 --> n4
    n2 --> n6
    n4 --> n5
    n5 --> n8
    n6 --> n0
    n6 --> n1
    n6 --> n3
    n6 --> n4
    n6 --> n5
    n6 --> n8
    n6 --> n9
    n7 --> n0
    n7 --> n4
    n7 --> n5
    n7 --> n6
    click n0 "../modules/Button.md"
    click n1 "../modules/Input.md"
    click n2 "../modules/AdminAccessPanel.md"
    click n3 "../modules/protectedQueryKeys.md"
    click n4 "../modules/identityContext.md"
    click n5 "../modules/identityService.md"
    click n6 "../modules/LocalAdminCodeForm.md"
    click n7 "../modules/StepUpPrompt.md"
    click n8 "../modules/api.md"
    click n9 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AdminAccessPanel](../modules/AdminAccessPanel.md) |
| Inbound | [StepUpPrompt](../modules/StepUpPrompt.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Input](../modules/Input.md) |
| Outbound | [protectedQueryKeys](../modules/protectedQueryKeys.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [api](../modules/api.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `LocalAdminCodeForm` | <pre><code>&#40;&#123; onConfirmed&#44; onCancel&#44; submitVariant &#61; &#39;primary&#39;&#44; intro &#61; &#39;change&#39; &#125;&#58; &#123;&#10;    onConfirmed&#58; &#40;&#41; &#61;&#62; void&#59;&#10;    &#47;&#42;&#42; What the one line above the command says&#58; about the change just refused&#44; or about turning the admin view on&#46; &#42;&#47;&#10;    intro&#63;&#58; &#39;change&#39; &#124; &#39;view&#39;&#59;&#10;    onCancel&#63;&#58; &#40;&#41; &#61;&#62; void&#59;&#10;    submitVariant&#63;&#58; &#39;primary&#39; &#124; &#39;secondary&#39;&#59;&#10;&#125;&#41;</code></pre> | — | Confirms a trusted-local browser as admin with the one-time code the server prints. The code is |
