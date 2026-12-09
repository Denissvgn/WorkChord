# MilestonesSection Module

**Path:** `frontend/src/components/projects/MilestonesSection.tsx`

## Description

_Auto-generated from `frontend/src/components/projects/MilestonesSection.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../types/project` | `ProjectMilestone`, `ProjectMilestoneTaskGroup` | Declaration | erased |
| `../../utils/formatDate` | `formatDate` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/DisabledControl` | `DisabledControl` | — | compiler-dependent |
| `../ui` | `SectionCard` | — | compiler-dependent |
| `./projectDetailShared` | `formatNumber`, `milestoneStatusLabelKeys`, `t` | — | compiler-dependent |
| `./projectStatusStyles` | `projectStatusBadgeClassName` | — | compiler-dependent |
| `clsx` | `clsx` | — | compiler-dependent |
| `lucide-react` | `ArrowDown`, `ArrowUp`, `CheckCircle2`, `Edit`, `Plus`, `Target`, `Trash2`, `XCircle` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `MilestonesSection` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/DisabledControl.tsx"]
    n2["frontend/src/components/projects/MilestonesSection.tsx"]
    n3["frontend/src/components/projects/projectDetailShared.ts"]
    n4["frontend/src/components/projects/projectStatusStyles.ts"]
    n5["frontend/src/components/projects/ProjectSummaryTab.tsx"]
    n6["frontend/src/components/ui/index.ts"]
    n7["frontend/src/features/identity/useReadOnly.ts"]
    n8["frontend/src/types/project.ts"]
    n9["frontend/src/utils/formatDate.ts"]
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n2 --> n9
    n3 --> n8
    n4 --> n8
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n5 --> n9
    click n0 "../modules/Button.md"
    click n1 "../modules/DisabledControl.md"
    click n2 "../modules/MilestonesSection.md"
    click n3 "../modules/projectDetailShared.md"
    click n4 "../modules/projectStatusStyles.md"
    click n5 "../modules/ProjectSummaryTab.md"
    click n6 "../modules/index.md"
    click n7 "../modules/useReadOnly.md"
    click n8 "../modules/types_project.md"
    click n9 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ProjectSummaryTab](../modules/ProjectSummaryTab.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [DisabledControl](../modules/DisabledControl.md) |
| Outbound | [projectDetailShared](../modules/projectDetailShared.md) |
| Outbound | [projectStatusStyles](../modules/projectStatusStyles.md) |
| Outbound | [index](../modules/index.md) |
| Outbound | [useReadOnly](../modules/useReadOnly.md) |
| Outbound | [types_project](../modules/types_project.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `MilestonesSection` | <pre><code>&#40;&#123;&#10;    milestones&#44;&#10;    groups&#44;&#10;    isLoading&#44;&#10;    isActionPending&#44;&#10;    actionError&#44;&#10;    onCreate&#44;&#10;    onEdit&#44;&#10;    onComplete&#44;&#10;    onCancel&#44;&#10;    onDelete&#44;&#10;    onMove&#44;&#10;&#125;&#58; &#123;&#10;    milestones&#58; ProjectMilestone&#91;&#93;&#59;&#10;    groups&#58; ProjectMilestoneTaskGroup&#91;&#93;&#59;&#10;    isLoading&#58; boolean&#59;&#10;    isActionPending&#58; boolean&#59;&#10;    actionError&#58; string &#124; null&#59;&#10;    onCreate&#58; &#40;&#41; &#61;&#62; void&#59;&#10;    onEdit&#58; &#40;milestone&#58; ProjectMilestone&#41; &#61;&#62; void&#59;&#10;    onComplete&#58; &#40;milestone&#58; ProjectMilestone&#41; &#61;&#62; void&#59;&#10;    onCancel&#58; &#40;milestone&#58; ProjectMilestone&#41; &#61;&#62; void&#59;&#10;    onDelete&#58; &#40;milestone&#58; ProjectMilestone&#41; &#61;&#62; void&#59;&#10;    onMove&#58; &#40;milestoneId&#58; number&#44; direction&#58; &#45;1 &#124; 1&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | — |
