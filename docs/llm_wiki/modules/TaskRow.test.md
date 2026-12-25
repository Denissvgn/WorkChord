# TaskRow.test Module

**Path:** `frontend/src/components/tasks/TaskRow.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskRow.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../components/common/Button` | `Button` | — | compiler-dependent |
| `../../test/narrowScreen` | `stubNarrowScreen` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `./TaskRow` | `TaskRow` | — | compiler-dependent |
| `@testing-library/react` | `act`, `fireEvent`, `screen` | — | compiler-dependent |
| `vitest` | `afterEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Module calls | `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/tasks/TaskRow.test.tsx"]
    n2["frontend/src/components/tasks/TaskRow.tsx"]
    n3["frontend/src/test/narrowScreen.ts"]
    n4["frontend/src/test/renderWithProviders.tsx"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n2 --> n0
    click n0 "../modules/Button.md"
    click n1 "../modules/TaskRow.test.md"
    click n2 "../modules/TaskRow.md"
    click n3 "../modules/narrowScreen.md"
    click n4 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [Button](../modules/Button.md) |
| Outbound | [TaskRow](../modules/TaskRow.md) |
| Outbound | [narrowScreen](../modules/narrowScreen.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
