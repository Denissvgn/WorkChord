# TaskReassign.capability.test Module

**Path:** `frontend/src/components/tasks/TaskReassign.capability.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskReassign.capability.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../test/adminAccessMock` | `adminAccess` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/agent` | `AgentActorRosterItem`, `AgentModelBinding`, `ModelCard` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |
| `./TaskReassign` | `TaskReassign` | — | compiler-dependent |
| `./taskEditorContract` | `emptyTaskBrief` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `tasks`, `scope`, `agents`, `routing`, `task` |
| Module calls | `tasks = hoisted`, `scope = hoisted`, `mock`, `mock`, `agents = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/taskEditorContract.ts"]
    n1["frontend/src/components/tasks/TaskReassign.capability.test.tsx"]
    n2["frontend/src/components/tasks/TaskReassign.tsx"]
    n3["frontend/src/i18n/i18n.ts"]
    n4["frontend/src/test/adminAccessMock.ts"]
    n5["frontend/src/test/renderWithProviders.tsx"]
    n6["frontend/src/types/agent.ts"]
    n7["frontend/src/types/task.ts"]
    n0 --> n7
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n2 --> n7
    n5 --> n3
    n6 --> n7
    click n0 "../modules/taskEditorContract.md"
    click n1 "../modules/TaskReassign.capability.test.md"
    click n2 "../modules/TaskReassign.md"
    click n3 "../modules/i18n.md"
    click n4 "../modules/adminAccessMock.md"
    click n5 "../modules/renderWithProviders.md"
    click n6 "../modules/types_agent.md"
    click n7 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [taskEditorContract](../modules/taskEditorContract.md) |
| Outbound | [TaskReassign](../modules/TaskReassign.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [adminAccessMock](../modules/adminAccessMock.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
