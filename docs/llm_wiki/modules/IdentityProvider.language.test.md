# IdentityProvider.language.test Module

**Path:** `frontend/src/features/identity/IdentityProvider.language.test.tsx`

## Description

_Auto-generated from `frontend/src/features/identity/IdentityProvider.language.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../components/settings/InterfaceLanguageSettings` | `InterfaceLanguageSettings` | — | compiler-dependent |
| `../../i18n/SystemLanguageProvider` | `SystemLanguageProvider` | — | compiler-dependent |
| `../../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/systemSettings` | `LanguageCode`, `SystemSettings` | Declaration | erased |
| `./IdentityProvider` | `IdentityProvider` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `service`, `settingsService` |
| Module calls | `service = hoisted`, `mock`, `settingsService = hoisted`, `mock`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/settings/InterfaceLanguageSettings.tsx"]
    n1["frontend/src/features/identity/IdentityProvider.language.test.tsx"]
    n2["frontend/src/features/identity/IdentityProvider.tsx"]
    n3["frontend/src/i18n/i18n.ts"]
    n4["frontend/src/i18n/SystemLanguageProvider.tsx"]
    n5["frontend/src/test/renderWithProviders.tsx"]
    n6["frontend/src/types/systemSettings.ts"]
    n0 --> n3
    n0 --> n6
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n2 --> n3
    n5 --> n3
    click n0 "../modules/InterfaceLanguageSettings.md"
    click n1 "../modules/IdentityProvider.language.test.md"
    click n2 "../modules/IdentityProvider.md"
    click n3 "../modules/i18n.md"
    click n4 "../modules/SystemLanguageProvider.md"
    click n5 "../modules/renderWithProviders.md"
    click n6 "../modules/systemSettings.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [InterfaceLanguageSettings](../modules/InterfaceLanguageSettings.md) |
| Outbound | [IdentityProvider](../modules/IdentityProvider.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [SystemLanguageProvider](../modules/SystemLanguageProvider.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [systemSettings](../modules/systemSettings.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
