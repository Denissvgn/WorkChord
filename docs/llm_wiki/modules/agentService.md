# agentService Module

**Path:** `frontend/src/services/agentService.ts`

## Description

_Auto-generated from `frontend/src/services/agentService.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../types/agent` | `AgentActorRosterItem`, `AgentAssignmentListParams`, `AgentAssignmentReadItem`, `AgentCapabilities`, `AgentCommandMetadata`, `AgentTeamRuntimeIdentityChangeReceipt`, `AgentModelBinding`, `AgentModelBindingCreate`, `AgentModelBindingDisable`, `AgentModelBindingListParams`, `AgentModelBindingUpdate`, `AgentModelCatalogCreate`, `AgentModelCatalogDisable`, `AgentModelCatalogEntry`, `AgentModelCatalogUpdate`, `ModelCard`, `ModelCardImportReport`, `ModelCardImportRequest`, `ModelCardRetire`, `AgentModelMutationReceipt`, `AgentPipelinePage`, `AgentProfileSkillCatalogItem`, `AgentRoutingPreviewCreate`, `AgentRoutingPreviewResponse`, `AgentRun`, `AgentTaskAssignment`, `AgentTeamApplyResponse`, `AgentTeamConnectRequest`, `AgentTeamMaster`, `PMHarnessAttach`, `PMHarnessHandoff`, `PMHarnessStatus`, `PMProjectOwner`, `AgentTeamPlan`, `AgentTeamRemovalPreview`, `AgentTeamSetupTarget`, `AgentTeamStartingPoints`, `AgentTeamWaitingRemovalPreview`, `AgentTeamStatus`, `AgentTeamTopology`, `AgentTeamValidation`, `ModelAwareAgentTaskAssignmentCreate`, `ModelAwareAgentTaskAssignmentUpdate`, `RoutingQualificationKey`, `RoutingQualificationKeyDeclare`, `RoutingQualificationKeyDetail`, `RoutingQualificationKeyRegistry`, `RoutingQualificationKeyRevise`, `ReviewerFeasibility`, `ReviewerFeasibilityRequest`, `TaskRoutingAssessmentCommand`, `TaskRoutingAssessmentHistory`, `TaskRoutingAssessmentMutationReceipt`, `TaskRoutingAssessmentState`, `TaskTimelineResponse` | Declaration | erased |
| `../utils/agentReason` | `agentReasonHeaders` | — | compiler-dependent |
| `./api` | `api` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `agentService` |
| Constants | `keyGatedRead`, `agentService` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/services/agentService.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/agentService.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (35) |
| Outbound | `frontend` (3) |

> All 38 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.
