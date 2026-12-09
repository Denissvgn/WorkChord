# taskServiceMock.test Module

**Path:** `frontend/src/test/taskServiceMock.test.ts`

## Description

_Auto-generated from `frontend/src/test/taskServiceMock.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../services/taskService` | `taskService` | — | compiler-dependent |
| `./taskServiceMock` | `createTaskServiceMock` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Module calls | `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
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
| Outbound | [taskService](../modules/taskService.md) |
| Outbound | [taskServiceMock](../modules/taskServiceMock.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |
