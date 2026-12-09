# TaskServiceMock

**Location:** `frontend/src/test/taskServiceMock.ts:16`
**Kind:** Type alias
**Bases:** —
**Module:** [taskServiceMock](../modules/taskServiceMock.md)
**Target:**

```typescript
{ [Method in keyof typeof taskService]: Mock }
```

## Description

A complete stand-in for `taskService`: every method is a `vi.fn()`, and the reads a task page makes
on its own (reviews, approvals, brief and progress history, owner options and the plain lists)
resolve to empty results. A test overrides what it needs, so a new query on the page does not break
tests that never mention it. A method added to `taskService` fails type checking here until it has a
default.

`vi.mock` factories run before imports, so build the mock inside `vi.hoisted`:

    const service = await vi.hoisted(async () => (await import('../../test/taskServiceMock')).createTaskServiceMock());
    vi.mock('../../services/taskService', () => ({ taskService: service }));

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskServiceMock (frontend/src/test/taskServiceMock.ts)"]
    n1["createTaskServiceMock (frontend/src/test/taskServiceMock.ts)"]
    n1 --> n0
    click n0 "../modules/taskServiceMock.md"
    click n1 "../modules/taskServiceMock.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [taskServiceMock](../modules/taskServiceMock.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `createTaskServiceMock` | type_reference | [taskServiceMock](../modules/taskServiceMock.md) | — |
