# AdminLockedSurface.test Module

**Path:** `frontend/src/components/admin/AdminLockedSurface.test.tsx`

## Description

_Auto-generated from `frontend/src/components/admin/AdminLockedSurface.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/adminView` | `adminViewEnglish`, `adminViewRussian` | — | compiler-dependent |
| `../../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `./AdminLockedSurface` | `AdminSurface` | Specifier | compiler-dependent |
| `./AdminLockedSurface` | `AdminLockedSurface` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `within` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `adminAccess`, `SURFACES` |
| Module calls | `adminAccess = hoisted`, `mock`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/admin/AdminLockedSurface.test.tsx"]
    n1["frontend/src/components/admin/AdminLockedSurface.tsx"]
    n2["frontend/src/i18n/adminView.ts"]
    n3["frontend/src/i18n/i18n.ts"]
    n4["frontend/src/test/renderWithProviders.tsx"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n4 --> n3
    click n0 "../modules/AdminLockedSurface.test.md"
    click n1 "../modules/AdminLockedSurface.md"
    click n2 "../modules/adminView.md"
    click n3 "../modules/i18n.md"
    click n4 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [AdminLockedSurface](../modules/AdminLockedSurface.md) |
| Outbound | [adminView](../modules/adminView.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
