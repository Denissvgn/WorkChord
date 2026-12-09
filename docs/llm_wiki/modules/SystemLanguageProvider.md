# SystemLanguageProvider Module

**Path:** `frontend/src/i18n/SystemLanguageProvider.tsx`

## Description

_Auto-generated from `frontend/src/i18n/SystemLanguageProvider.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `react` | `ReactNode` | Specifier | compiler-dependent |
| `react` | `useEffect` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `SystemLanguageProvider` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/features/identity/IdentityProvider.language.test.tsx"]
    n1["frontend/src/i18n/SystemLanguageProvider.tsx"]
    n2["frontend/src/main.tsx"]
    n0 --> n1
    n2 --> n1
    click n0 "../modules/IdentityProvider.language.test.md"
    click n1 "../modules/SystemLanguageProvider.md"
    click n2 "../modules/src_main.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [IdentityProvider.language.test](../modules/IdentityProvider.language.test.md) |
| Inbound | [src_main](../modules/src_main.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [SystemLanguageProviderProps](../entities/SystemLanguageProviderProps.md) | Interface | 4 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `SystemLanguageProvider` | `({ children }: SystemLanguageProviderProps)` | — | — |
