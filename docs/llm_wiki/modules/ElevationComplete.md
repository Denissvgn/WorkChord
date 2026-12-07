# ElevationComplete Module

**Path:** `frontend/src/features/identity/ElevationComplete.tsx`

## Description

_Auto-generated from `frontend/src/features/identity/ElevationComplete.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../components/common/Button` | `Button` | — | compiler-dependent |
| `lucide-react` | `CheckCircle2` | — | compiler-dependent |
| `react` | `useEffect` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ElevationComplete` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/features/identity/ElevationComplete.tsx"]
    n2["frontend/src/features/identity/IdentityProvider.tsx"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    click n0 "../modules/Button.md"
    click n1 "../modules/ElevationComplete.md"
    click n2 "../modules/IdentityProvider.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [IdentityProvider](../modules/IdentityProvider.md) |
| Outbound | [Button](../modules/Button.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ElevationComplete` | `()` | — | Where the confirmation sign-in lands. It runs in the second window the prompt opened, says the |
