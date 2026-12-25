# useNarrowTaskRows Module

**Path:** `frontend/src/components/tasks/useNarrowTaskRows.ts`

## Description

_Auto-generated from `frontend/src/components/tasks/useNarrowTaskRows.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `react` | `useSyncExternalStore` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `narrowRowIndent`, `narrowTouchSquareClassName`, `useNarrowTaskRows` |
| Constants | `NARROW_ROWS_QUERY`, `NARROW_LEVEL_STEP`, `NARROW_MAX_INDENT_LEVEL`, `narrowTouchSquareClassName` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/tasks/TaskList.tsx"]
    n1["frontend/src/components/tasks/TaskRow.tsx"]
    n2["frontend/src/components/tasks/useNarrowTaskRows.ts"]
    n0 --> n1
    n0 --> n2
    n1 --> n2
    click n0 "../modules/TaskList.md"
    click n1 "../modules/TaskRow.md"
    click n2 "../modules/useNarrowTaskRows.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskList](../modules/TaskList.md) |
| Inbound | [TaskRow](../modules/TaskRow.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useNarrowTaskRows` | `()` | — | True where a task row has no room for one line, so its title takes the first and the rest goes under it. |
| `narrowRowIndent` | `(level: number)` | — | — |
