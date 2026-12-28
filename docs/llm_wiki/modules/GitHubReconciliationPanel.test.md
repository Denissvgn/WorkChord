# GitHubReconciliationPanel.test Module

**Path:** `frontend/src/components/tasks/GitHubReconciliationPanel.test.tsx`

## Description

Covers the panel's states (unobserved, stale head, merge with branch and commit, missing base branch, closed unmerged, unknown codes, no pull requests, load retry) and catch-up (edit-only, refreshed view and task, task refresh failure, busy state, failure message).

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/identityContext` | `IdentityContext` | — | compiler-dependent |
| `../../features/identity/identityService` | `WorkspaceIdentity` | Declaration | erased |
| `../../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../../test/githubReadsRefusal` | `githubReadsRefusal` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/github` | `GitHubPullReconciliation`, `GitHubReconciliation` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |
| `./GitHubReconciliationPanel` | `GitHubReconciliationPanel` | — | compiler-dependent |
| `./taskViewSession` | `useTaskViewSession` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `waitFor` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `service`, `tasks`, `task`, `onTaskUpdated`, `CODES`, `NEXT_CODES` |
| Module calls | `service = hoisted`, `tasks = hoisted`, `mock`, `mock`, `onTaskUpdated = fn`, `beforeEach`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/GitHubReconciliationPanel.test.tsx"]
    n1["frontend/src/components/tasks/GitHubReconciliationPanel.tsx"]
    n2["frontend/src/components/tasks/taskViewSession.ts"]
    n3["frontend/src/features/identity/identityContext.ts"]
    n4["frontend/src/features/identity/identityService.ts"]
    n5["frontend/src/i18n/i18n.ts"]
    n6["frontend/src/test/githubReadsRefusal.ts"]
    n7["frontend/src/test/renderWithProviders.tsx"]
    n8["frontend/src/types/github.ts"]
    n9["frontend/src/types/task.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n0 --> n8
    n0 --> n9
    n1 --> n2
    n1 --> n8
    n1 --> n9
    n3 --> n4
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n8 --> n9
    click n0 "../modules/GitHubReconciliationPanel.test.md"
    click n1 "../modules/GitHubReconciliationPanel.md"
    click n2 "../modules/taskViewSession.md"
    click n3 "../modules/identityContext.md"
    click n4 "../modules/identityService.md"
    click n5 "../modules/i18n.md"
    click n6 "../modules/githubReadsRefusal.md"
    click n7 "../modules/renderWithProviders.md"
    click n8 "../modules/types_github.md"
    click n9 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [GitHubReconciliationPanel](../modules/GitHubReconciliationPanel.md) |
| Outbound | [taskViewSession](../modules/taskViewSession.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [githubReadsRefusal](../modules/githubReadsRefusal.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_github](../modules/types_github.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
