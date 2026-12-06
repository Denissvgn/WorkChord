# AdminViewIndicator.test Module

**Path:** `frontend/src/components/admin/AdminViewIndicator.test.tsx`

## Description

_Auto-generated from `frontend/src/components/admin/AdminViewIndicator.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../utils/adminAccess` | `ADMIN_API_KEY_STORAGE_KEY`, `clearAdminApiKey`, `setAdminApiKey` | — | compiler-dependent |
| `./AdminViewIndicator` | `AdminViewIndicator` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Module calls | `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/admin/AdminViewIndicator.test.tsx"]
    n1["frontend/src/components/admin/AdminViewIndicator.tsx"]
    n2["frontend/src/i18n/i18n.ts"]
    n3["frontend/src/test/renderWithProviders.tsx"]
    n4["frontend/src/utils/adminAccess.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n3 --> n2
    click n0 "../modules/AdminViewIndicator.test.md"
    click n1 "../modules/AdminViewIndicator.md"
    click n2 "../modules/i18n.md"
    click n3 "../modules/renderWithProviders.md"
    click n4 "../modules/adminAccess.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [AdminViewIndicator](../modules/AdminViewIndicator.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [adminAccess](../modules/adminAccess.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
