# ReleaseMoveForm Module

**Path:** `frontend/src/components/releases/ReleaseMoveForm.tsx`

## Description

_Auto-generated from `frontend/src/components/releases/ReleaseMoveForm.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/mutationFeedback` | `MutationFeedbackMeta` | Declaration | erased |
| `../../services/projectService` | `projectService` | — | compiler-dependent |
| `../../services/releaseService` | `releaseService` | — | compiler-dependent |
| `../../types/release` | `Release` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/DisabledReason` | `DisabledReason` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `lucide-react` | `ArrowRightLeft` | — | compiler-dependent |
| `react` | `FormEvent` | Declaration | erased |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ReleaseMoveForm` |
| Constants | `inputClassName` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/DisabledReason.tsx"]
    n2["frontend/src/components/common/Select.tsx"]
    n3["frontend/src/components/feedback/QueryState.tsx"]
    n4["frontend/src/components/releases/ReleaseMoveForm.tsx"]
    n5["frontend/src/features/mutationFeedback.ts"]
    n6["frontend/src/pages/ProjectReleaseDetailPage.tsx"]
    n7["frontend/src/services/projectService.ts"]
    n8["frontend/src/services/releaseService.ts"]
    n9["frontend/src/types/release.ts"]
    n10["frontend/src/utils/apiError.ts"]
    n3 --> n0
    n3 --> n10
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n4 --> n10
    n6 --> n0
    n6 --> n1
    n6 --> n3
    n6 --> n4
    n6 --> n5
    n6 --> n7
    n6 --> n8
    n6 --> n9
    n6 --> n10
    n8 --> n9
    click n0 "../modules/Button.md"
    click n1 "../modules/DisabledReason.md"
    click n2 "../modules/Select.md"
    click n3 "../modules/QueryState.md"
    click n4 "../modules/ReleaseMoveForm.md"
    click n5 "../modules/mutationFeedback.md"
    click n6 "../modules/ProjectReleaseDetailPage.md"
    click n7 "../modules/projectService.md"
    click n8 "../modules/releaseService.md"
    click n9 "../modules/types_release.md"
    click n10 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ProjectReleaseDetailPage](../modules/ProjectReleaseDetailPage.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [DisabledReason](../modules/DisabledReason.md) |
| Outbound | [Select](../modules/Select.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [mutationFeedback](../modules/mutationFeedback.md) |
| Outbound | [projectService](../modules/projectService.md) |
| Outbound | [releaseService](../modules/releaseService.md) |
| Outbound | [types_release](../modules/types_release.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ReleaseMoveFormProps](../entities/ReleaseMoveFormProps.md) | Interface | 18 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ReleaseMoveForm` | `({ release, onSuccess, onCancel }: ReleaseMoveFormProps)` | — | Moves one release to another project. The server reports every refusal before |
