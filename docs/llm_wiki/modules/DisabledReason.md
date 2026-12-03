# DisabledReason Module

**Path:** `frontend/src/components/common/DisabledReason.tsx`

## Description

_Auto-generated from `frontend/src/components/common/DisabledReason.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `clsx` | `clsx` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `DisabledReason` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/common/DisabledReason.tsx"]
    n1["frontend/src/components/iteration/IterationImportDialog.tsx"]
    n2["frontend/src/components/projects/PostUpdateDrawer.tsx"]
    n3["frontend/src/components/releases/ReleaseArchiveForm.tsx"]
    n4["frontend/src/components/releases/ReleaseForm.tsx"]
    n5["frontend/src/components/releases/ReleaseMoveForm.tsx"]
    n6["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n7["frontend/src/components/team/ImportTeamModal.tsx"]
    n8["frontend/src/pages/NativeConnectionPage.tsx"]
    n9["frontend/src/pages/ProjectReleaseDetailPage.tsx"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n9 --> n3
    n9 --> n4
    n9 --> n5
    click n0 "../modules/DisabledReason.md"
    click n1 "../modules/IterationImportDialog.md"
    click n2 "../modules/PostUpdateDrawer.md"
    click n3 "../modules/ReleaseArchiveForm.md"
    click n4 "../modules/ReleaseForm.md"
    click n5 "../modules/ReleaseMoveForm.md"
    click n6 "../modules/AgentManifestWorkflow.md"
    click n7 "../modules/ImportTeamModal.md"
    click n8 "../modules/NativeConnectionPage.md"
    click n9 "../modules/ProjectReleaseDetailPage.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [IterationImportDialog](../modules/IterationImportDialog.md) |
| Inbound | [PostUpdateDrawer](../modules/PostUpdateDrawer.md) |
| Inbound | [ReleaseArchiveForm](../modules/ReleaseArchiveForm.md) |
| Inbound | [ReleaseForm](../modules/ReleaseForm.md) |
| Inbound | [ReleaseMoveForm](../modules/ReleaseMoveForm.md) |
| Inbound | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) |
| Inbound | [ImportTeamModal](../modules/ImportTeamModal.md) |
| Inbound | [NativeConnectionPage](../modules/NativeConnectionPage.md) |
| Inbound | [ProjectReleaseDetailPage](../modules/ProjectReleaseDetailPage.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `DisabledReason` | `({ reason, className }: { reason?: string \| null \| false; className?: string })` | — | Says, next to a disabled button, what would enable it. Renders nothing when there is no reason. |
