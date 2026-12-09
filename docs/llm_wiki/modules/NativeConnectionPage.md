# NativeConnectionPage Module

**Path:** `frontend/src/pages/NativeConnectionPage.tsx`

## Description

Provides explicit browser consent for the Android companion. It shows the signed-in account and verification code, requires a matching-code checkbox, and resets consent when the request or principal changes. Loading, failure, retry, and approval are separate visible states.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../components/common/Button` | `Button` | — | compiler-dependent |
| `../components/common/DisabledControl` | `DisabledControl` | — | compiler-dependent |
| `../components/common/DisabledReason` | `DisabledReason` | — | compiler-dependent |
| `../components/ui` | `PageHeader`, `PageLayout` | — | compiler-dependent |
| `../features/identity/identityContext` | `useIdentity` | — | compiler-dependent |
| `../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../services/api` | `api` | — | compiler-dependent |
| `../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `react` | `useEffect`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `useSearchParams` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `default` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/DisabledControl.tsx"]
    n2["frontend/src/components/common/DisabledReason.tsx"]
    n3["frontend/src/components/ui/index.ts"]
    n4["frontend/src/features/identity/identityContext.ts"]
    n5["frontend/src/features/identity/useReadOnly.ts"]
    n6["frontend/src/pages/NativeConnectionPage.test.tsx"]
    n7["frontend/src/pages/NativeConnectionPage.tsx"]
    n8["frontend/src/services/api.ts"]
    n9["frontend/src/utils/apiError.ts"]
    n1 --> n2
    n5 --> n4
    n6 --> n4
    n6 --> n7
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n8
    n7 --> n9
    click n0 "../modules/Button.md"
    click n1 "../modules/DisabledControl.md"
    click n2 "../modules/DisabledReason.md"
    click n3 "../modules/index.md"
    click n4 "../modules/identityContext.md"
    click n5 "../modules/useReadOnly.md"
    click n6 "../modules/NativeConnectionPage.test.md"
    click n7 "../modules/NativeConnectionPage.md"
    click n8 "../modules/api.md"
    click n9 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [NativeConnectionPage.test](../modules/NativeConnectionPage.test.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [DisabledControl](../modules/DisabledControl.md) |
| Outbound | [DisabledReason](../modules/DisabledReason.md) |
| Outbound | [index](../modules/index.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [useReadOnly](../modules/useReadOnly.md) |
| Outbound | [api](../modules/api.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ConnectionDetails](../entities/ConnectionDetails.md) | Interface | 28 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `NativeConnectionPage` | `()` | — | — |
