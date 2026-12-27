# TaskEvidenceHistory.test Module

**Path:** `frontend/src/components/tasks/TaskEvidenceHistory.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskEvidenceHistory.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../test/fixtures/criterion-evidence-v1.json` | `fixture` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/task` | `Task` | Declaration | erased |
| `./TaskEvidenceHistory` | `TaskEvidenceHistory` | — | compiler-dependent |
| `./TaskReviewHistory` | `TaskReviewHistory` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `within` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `history`, `briefs`, `reviews` |
| Module calls | `history = hoisted`, `briefs = hoisted`, `reviews = hoisted`, `mock`, `describe`, `it`, `it`, `it.each([['en', 'Criterion evidence history'], ['ru', 'История подтверждений критериев']])` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/TaskEvidenceHistory.test.tsx"]
    n1["frontend/src/components/tasks/TaskEvidenceHistory.tsx"]
    n2["frontend/src/components/tasks/TaskReviewHistory.tsx"]
    n3["frontend/src/i18n/i18n.ts"]
    n4["frontend/src/services/taskService.ts"]
    n5["frontend/src/test/renderWithProviders.tsx"]
    n6["frontend/src/types/task.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n1 --> n4
    n1 --> n6
    n2 --> n4
    n2 --> n6
    n4 --> n6
    n5 --> n3
    click n0 "../modules/TaskEvidenceHistory.test.md"
    click n1 "../modules/TaskEvidenceHistory.md"
    click n2 "../modules/TaskReviewHistory.md"
    click n3 "../modules/i18n.md"
    click n4 "../modules/taskService.md"
    click n5 "../modules/renderWithProviders.md"
    click n6 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [TaskEvidenceHistory](../modules/TaskEvidenceHistory.md) |
| Outbound | [TaskReviewHistory](../modules/TaskReviewHistory.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [taskService](../modules/taskService.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
