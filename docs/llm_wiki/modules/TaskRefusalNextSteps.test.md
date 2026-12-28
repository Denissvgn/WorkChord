# TaskRefusalNextSteps.test Module

**Path:** `frontend/src/components/tasks/TaskRefusalNextSteps.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskRefusalNextSteps.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/identityContext` | `IdentityContext` | — | compiler-dependent |
| `../../features/identity/identityService` | `WorkspaceIdentity` | Declaration | erased |
| `../../i18n/i18n` | `i18n`, `ensureLanguageResources` | — | compiler-dependent |
| `../../i18n/resources.en` | `englishResources` | — | compiler-dependent |
| `../../test/fixtures/deliveryEvidence` | `deliveryEvidence` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/task` | `RefusalNextStep`, `Task` | Declaration | erased |
| `../../utils/apiError` | `getApiNextStep` | — | compiler-dependent |
| `./TaskWorkPanel` | `TaskWorkPanel` | — | compiler-dependent |
| `./taskEditorContract` | `emptyTaskBrief` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |
| Unresolved `dynamic-import` | — (line 14; deferred) | — | unclassified |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `service`, `resolved`, `provenanceStep`, `ownerStep`, `candidateBlocker`, `publisherBlocker`, `recordable`, `BLOCKER_CODES`, `NAMED` |
| Module calls | `mock`, `mock`, `describe`, `describe`, `BLOCKER_CODES = filter`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/taskEditorContract.ts"]
    n1["frontend/src/components/tasks/TaskRefusalNextSteps.test.tsx"]
    n2["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n3["frontend/src/features/identity/identityContext.ts"]
    n4["frontend/src/features/identity/identityService.ts"]
    n5["frontend/src/i18n/i18n.ts"]
    n6["frontend/src/i18n/resources.en.ts"]
    n7["frontend/src/test/fixtures/deliveryEvidence.ts"]
    n8["frontend/src/test/renderWithProviders.tsx"]
    n9["frontend/src/types/task.ts"]
    n10["frontend/src/utils/apiError.ts"]
    n0 --> n9
    n0 --> n10
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n1 --> n9
    n1 --> n10
    n2 --> n3
    n2 --> n9
    n2 --> n10
    n3 --> n4
    n5 --> n6
    n7 --> n9
    n8 --> n3
    n8 --> n4
    n8 --> n5
    n10 --> n5
    n10 --> n9
    click n0 "../modules/taskEditorContract.md"
    click n1 "../modules/TaskRefusalNextSteps.test.md"
    click n2 "../modules/TaskWorkPanel.md"
    click n3 "../modules/identityContext.md"
    click n4 "../modules/identityService.md"
    click n5 "../modules/i18n.md"
    click n6 "../modules/resources.en.md"
    click n7 "../modules/deliveryEvidence.md"
    click n8 "../modules/renderWithProviders.md"
    click n9 "../modules/types_task.md"
    click n10 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [taskEditorContract](../modules/taskEditorContract.md) |
| Outbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [resources.en](../modules/resources.en.md) |
| Outbound | [deliveryEvidence](../modules/deliveryEvidence.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
