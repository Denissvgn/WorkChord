# taskServiceMock Module

**Path:** `frontend/src/test/taskServiceMock.ts`

## Description

_Auto-generated from `frontend/src/test/taskServiceMock.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../services/taskService` | `taskService` | Declaration | erased |
| `vitest` | `Mock` | Specifier | compiler-dependent |
| `vitest` | `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TaskServiceMock`, `createTaskServiceMock` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/services/taskService.ts"]
    n1["frontend/src/test/taskServiceMock.test.ts"]
    n2["frontend/src/test/taskServiceMock.ts"]
    n1 --> n0
    n1 --> n2
    n2 --> n0
    click n0 "../modules/taskService.md"
    click n1 "../modules/taskServiceMock.test.md"
    click n2 "../modules/taskServiceMock.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [taskServiceMock.test](../modules/taskServiceMock.test.md) |
| Outbound | [taskService](../modules/taskService.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [TaskServiceMock](../entities/TaskServiceMock.md) | Type alias | 16 | `{ [Method in keyof typeof taskService]: Mock }` | A complete stand-in for `taskService`: every method is a `vi.fn()`, and the reads a task page makes |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `createTaskServiceMock` | `(overrides: Partial<TaskServiceMock> = {}) -> TaskServiceMock` | — | — |
