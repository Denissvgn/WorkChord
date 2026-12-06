# triageService Module

**Path:** `frontend/src/services/triageService.ts`

## Description

_Auto-generated from `frontend/src/services/triageService.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../types/team` | `AssigneeRecommendation` | Declaration | erased |
| `../types/triage` | `TriageActionRequest`, `TriageClassificationSuggestion`, `TriageConvertToTaskRequest`, `TriageConvertToTaskResponse`, `TriageDuplicateRequest`, `TriageDuplicateSuggestionsResponse`, `TriageItem`, `TriageItemCreate`, `TriageItemUpdate`, `TriageListParams`, `TriageSnoozeRequest`, `TriageTaskDraftRequest`, `TriageTaskDraftResponse` | Declaration | erased |
| `./api` | `api` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `FrontendTriageService`, `triageService` |
| Constants | `triageService` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/layout/AppSidebar.tsx"]
    n1["frontend/src/components/tasks/TaskForm.tsx"]
    n2["frontend/src/components/team/AssigneeRecommendationsPanel.tsx"]
    n3["frontend/src/components/triage/ConvertTriageDrawer.tsx"]
    n4["frontend/src/components/triage/TriageDetailPanel.tsx"]
    n5["frontend/src/features/planningMasters/usePlanningReadiness.ts"]
    n6["frontend/src/pages/TriagePage.tsx"]
    n7["frontend/src/services/api.ts"]
    n8["frontend/src/services/triageService.ts"]
    n9["frontend/src/types/team.ts"]
    n10["frontend/src/types/triage.ts"]
    n0 --> n8
    n1 --> n2
    n1 --> n8
    n1 --> n9
    n1 --> n10
    n2 --> n8
    n3 --> n2
    n3 --> n8
    n3 --> n9
    n3 --> n10
    n4 --> n8
    n4 --> n10
    n5 --> n8
    n5 --> n9
    n6 --> n3
    n6 --> n4
    n6 --> n8
    n6 --> n10
    n8 --> n7
    n8 --> n9
    n8 --> n10
    click n0 "../modules/AppSidebar.md"
    click n1 "../modules/TaskForm.md"
    click n2 "../modules/AssigneeRecommendationsPanel.md"
    click n3 "../modules/ConvertTriageDrawer.md"
    click n4 "../modules/TriageDetailPanel.md"
    click n5 "../modules/usePlanningReadiness.md"
    click n6 "../modules/TriagePage.md"
    click n7 "../modules/api.md"
    click n8 "../modules/triageService.md"
    click n9 "../modules/types_team.md"
    click n10 "../modules/types_triage.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AppSidebar](../modules/AppSidebar.md) |
| Inbound | [TaskForm](../modules/TaskForm.md) |
| Inbound | [AssigneeRecommendationsPanel](../modules/AssigneeRecommendationsPanel.md) |
| Inbound | [ConvertTriageDrawer](../modules/ConvertTriageDrawer.md) |
| Inbound | [TriageDetailPanel](../modules/TriageDetailPanel.md) |
| Inbound | [usePlanningReadiness](../modules/usePlanningReadiness.md) |
| Inbound | [TriagePage](../modules/TriagePage.md) |
| Outbound | [api](../modules/api.md) |
| Outbound | [types_team](../modules/types_team.md) |
| Outbound | [types_triage](../modules/types_triage.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [FrontendTriageService](../entities/FrontendTriageService.md) | Interface | 47 | — | — |
