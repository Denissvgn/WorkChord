# TeamReview Module

**Path:** `frontend/src/components/team/TeamReview.tsx`

## Description

_Auto-generated from `frontend/src/components/team/TeamReview.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/operatingTeamService` | `ReviewGroup`, `TeamReviewRecord`, `TeamTransition` | Declaration | erased |
| `../../services/projectService` | `projectService` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `../projects/InitiativeForm` | `InitiativeForm` | — | compiler-dependent |
| `../projects/ProjectForm` | `ProjectForm` | — | compiler-dependent |
| `../ui` | `SlideOverDrawer` | — | compiler-dependent |
| `./TeamRecordLink` | `TeamRecordLink` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `lucide-react` | `ChevronRight` | — | compiler-dependent |
| `react` | `useId`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `Link` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TeamReview` |
| Constants | `GROUPS`, `PAGE_SIZE` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/Input.tsx"]
    n2["frontend/src/components/feedback/QueryState.tsx"]
    n3["frontend/src/components/projects/InitiativeForm.tsx"]
    n4["frontend/src/components/projects/ProjectForm.tsx"]
    n5["frontend/src/components/team/OperatingTeams.test.tsx"]
    n6["frontend/src/components/team/OperatingTeams.tsx"]
    n7["frontend/src/components/team/TeamRecordLink.tsx"]
    n8["frontend/src/components/team/TeamReview.tsx"]
    n9["frontend/src/components/ui/index.ts"]
    n10["frontend/src/services/operatingTeamService.ts"]
    n11["frontend/src/services/projectService.ts"]
    n2 --> n0
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n10
    n3 --> n11
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n10
    n4 --> n11
    n5 --> n6
    n5 --> n8
    n5 --> n10
    n5 --> n11
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n8
    n6 --> n10
    n6 --> n11
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n8 --> n7
    n8 --> n9
    n8 --> n10
    n8 --> n11
    click n0 "../modules/Button.md"
    click n1 "../modules/Input.md"
    click n2 "../modules/QueryState.md"
    click n3 "../modules/InitiativeForm.md"
    click n4 "../modules/ProjectForm.md"
    click n5 "../modules/OperatingTeams.test.md"
    click n6 "../modules/OperatingTeams.md"
    click n7 "../modules/TeamRecordLink.md"
    click n8 "../modules/TeamReview.md"
    click n9 "../modules/index.md"
    click n10 "../modules/operatingTeamService.md"
    click n11 "../modules/projectService.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [OperatingTeams.test](../modules/OperatingTeams.test.md) |
| Inbound | [OperatingTeams](../modules/OperatingTeams.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Input](../modules/Input.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [InitiativeForm](../modules/InitiativeForm.md) |
| Outbound | [ProjectForm](../modules/ProjectForm.md) |
| Outbound | [TeamRecordLink](../modules/TeamRecordLink.md) |
| Outbound | [index](../modules/index.md) |
| Outbound | [operatingTeamService](../modules/operatingTeamService.md) |
| Outbound | [projectService](../modules/projectService.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 5 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [EditTarget](../entities/EditTarget.md) | Type alias | 25 | `{ kind: 'initiative' \| 'project'; id: number }` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TeamReview` | `({ report }: { report: TeamTransition })` | — | — |
