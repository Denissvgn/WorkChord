# labelLookups Module

**Path:** `frontend/src/components/labels/labelLookups.ts`

## Description

_Auto-generated from `frontend/src/components/labels/labelLookups.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `react` | `RefObject` | Specifier | compiler-dependent |
| `react` | `useCallback`, `useLayoutEffect`, `useRef` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `lookupFailed`, `retryOf`, `useFocusWhenRemoved` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/labels/labelLookups.ts"]
    n1["frontend/src/components/labels/LabelSelector.tsx"]
    n2["frontend/src/components/tasks/TaskLabelNotice.tsx"]
    n3["frontend/src/components/tasks/TaskList.tsx"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n3 --> n2
    click n0 "../modules/labelLookups.md"
    click n1 "../modules/LabelSelector.md"
    click n2 "../modules/TaskLabelNotice.md"
    click n3 "../modules/TaskList.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [LabelSelector](../modules/LabelSelector.md) |
| Inbound | [TaskLabelNotice](../modules/TaskLabelNotice.md) |
| Inbound | [TaskList](../modules/TaskList.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Lookup](../entities/Lookup.md) | Interface | 3 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `lookupFailed` | `(lookup: Pick<Lookup, 'data' \| 'errorUpdateCount'>)` | — | A lookup with no data and at least one read that ended in failure. It stays failed while it is read |
| `retryOf` | `(lookups: Lookup[])` | — | The Retry of a notice: it reads every failed lookup and leaves a read under way alone. |
| `useFocusWhenRemoved` | `(target: RefObject<HTMLElement \| null>)` | — | Gives the focus to `target` after a notice has left while the focus was in it. The returned callback |
