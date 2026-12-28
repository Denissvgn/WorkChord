# GitHubReadsOffNote Module

**Path:** `frontend/src/components/tasks/GitHubReadsOffNote.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/GitHubReadsOffNote.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../utils/apiError` | `getApiNextStep` | — | compiler-dependent |
| `./RefusalNextStepNote` | `RefusalNextStepNote` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `GitHubReadsOffNote` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/tasks/GitHubReadsOffNote.tsx"]
    n1["frontend/src/components/tasks/GitHubReconciliationPanel.tsx"]
    n2["frontend/src/components/tasks/RefusalNextStepNote.tsx"]
    n3["frontend/src/components/tasks/TaskTimelinePanel.tsx"]
    n4["frontend/src/utils/apiError.ts"]
    n0 --> n2
    n0 --> n4
    n1 --> n0
    n1 --> n4
    n3 --> n0
    n3 --> n4
    click n0 "../modules/GitHubReadsOffNote.md"
    click n1 "../modules/GitHubReconciliationPanel.md"
    click n2 "../modules/RefusalNextStepNote.md"
    click n3 "../modules/TaskTimelinePanel.md"
    click n4 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [GitHubReconciliationPanel](../modules/GitHubReconciliationPanel.md) |
| Inbound | [TaskTimelinePanel](../modules/TaskTimelinePanel.md) |
| Outbound | [RefusalNextStepNote](../modules/RefusalNextStepNote.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `GitHubReadsOffNote` | `({ error }: { error: unknown })` | — | GitHub was not contacted because this server is not set up to read it: a setting to change, not an outage or a failed check. |
