# TaskWorkPanel.test Module

**Path:** `frontend/src/components/tasks/TaskWorkPanel.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskWorkPanel.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `i18n`, `ensureLanguageResources` | — | compiler-dependent |
| `../../test/fixtures/deliveryEvidence` | `deliveryEvidence` | — | compiler-dependent |
| `../../test/identityFixtures` | `memberIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/task` | `Task` | Declaration | erased |
| `./TaskWorkPanel` | `TaskWorkPanel` | — | compiler-dependent |
| `./taskEditorContract` | `emptyTaskBrief` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |
| Unresolved `dynamic-import` | — (line 11; deferred) | — | unclassified |
| Unresolved `dynamic-import` | — (line 464; deferred) | — | unclassified |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `service`, `task`, `onNavigate` |
| Module calls | `mock`, `mock`, `onNavigate = fn`, `describe`, `it`, `describe`, `describe`, `describe`, `describe`, `it`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/taskEditorContract.ts"]
    n1["frontend/src/components/tasks/TaskWorkPanel.test.tsx"]
    n2["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n3["frontend/src/i18n/i18n.ts"]
    n4["frontend/src/test/fixtures/deliveryEvidence.ts"]
    n5["frontend/src/test/identityFixtures.ts"]
    n6["frontend/src/test/renderWithProviders.tsx"]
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
    n4 --> n7
    n6 --> n3
    click n0 "../modules/taskEditorContract.md"
    click n1 "../modules/TaskWorkPanel.test.md"
    click n2 "../modules/TaskWorkPanel.md"
    click n3 "../modules/i18n.md"
    click n4 "../modules/deliveryEvidence.md"
    click n5 "../modules/identityFixtures.md"
    click n6 "../modules/renderWithProviders.md"
    click n7 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [taskEditorContract](../modules/taskEditorContract.md) |
| Outbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [deliveryEvidence](../modules/deliveryEvidence.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
