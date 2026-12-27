# AuditedChangeDialog.test Module

**Path:** `frontend/src/components/team/AuditedChangeDialog.test.tsx`

## Description

_Auto-generated from `frontend/src/components/team/AuditedChangeDialog.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `./AuditedChangeDialog` | `AuditedChangeDialog` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `within` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `vitest` | `afterEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Module calls | `describe.each(['en', 'ru'] as const)` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/team/AuditedChangeDialog.test.tsx"]
    n1["frontend/src/components/team/AuditedChangeDialog.tsx"]
    n2["frontend/src/i18n/i18n.ts"]
    n3["frontend/src/test/renderWithProviders.tsx"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n3 --> n2
    click n0 "../modules/AuditedChangeDialog.test.md"
    click n1 "../modules/AuditedChangeDialog.md"
    click n2 "../modules/i18n.md"
    click n3 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [AuditedChangeDialog](../modules/AuditedChangeDialog.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |
