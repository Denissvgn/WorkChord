# TaskModelPicker.test Module

**Path:** `frontend/src/components/team/TaskModelPicker.test.tsx`

## Description

_Auto-generated from `frontend/src/components/team/TaskModelPicker.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../test/adminSession` | `grantTestAdmin`, `revokeTestAdmin` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/task` | `ModelTask`, `TaskModelOption` | Declaration | erased |
| `./TaskModelPicker` | `TaskModelPicker` | — | compiler-dependent |
| `@testing-library/react` | `screen` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `tasks`, `agent`, `task`, `option`, `other`, `ready` |
| Module calls | `tasks = hoisted`, `agent = hoisted`, `mock`, `mock`, `beforeEach`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/TaskModelPicker.test.tsx"]
    n1["frontend/src/components/team/TaskModelPicker.tsx"]
    n2["frontend/src/test/adminSession.ts"]
    n3["frontend/src/test/renderWithProviders.tsx"]
    n4["frontend/src/types/task.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n1 --> n4
    n3 --> n2
    click n0 "../modules/TaskModelPicker.test.md"
    click n1 "../modules/TaskModelPicker.md"
    click n2 "../modules/adminSession.md"
    click n3 "../modules/renderWithProviders.md"
    click n4 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [TaskModelPicker](../modules/TaskModelPicker.md) |
| Outbound | [adminSession](../modules/adminSession.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
