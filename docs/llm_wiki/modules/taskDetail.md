# taskDetail Module

**Path:** `frontend/src/test/fixtures/taskDetail.ts`

## Description

_Auto-generated from `frontend/src/test/fixtures/taskDetail.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/task` | `Task`, `TaskDetail` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `taskDetailResponse` |
| Constants | `emptyPage` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/projects/ProjectTaskTree.test.tsx"]
    n1["frontend/src/components/tasks/deliveryCases.test.tsx"]
    n2["frontend/src/components/tasks/deliveryLabels.test.tsx"]
    n3["frontend/src/components/tasks/deliveryReads.test.tsx"]
    n4["frontend/src/components/tasks/TaskList.test.tsx"]
    n5["frontend/src/pages/MyWorkPage.test.tsx"]
    n6["frontend/src/test/fixtures/taskDetail.ts"]
    n7["frontend/src/types/task.ts"]
    n0 --> n6
    n0 --> n7
    n1 --> n6
    n1 --> n7
    n2 --> n6
    n2 --> n7
    n3 --> n6
    n3 --> n7
    n4 --> n6
    n4 --> n7
    n5 --> n6
    n5 --> n7
    n6 --> n7
    click n0 "../modules/ProjectTaskTree.test.md"
    click n1 "../modules/deliveryCases.test.md"
    click n2 "../modules/deliveryLabels.test.md"
    click n3 "../modules/deliveryReads.test.md"
    click n4 "../modules/TaskList.test.md"
    click n5 "../modules/MyWorkPage.test.md"
    click n6 "../modules/taskDetail.md"
    click n7 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ProjectTaskTree.test](../modules/ProjectTaskTree.test.md) |
| Inbound | [deliveryCases.test](../modules/deliveryCases.test.md) |
| Inbound | [deliveryLabels.test](../modules/deliveryLabels.test.md) |
| Inbound | [deliveryReads.test](../modules/deliveryReads.test.md) |
| Inbound | [TaskList.test](../modules/TaskList.test.md) |
| Inbound | [MyWorkPage.test](../modules/MyWorkPage.test.md) |
| Outbound | [types_task](../modules/types_task.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `taskDetailResponse` | `(task: Partial<Task> & { id: number }, reviewerName: string \| null) -> TaskDetail` | — | A `GET /tasks/{id}/detail` response as the backend sends it: the task, its bounded context |
