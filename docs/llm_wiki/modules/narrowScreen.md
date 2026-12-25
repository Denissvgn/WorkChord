# narrowScreen Module

**Path:** `frontend/src/test/narrowScreen.ts`

## Description

_Auto-generated from `frontend/src/test/narrowScreen.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `@testing-library/react` | `act` | — | compiler-dependent |
| `vitest` | `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `stubNarrowScreen` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/tasks/TaskList.test.tsx"]
    n1["frontend/src/components/tasks/TaskRow.test.tsx"]
    n2["frontend/src/test/narrowScreen.ts"]
    n0 --> n2
    n1 --> n2
    click n0 "../modules/TaskList.test.md"
    click n1 "../modules/TaskRow.test.md"
    click n2 "../modules/narrowScreen.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskList.test](../modules/TaskList.test.md) |
| Inbound | [TaskRow.test](../modules/TaskRow.test.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `stubNarrowScreen` | `()` | — | jsdom has no media queries. This answers the narrow task row query and returns a way to cross the |
