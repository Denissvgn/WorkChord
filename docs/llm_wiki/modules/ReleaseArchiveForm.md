# ReleaseArchiveForm Module

**Path:** `frontend/src/components/releases/ReleaseArchiveForm.tsx`

## Description

_Auto-generated from `frontend/src/components/releases/ReleaseArchiveForm.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/mutationFeedback` | `MutationFeedbackMeta` | Declaration | erased |
| `../../services/releaseService` | `releaseService` | — | compiler-dependent |
| `../../types/release` | `Release` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/DisabledReason` | `DisabledReason` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQueryClient` | — | compiler-dependent |
| `lucide-react` | `Archive` | — | compiler-dependent |
| `react` | `FormEvent` | Declaration | erased |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ReleaseArchiveForm` |
| Constants | `inputClassName` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/DisabledReason.tsx"]
    n2["frontend/src/components/releases/ReleaseArchiveForm.tsx"]
    n3["frontend/src/features/mutationFeedback.ts"]
    n4["frontend/src/pages/ProjectReleaseDetailPage.tsx"]
    n5["frontend/src/services/releaseService.ts"]
    n6["frontend/src/types/release.ts"]
    n7["frontend/src/utils/apiError.ts"]
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n5 --> n6
    click n0 "../modules/Button.md"
    click n1 "../modules/DisabledReason.md"
    click n2 "../modules/ReleaseArchiveForm.md"
    click n3 "../modules/mutationFeedback.md"
    click n4 "../modules/ProjectReleaseDetailPage.md"
    click n5 "../modules/releaseService.md"
    click n6 "../modules/types_release.md"
    click n7 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ProjectReleaseDetailPage](../modules/ProjectReleaseDetailPage.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [DisabledReason](../modules/DisabledReason.md) |
| Outbound | [mutationFeedback](../modules/mutationFeedback.md) |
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
| [ReleaseArchiveFormProps](../entities/ReleaseArchiveFormProps.md) | Interface | 15 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ReleaseArchiveForm` | `({ release, onSuccess, onCancel }: ReleaseArchiveFormProps)` | — | Archives a historical or duplicate release with its reason; links and history stay. |
