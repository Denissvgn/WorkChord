# useAgentRowFacts Module

**Path:** `frontend/src/components/tasks/useAgentRowFacts.ts`

## Description

_Auto-generated from `frontend/src/components/tasks/useAgentRowFacts.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentDispatch` | `AgentDispatchState` | Declaration | erased |
| `../../features/agentDispatch` | `taskAgentDispatchState` | — | compiler-dependent |
| `../../features/deliveryState` | `DeliveryFacts` | Declaration | erased |
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../types/task` | `Task`, `TaskDeliveryEvidence`, `TaskStatus` | Declaration | erased |
| `./TaskRow` | `TaskRowAssigneeOption` | Declaration | erased |
| `@tanstack/react-query` | `useQueries` | — | compiler-dependent |
| `react` | `useMemo` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AgentRowFacts`, `DisplayedTask`, `REVIEWER_PAGE_SIZE`, `agentRowValues`, `assigneeKind`, `evidenceReviewer`, `useAgentRowFacts` |
| Constants | `REVIEWER_PAGE_SIZE` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/tasks/useAgentRowFacts.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/useAgentRowFacts.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (7) |
| Outbound | `frontend` (5) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [DisplayedTask](../entities/DisplayedTask.md) | Interface | 18 | — | A row the page shows. A Reviewer is read for a submitted one only when its own read says nothing |
| [AgentRowFacts](../entities/AgentRowFacts.md) | Interface | 30 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `evidenceReviewer` | `({ review }: TaskDeliveryEvidence) -> string \| null \| undefined` | — | The reviewer the review evidence names: the agent of a live assignment or approval, null while |
| `useAgentRowFacts` | `(tasks: DisplayedTask[], known?: ReadonlyMap<number, string \| null>) -> AgentRowFacts` | — | What a task row needs beside the task to show the agent status line and the Reviewer. |
| `assigneeKind` | `(assignee: { id: number; kind?: TaskRowAssigneeOption['kind'] \| null } \| null \| undefined, option: TaskRowAssigneeOption \| undefined) -> TaskRowAssigneeOption['kind']` | — | The kind of a task's assignee: from the team read once it has the assignee's row, otherwise |
| `agentRowValues` | `(task: DeliveryFacts & Pick<Task, 'id'> & { assignee?: { id: number; kind?: TaskRowAssigneeOption['kind'] \| null } \| null }, options: TaskRowAssigneeOption[] \| undefined, facts: AgentRowFacts) -> { dispatch: AgentDispatchState \| null; reviewer: { name: string \| null } \| null \| undefined }` | — | The agent status line and the Reviewer for one row. The status line is for an agent |
