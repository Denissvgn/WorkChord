# labelLookupFixtures Module

**Path:** `frontend/src/test/labelLookupFixtures.ts`

## Description

/** The label lookups a list and a picker read: the active labels, and every label with the archived ones. */

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../types/label` | `LabelGroup` | Declaration | erased |
| `../types/task` | `Task` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `Answer`, `SERVER_WORDS`, `activeGroups`, `allGroups`, `answering`, `fails`, `held`, `labelledTask`, `labelledTasks`, `unavailable` |
| Constants | `stamps`, `activeGroups`, `allGroups`, `SERVER_WORDS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/labels/LabelSelector.test.tsx"]
    n1["frontend/src/components/tasks/TaskList.labels.test.tsx"]
    n2["frontend/src/pages/TasksPage.labels.test.tsx"]
    n3["frontend/src/test/labelLookupFixtures.ts"]
    n4["frontend/src/types/label.ts"]
    n5["frontend/src/types/task.ts"]
    n0 --> n3
    n0 --> n4
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n3 --> n4
    n3 --> n5
    click n0 "../modules/LabelSelector.test.md"
    click n1 "../modules/TaskList.labels.test.md"
    click n2 "../modules/TasksPage.labels.test.md"
    click n3 "../modules/labelLookupFixtures.md"
    click n4 "../modules/types_label.md"
    click n5 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [LabelSelector.test](../modules/LabelSelector.test.md) |
| Inbound | [TaskList.labels.test](../modules/TaskList.labels.test.md) |
| Inbound | [TasksPage.labels.test](../modules/TasksPage.labels.test.md) |
| Outbound | [types_label](../modules/types_label.md) |
| Outbound | [types_task](../modules/types_task.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Answer](../entities/labelLookupFixtures_Answer.md) | Type alias | 35 | `() => Promise<T>` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `unavailable` | `()` | — | A failed read as the HTTP client reports it, with words only the server chose. |
| `fails` | `()` | — | — |
| `held` | `<T>()` | — | An answer the test gives when it chooses to. |
| `answering` | `<T>(value: T) -> Answer<T>` | — | — |
| `labelledTask` | `(id: number, title: string, overrides: Partial<Task> = {}) -> Task` | — | — |
| `labelledTasks` | `() -> Task[]` | — | — |
