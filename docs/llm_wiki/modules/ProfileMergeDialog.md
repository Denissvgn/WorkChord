# ProfileMergeDialog Module

**Path:** `frontend/src/components/team/ProfileMergeDialog.tsx`

## Description

_Auto-generated from `frontend/src/components/team/ProfileMergeDialog.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../types/team` | `TeamMemberProfileMergeConflict`, `TeamMemberProfileMergePreview`, `TeamMemberProfileMergeResult` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/Modal` | `Modal` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery` | — | compiler-dependent |
| `react` | `FormEvent` | Specifier | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ProfileMergeDialog` |
| Constants | `KNOWN_CONFLICTS` |
| Module calls | `KNOWN_CONFLICTS = Set` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/Input.tsx"]
    n2["frontend/src/components/common/Modal.tsx"]
    n3["frontend/src/components/common/Select.tsx"]
    n4["frontend/src/components/feedback/QueryState.tsx"]
    n5["frontend/src/components/team/ProfileMergeDialog.test.tsx"]
    n6["frontend/src/components/team/ProfileMergeDialog.tsx"]
    n7["frontend/src/components/team/TeamProfileManager.tsx"]
    n8["frontend/src/services/teamService.ts"]
    n9["frontend/src/types/team.ts"]
    n10["frontend/src/utils/apiError.ts"]
    n3 --> n1
    n4 --> n0
    n4 --> n10
    n5 --> n6
    n5 --> n9
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n6 --> n8
    n6 --> n9
    n6 --> n10
    n7 --> n0
    n7 --> n1
    n7 --> n3
    n7 --> n4
    n7 --> n6
    n7 --> n8
    n7 --> n9
    n7 --> n10
    n8 --> n9
    click n0 "../modules/Button.md"
    click n1 "../modules/Input.md"
    click n2 "../modules/Modal.md"
    click n3 "../modules/Select.md"
    click n4 "../modules/QueryState.md"
    click n5 "../modules/ProfileMergeDialog.test.md"
    click n6 "../modules/ProfileMergeDialog.md"
    click n7 "../modules/TeamProfileManager.md"
    click n8 "../modules/teamService.md"
    click n9 "../modules/types_team.md"
    click n10 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ProfileMergeDialog.test](../modules/ProfileMergeDialog.test.md) |
| Inbound | [TeamProfileManager](../modules/TeamProfileManager.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Input](../modules/Input.md) |
| Outbound | [Modal](../modules/Modal.md) |
| Outbound | [Select](../modules/Select.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [teamService](../modules/teamService.md) |
| Outbound | [types_team](../modules/types_team.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ProfileMergeDialogProps](../entities/ProfileMergeDialogProps.md) | Interface | 19 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ProfileMergeDialog` | `({ open, survivor, onClose, onMerged }: ProfileMergeDialogProps)` | — | Merges a duplicate profile into the open one. The operator picks the duplicate, reads the preview (every |
