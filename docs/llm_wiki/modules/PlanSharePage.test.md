# PlanSharePage.test Module

**Path:** `frontend/src/pages/PlanSharePage.test.tsx`

## Description

_Auto-generated from `frontend/src/pages/PlanSharePage.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `./PlanSharePage` | `PlanSharePage` | — | compiler-dependent |
| `@testing-library/react` | `screen` | — | compiler-dependent |
| `react-router-dom` | `Route`, `Routes` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `planShareServiceMock` |
| Module calls | `planShareServiceMock = hoisted`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/i18n/i18n.ts"]
    n1["frontend/src/pages/PlanSharePage.test.tsx"]
    n2["frontend/src/pages/PlanSharePage.tsx"]
    n3["frontend/src/test/renderWithProviders.tsx"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n3 --> n0
    click n0 "../modules/i18n.md"
    click n1 "../modules/PlanSharePage.test.md"
    click n2 "../modules/PlanSharePage.md"
    click n3 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [PlanSharePage](../modules/PlanSharePage.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |
