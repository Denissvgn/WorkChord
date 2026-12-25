# agent Module

**Path:** `frontend/src/types/agent.ts`

## Description

_Auto-generated from `frontend/src/types/agent.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./task` | `Task` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AgentActor`, `AgentActorRole`, `AgentActorRosterItem`, `AgentActorRosterProfile`, `AgentActorRosterProfileSkill`, `AgentActorWarning`, `AgentAssignmentListParams`, `AgentAssignmentPurpose`, `AgentAssignmentQueueClass`, `AgentAssignmentReadItem`, `AgentAssignmentState`, `AgentCapabilities`, `AgentCommandMetadata`, `AgentHarnessSession`, `AgentModelBinding`, `AgentModelBindingCreate`, `AgentModelBindingDisable`, `AgentModelBindingListParams`, `AgentModelBindingStatus`, `AgentModelBindingUpdate`, `AgentModelCatalogCreate`, `AgentModelCatalogDisable`, `AgentModelCatalogEntry`, `AgentModelCatalogUpdate`, `AgentModelMatchBasis`, `AgentModelMutationReceipt`, `AgentModelTrustState`, `AgentPipeline`, `AgentPipelineColumn`, `AgentPipelinePage`, `AgentPipelineTask`, `AgentProfileSkillCatalogItem`, `AgentRoutingCandidate`, `AgentRoutingExclusion`, `AgentRoutingPreviewCreate`, `AgentRoutingPreviewResponse`, `AgentRun`, `AgentRunEvent`, `AgentTaskAssignment`, `AgentTeamActionReceipt`, `AgentTeamApplyResponse`, `AgentTeamConnectRequest`, `AgentTeamLifecycle`, `AgentTeamMaster`, `AgentTeamMemberSpec`, `AgentTeamMemberStatus`, `AgentTeamPlan`, `AgentTeamPlanAction`, `AgentTeamPlanWarning`, `AgentTeamReconciliationClass`, `AgentTeamRemovalPreview`, `AgentTeamRole`, `AgentTeamRuntimeHandoff`, `AgentTeamRuntimeIdentityChangeReceipt`, `AgentTeamRuntimeIdentityStatus`, `AgentTeamSetupStep`, `AgentTeamSetupTarget`, `AgentTeamSkillPackage`, `AgentTeamStartingPoints`, `AgentTeamStatus`, `AgentTeamStepState`, `AgentTeamTopology`, `AgentTeamValidation`, `AgentTeamWaitingRemovalPreview`, `AssessmentReasonCode`, `JsonObject`, `JsonPrimitive`, `JsonValue`, `ModelAwareAgentTaskAssignmentCreate`, `ModelAwareAgentTaskAssignmentUpdate`, `ModelAwareRoutingMode`, `ModelAwareRoutingStatus`, `ModelAwareRoutingTopologyReadiness`, `ModelAwareRoutingTopologySource`, `ModelAwareRoutingTopologyStatus`, `ModelCard`, `ModelCardBenchmark`, `ModelCardDomainStrength`, `ModelCardImportItem`, `ModelCardImportReport`, `ModelCardImportRequest`, `ModelCardLifecycleState`, `ModelCardPriceCliff`, `ModelCardPricing`, `ModelCardRetire`, `ModelContextTier`, `ModelCostTier`, `ModelEffort`, `ModelLatencyTier`, `ModelReasoningTier`, `NetworkAccess`, `NetworkAccessPlatformSteps`, `PIPELINE_COLUMNS`, `PMHarnessAttach`, `PMHarnessHandoff`, `PMHarnessStatus`, `PMProjectOwner`, `RequiredModelEffort`, `RequiredModelEnvelope`, `ReviewerFeasibility`, `ReviewerFeasibilityRequest`, `RoutingBlockerCode`, `RoutingQualificationKey`, `RoutingQualificationKeyDeclare`, `RoutingQualificationKeyDetail`, `RoutingQualificationKeyRegistry`, `RoutingQualificationKeyRevise`, `RoutingQualificationKeyRevision`, `RoutingQualificationKeyState`, `RoutingQualificationKeyUsage`, `SupplierCapacity`, `SupplierCapacityWindow`, `TaskDifficultyAxes`, `TaskDifficultyBand`, `TaskDifficultyScore`, `TaskReviewMode`, `TaskRoutingAssessment`, `TaskRoutingAssessmentCommand`, `TaskRoutingAssessmentHistory`, `TaskRoutingAssessmentMutationReceipt`, `TaskRoutingAssessmentState`, `TaskSkillLevel`, `TaskTimelineItem`, `TaskTimelineResponse` |
| Constants | `PIPELINE_COLUMNS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/types/agent.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/types_agent.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (68) |
| Outbound | `frontend` (1) |

> All 69 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AgentCommandMetadata](../entities/AgentCommandMetadata.md) | Interface | 98 | — | — |
| [AgentActor](../entities/types_agent_AgentActor.md) | Interface | 104 | — | — |
| [ModelAwareRoutingTopologyReadiness](../entities/ModelAwareRoutingTopologyReadiness.md) | Interface | 131 | — | — |
| [ModelAwareRoutingStatus](../entities/ModelAwareRoutingStatus.md) | Interface | 140 | — | — |
| [AgentCapabilities](../entities/AgentCapabilities.md) | Interface | 148 | — | — |
| [AgentProfileSkillCatalogItem](../entities/AgentProfileSkillCatalogItem.md) | Interface | 164 | — | — |
| [AgentActorRosterProfileSkill](../entities/types_agent_AgentActorRosterProfileSkill.md) | Interface | 171 | — | — |
| [AgentActorRosterProfile](../entities/types_agent_AgentActorRosterProfile.md) | Interface | 182 | — | — |
| [AgentModelCatalogEntry](../entities/types_agent_AgentModelCatalogEntry.md) | Interface | 193 | — | — |
| [SupplierCapacityWindow](../entities/types_agent_SupplierCapacityWindow.md) | Interface | 220 | — | — |
| [SupplierCapacity](../entities/types_agent_SupplierCapacity.md) | Interface | 227 | — | — |
| [ModelCardPriceCliff](../entities/ModelCardPriceCliff.md) | Interface | 236 | — | — |
| [ModelCardPricing](../entities/ModelCardPricing.md) | Interface | 243 | — | — |
| [ModelCardBenchmark](../entities/ModelCardBenchmark.md) | Interface | 254 | — | — |
| [ModelCardDomainStrength](../entities/ModelCardDomainStrength.md) | Interface | 264 | — | — |
| [ModelCard](../entities/types_agent_ModelCard.md) | Interface | 272 | — | — |
| [ModelCardImportItem](../entities/types_agent_ModelCardImportItem.md) | Interface | 296 | — | — |
| [ModelCardImportRequest](../entities/types_agent_ModelCardImportRequest.md) | Interface | 336 | — | — |
| [ModelCardImportReport](../entities/types_agent_ModelCardImportReport.md) | Interface | 341 | — | — |
| [ModelCardRetire](../entities/types_agent_ModelCardRetire.md) | Interface | 356 | — | — |
| [AgentModelCatalogCreate](../entities/types_agent_AgentModelCatalogCreate.md) | Interface | 360 | — | — |
| [AgentModelCatalogUpdate](../entities/types_agent_AgentModelCatalogUpdate.md) | Interface | 377 | — | — |
| [AgentModelCatalogDisable](../entities/types_agent_AgentModelCatalogDisable.md) | Interface | 395 | — | — |
| [AgentModelBinding](../entities/types_agent_AgentModelBinding.md) | Interface | 400 | — | — |
| [AgentModelBindingCreate](../entities/types_agent_AgentModelBindingCreate.md) | Interface | 421 | — | — |
| [AgentModelBindingUpdate](../entities/types_agent_AgentModelBindingUpdate.md) | Interface | 431 | — | — |
| [AgentModelBindingDisable](../entities/types_agent_AgentModelBindingDisable.md) | Interface | 440 | — | — |
| [AgentModelMutationReceipt](../entities/types_agent_AgentModelMutationReceipt.md) | Interface | 445 | — | — |
| [RoutingQualificationKey](../entities/types_agent_RoutingQualificationKey.md) | Interface | 466 | — | A deployment-declared key that catalog entries and task requirements may name. |
| [RoutingQualificationKeyRevision](../entities/types_agent_RoutingQualificationKeyRevision.md) | Interface | 478 | — | — |
| [RoutingQualificationKeyUsage](../entities/types_agent_RoutingQualificationKeyUsage.md) | Interface | 491 | — | — |
| [RoutingQualificationKeyDetail](../entities/types_agent_RoutingQualificationKeyDetail.md) | Interface | 500 | `RoutingQualificationKey` | — |
| [RoutingQualificationKeyRegistry](../entities/RoutingQualificationKeyRegistry.md) | Interface | 505 | — | — |
| [RoutingQualificationKeyDeclare](../entities/types_agent_RoutingQualificationKeyDeclare.md) | Interface | 511 | — | — |
| [RoutingQualificationKeyRevise](../entities/types_agent_RoutingQualificationKeyRevise.md) | Interface | 517 | — | — |
| [AgentActorWarning](../entities/types_agent_AgentActorWarning.md) | Interface | 524 | — | A condition of an actor that is kept as it is and reported, such as a link to a person's profile. |
| [AgentActorRosterItem](../entities/types_agent_AgentActorRosterItem.md) | Interface | 529 | `AgentActor` | — |
| [TaskDifficultyAxes](../entities/types_agent_TaskDifficultyAxes.md) | Interface | 544 | — | — |
| [RequiredModelEnvelope](../entities/types_agent_RequiredModelEnvelope.md) | Interface | 552 | — | — |
| [TaskRoutingAssessmentCommand](../entities/types_agent_TaskRoutingAssessmentCommand.md) | Interface | 563 | — | — |
| [TaskRoutingAssessment](../entities/types_agent_TaskRoutingAssessment.md) | Interface | 575 | — | — |
| [TaskRoutingAssessmentState](../entities/types_agent_TaskRoutingAssessmentState.md) | Interface | 595 | — | — |
| [TaskRoutingAssessmentHistory](../entities/TaskRoutingAssessmentHistory.md) | Interface | 602 | — | — |
| [TaskRoutingAssessmentMutationReceipt](../entities/types_agent_TaskRoutingAssessmentMutationReceipt.md) | Interface | 610 | — | — |
| [ReviewerFeasibilityRequest](../entities/types_agent_ReviewerFeasibilityRequest.md) | Interface | 624 | — | — |
| [ReviewerFeasibility](../entities/types_agent_ReviewerFeasibility.md) | Interface | 633 | — | — |
| [AgentRoutingPreviewCreate](../entities/types_agent_AgentRoutingPreviewCreate.md) | Interface | 653 | — | — |
| [AgentRoutingCandidate](../entities/types_agent_AgentRoutingCandidate.md) | Interface | 662 | — | — |
| [AgentRoutingExclusion](../entities/types_agent_AgentRoutingExclusion.md) | Interface | 707 | — | — |
| [AgentRoutingPreviewResponse](../entities/types_agent_AgentRoutingPreviewResponse.md) | Interface | 750 | — | — |
| [ModelAwareAgentTaskAssignmentCreate](../entities/types_agent_ModelAwareAgentTaskAssignmentCreate.md) | Interface | 779 | — | — |
| [ModelAwareAgentTaskAssignmentUpdate](../entities/types_agent_ModelAwareAgentTaskAssignmentUpdate.md) | Interface | 797 | — | — |
| [AgentTaskAssignment](../entities/types_agent_AgentTaskAssignment.md) | Interface | 812 | — | — |
| [AgentHarnessSession](../entities/types_agent_AgentHarnessSession.md) | Interface | 840 | — | A runtime session an actor declared for its assignment; the actor's declaration, not verified. |
| [AgentAssignmentReadItem](../entities/types_agent_AgentAssignmentReadItem.md) | Interface | 846 | — | An assignment as a person reads it, without routing evidence or the assigner's reason. |
| [AgentAssignmentListParams](../entities/AgentAssignmentListParams.md) | Interface | 870 | — | — |
| [AgentModelBindingListParams](../entities/AgentModelBindingListParams.md) | Interface | 878 | — | — |
| [AgentRunEvent](../entities/types_agent_AgentRunEvent.md) | Interface | 883 | — | — |
| [AgentRun](../entities/types_agent_AgentRun.md) | Interface | 896 | — | — |
| [AgentPipelineTask](../entities/AgentPipelineTask.md) | Interface | 936 | `Task` | — |
| [AgentPipeline](../entities/AgentPipeline.md) | Interface | 949 | — | — |
| [AgentPipelinePage](../entities/types_agent_AgentPipelinePage.md) | Interface | 967 | — | — |
| [TaskTimelineItem](../entities/types_agent_TaskTimelineItem.md) | Interface | 975 | — | — |
| [TaskTimelineResponse](../entities/types_agent_TaskTimelineResponse.md) | Interface | 986 | — | — |
| [AgentTeamSkillPackage](../entities/types_agent_AgentTeamSkillPackage.md) | Interface | 1002 | — | — |
| [AgentTeamMemberSpec](../entities/types_agent_AgentTeamMemberSpec.md) | Interface | 1008 | — | — |
| [AgentTeamConnectRequest](../entities/AgentTeamConnectRequest.md) | Interface | 1024 | — | — |
| [AgentTeamSetupTarget](../entities/types_agent_AgentTeamSetupTarget.md) | Interface | 1033 | — | — |
| [AgentTeamWaitingRemovalPreview](../entities/types_agent_AgentTeamWaitingRemovalPreview.md) | Interface | 1041 | — | — |
| [AgentTeamRemovalPreview](../entities/types_agent_AgentTeamRemovalPreview.md) | Interface | 1047 | `AgentTeamSetupTarget` | — |
| [AgentTeamMaster](../entities/types_agent_AgentTeamMaster.md) | Interface | 1055 | — | — |
| [AgentTeamStartingPoints](../entities/types_agent_AgentTeamStartingPoints.md) | Interface | 1072 | — | — |
| [AgentTeamValidation](../entities/AgentTeamValidation.md) | Interface | 1087 | — | — |
| [AgentTeamPlanAction](../entities/types_agent_AgentTeamPlanAction.md) | Interface | 1104 | — | — |
| [AgentTeamPlan](../entities/AgentTeamPlan.md) | Interface | 1121 | — | — |
| [AgentTeamPlanWarning](../entities/types_agent_AgentTeamPlanWarning.md) | Interface | 1134 | — | A member the plan leaves unchanged although something about it needs the operator, such as an unconfirmed key delivery. |
| [AgentTeamActionReceipt](../entities/types_agent_AgentTeamActionReceipt.md) | Interface | 1143 | — | — |
| [AgentTeamApplyResponse](../entities/types_agent_AgentTeamApplyResponse.md) | Interface | 1157 | — | — |
| [NetworkAccessPlatformSteps](../entities/types_agent_NetworkAccessPlatformSteps.md) | Interface | 1172 | — | — |
| [NetworkAccess](../entities/types_agent_NetworkAccess.md) | Interface | 1178 | — | How a remote host reaches the server, generated from its configured public origin. |
| [AgentTeamRuntimeHandoff](../entities/types_agent_AgentTeamRuntimeHandoff.md) | Interface | 1198 | — | — |
| [AgentTeamRuntimeIdentityStatus](../entities/types_agent_AgentTeamRuntimeIdentityStatus.md) | Interface | 1220 | — | Which runtime instance acknowledged a member's handoff; unknown for an acknowledgement made before the identity existed. |
| [AgentTeamRuntimeIdentityChangeReceipt](../entities/types_agent_AgentTeamRuntimeIdentityChangeReceipt.md) | Interface | 1231 | — | The receipt of an operator's acknowledgement that settled a member's changed runtime identity. |
| [AgentTeamMemberStatus](../entities/types_agent_AgentTeamMemberStatus.md) | Interface | 1242 | — | — |
| [AgentTeamTopology](../entities/types_agent_AgentTeamTopology.md) | Interface | 1279 | — | The team as any workspace reader sees it: who fills each role and which runtime reference runs it. |
| [PMHarnessAttach](../entities/types_agent_PMHarnessAttach.md) | Interface | 1285 | — | — |
| [PMHarnessStatus](../entities/types_agent_PMHarnessStatus.md) | Interface | 1293 | — | — |
| [PMHarnessHandoff](../entities/types_agent_PMHarnessHandoff.md) | Interface | 1315 | — | — |
| [PMProjectOwner](../entities/types_agent_PMProjectOwner.md) | Interface | 1323 | — | — |
| [AgentTeamSetupStep](../entities/types_agent_AgentTeamSetupStep.md) | Interface | 1329 | — | — |
| [AgentTeamStatus](../entities/AgentTeamStatus.md) | Interface | 1336 | — | — |
| [JsonPrimitive](../entities/JsonPrimitive.md) | Type alias | 3 | `string \| number \| boolean \| null` | — |
| [JsonValue](../entities/JsonValue.md) | Type alias | 4 | `JsonPrimitive \| JsonValue[] \| { [key: string]: JsonValue }` | — |
| [JsonObject](../entities/types_agent_JsonObject.md) | Type alias | 5 | `{ [key: string]: JsonValue }` | — |
| [AgentActorRole](../entities/AgentActorRole.md) | Type alias | 7 | `'pm' \| 'worker' \| 'verifier'` | — |
| [AgentAssignmentPurpose](../entities/types_agent_AgentAssignmentPurpose.md) | Type alias | 8 | `'execution' \| 'verification'` | — |
| [AgentAssignmentQueueClass](../entities/types_agent_AgentAssignmentQueueClass.md) | Type alias | 9 | `'normal' \| 'rework' \| 'recovery'` | — |
| [AgentAssignmentState](../entities/types_agent_AgentAssignmentState.md) | Type alias | 10 | `'queued' \| 'accepted' \| 'fulfilled' \| 'cancelled'` | — |
| [AgentModelBindingStatus](../entities/AgentModelBindingStatus.md) | Type alias | 11 | `'not_selected' \| 'current' \| 'stale' \| 'unresolved'` | — |
| [AgentModelTrustState](../entities/AgentModelTrustState.md) | Type alias | 12 | `'matched' \| 'mismatch' \| 'unreported' \| 'unverifiable'` | — |
| [AgentModelMatchBasis](../entities/AgentModelMatchBasis.md) | Type alias | 13 | `'configured_alias' \| 'catalog_key'` | — |
| [ModelReasoningTier](../entities/ModelReasoningTier.md) | Type alias | 15 | `1 \| 2 \| 3` | — |
| [ModelEffort](../entities/types_agent_ModelEffort.md) | Type alias | 16 | `'unknown' \| 'low' \| 'medium' \| 'high' \| 'xhigh' \| 'max'` | — |
| [RequiredModelEffort](../entities/RequiredModelEffort.md) | Type alias | 17 | `Exclude<ModelEffort, 'unknown'>` | — |
| [ModelContextTier](../entities/ModelContextTier.md) | Type alias | 18 | `'small' \| 'medium' \| 'large'` | — |
| [ModelCostTier](../entities/ModelCostTier.md) | Type alias | 19 | `'low' \| 'medium' \| 'high'` | — |
| [ModelLatencyTier](../entities/ModelLatencyTier.md) | Type alias | 20 | `'fast' \| 'balanced' \| 'slow'` | — |
| [TaskDifficultyScore](../entities/TaskDifficultyScore.md) | Type alias | 21 | `1 \| 2 \| 3` | — |
| [TaskSkillLevel](../entities/TaskSkillLevel.md) | Type alias | 22 | `1 \| 2 \| 3 \| 4 \| 5` | — |
| [TaskDifficultyBand](../entities/TaskDifficultyBand.md) | Type alias | 23 | `'routine' \| 'standard' \| 'advanced'` | — |
| [TaskReviewMode](../entities/TaskReviewMode.md) | Type alias | 24 | `'none' \| 'standard' \| 'independent' \| 'specialist-independent'` | — |
| [AssessmentReasonCode](../entities/types_agent_AssessmentReasonCode.md) | Type alias | 26 | <pre><code>&#124; &#39;novel&#45;architecture&#39;&#10;    &#124; &#39;material&#45;ambiguity&#39;&#10;    &#124; &#39;broad&#45;context&#39;&#10;    &#124; &#39;security&#39;&#10;    &#124; &#39;authorization&#39;&#10;    &#124; &#39;migration&#39;&#10;    &#124; &#39;data&#45;integrity&#39;&#10;    &#124; &#39;concurrency&#39;&#10;    &#124; &#39;production&#39;&#10;    &#124; &#39;irreversible&#45;change&#39;&#10;    &#124; &#39;independent&#45;verification&#39;&#10;    &#124; &#39;specialist&#45;verification&#39;</code></pre> | — |
| [RoutingBlockerCode](../entities/types_agent_RoutingBlockerCode.md) | Type alias | 40 | <pre><code>&#124; &#39;assignment&#95;purpose&#95;queue&#95;class&#95;incompatible&#39;&#10;    &#124; &#39;assessment&#95;missing&#39;&#10;    &#124; &#39;assessment&#95;stale&#39;&#10;    &#124; &#39;assessment&#95;policy&#95;mismatch&#39;&#10;    &#124; &#39;assessment&#95;low&#95;confidence&#39;&#10;    &#124; &#39;task&#95;definition&#95;not&#95;ready&#39;&#10;    &#124; &#39;task&#95;status&#95;incompatible&#39;&#10;    &#124; &#39;task&#95;deferred&#39;&#10;    &#124; &#39;task&#95;composite&#39;&#10;    &#124; &#39;task&#95;dependency&#95;unresolved&#39;&#10;    &#124; &#39;actor&#95;disabled&#39;&#10;    &#124; &#39;actor&#95;role&#95;incompatible&#39;&#10;    &#124; &#39;actor&#95;scope&#95;missing&#39;&#10;    &#124; &#39;actor&#95;policy&#95;incompatible&#39;&#10;    &#124; &#39;actor&#95;topology&#95;incompatible&#39;&#10;    &#124; &#39;actor&#95;profile&#95;missing&#39;&#10;    &#124; &#39;capacity&#95;owner&#95;missing&#39;&#10;    &#124; &#39;capacity&#95;owner&#95;profile&#95;missing&#39;&#10;    &#124; &#39;actor&#95;capacity&#95;profile&#95;mismatch&#39;&#10;    &#124; &#39;profile&#95;kind&#95;human&#39;&#10;    &#124; &#39;profile&#95;kind&#95;unsupported&#39;&#10;    &#124; &#39;profile&#95;automation&#95;disabled&#39;&#10;    &#124; &#39;profile&#95;assignment&#95;mode&#95;missing&#39;&#10;    &#124; &#39;required&#95;skill&#95;missing&#39;&#10;    &#124; &#39;required&#95;skill&#95;level&#95;insufficient&#39;&#10;    &#124; &#39;required&#95;skill&#95;blocking&#95;weakness&#39;&#10;    &#124; &#39;model&#95;binding&#95;missing&#39;&#10;    &#124; &#39;model&#95;binding&#95;disabled&#39;&#10;    &#124; &#39;model&#95;binding&#95;stale&#39;&#10;    &#124; &#39;model&#95;catalog&#95;missing&#39;&#10;    &#124; &#39;model&#95;catalog&#95;disabled&#39;&#10;    &#124; &#39;model&#95;reasoning&#95;tier&#95;insufficient&#39;&#10;    &#124; &#39;model&#95;context&#95;tier&#95;insufficient&#39;&#10;    &#124; &#39;model&#95;effort&#95;insufficient&#39;&#10;    &#124; &#39;model&#95;qualification&#95;missing&#39;&#10;    &#124; &#39;model&#95;modality&#95;missing&#39;&#10;    &#124; &#39;model&#95;tool&#95;missing&#39;&#10;    &#124; &#39;model&#95;data&#95;policy&#95;missing&#39;&#10;    &#124; &#39;capacity&#95;unavailable&#39;&#10;    &#124; &#39;workload&#95;limit&#95;exceeded&#39;&#10;    &#124; &#39;vacation&#95;conflict&#39;&#10;    &#124; &#39;schedule&#95;missing&#39;&#10;    &#124; &#39;schedule&#95;conflict&#39;&#10;    &#124; &#39;queue&#95;limit&#95;exceeded&#39;&#10;    &#124; &#39;current&#95;work&#95;conflict&#39;&#10;    &#124; &#39;reviewer&#95;profile&#95;missing&#39;&#10;    &#124; &#39;reviewer&#95;profile&#95;mismatch&#39;&#10;    &#124; &#39;verification&#95;actor&#95;not&#95;independent&#39;&#10;    &#124; &#39;verification&#95;profile&#95;not&#95;independent&#39;&#10;    &#124; &#39;verification&#95;independence&#95;unverifiable&#39;&#10;    &#124; &#39;verification&#95;specialist&#95;skill&#95;missing&#39;&#10;    &#124; &#39;preview&#95;not&#95;found&#39;&#10;    &#124; &#39;preview&#95;stale&#39;&#10;    &#124; &#39;preview&#95;expired&#39;&#10;    &#124; &#39;preview&#95;digest&#95;mismatch&#39;&#10;    &#124; &#39;no&#95;eligible&#95;candidate&#39;</code></pre> | — |
| [ModelAwareRoutingMode](../entities/ModelAwareRoutingMode.md) | Type alias | 120 | `'off' \| 'shadow' \| 'enforced'` | — |
| [ModelAwareRoutingTopologyStatus](../entities/ModelAwareRoutingTopologyStatus.md) | Type alias | 122 | <pre><code>&#124; &#39;unavailable&#39;&#10;    &#124; &#39;not&#95;ready&#39;&#10;    &#124; &#39;ready&#39;</code></pre> | — |
| [ModelAwareRoutingTopologySource](../entities/ModelAwareRoutingTopologySource.md) | Type alias | 127 | <pre><code>&#124; &#39;unavailable&#39;&#10;    &#124; &#39;agent&#45;team&#45;master&#45;v1&#39;</code></pre> | — |
| [ModelCardLifecycleState](../entities/ModelCardLifecycleState.md) | Type alias | 218 | `'active' \| 'retired'` | — |
| [ModelCardPriceInput](../entities/ModelCardPriceInput.md) | Type alias | 294 | `string \| number` | — |
| [RoutingQualificationKeyState](../entities/RoutingQualificationKeyState.md) | Type alias | 463 | `'active' \| 'retired'` | — |
| [AgentPipelineColumn](../entities/AgentPipelineColumn.md) | Type alias | 965 | `typeof PIPELINE_COLUMNS[number]` | — |
| [AgentTeamRole](../entities/AgentTeamRole.md) | Type alias | 991 | `'pm' \| 'worker' \| 'verifier'` | — |
| [AgentTeamStepState](../entities/AgentTeamStepState.md) | Type alias | 992 | `'done' \| 'warn' \| 'blocked' \| 'todo'` | — |
| [AgentTeamLifecycle](../entities/AgentTeamLifecycle.md) | Type alias | 993 | <pre><code>&#124; &#39;desired&#39;&#10;    &#124; &#39;configured&#39;&#10;    &#124; &#39;credential&#95;delivered&#39;&#10;    &#124; &#39;onboarding&#39;&#10;    &#124; &#39;connected&#39;&#10;    &#124; &#39;runtime&#95;ready&#39;&#10;    &#124; &#39;disabled&#39;</code></pre> | — |
| [AgentTeamReconciliationClass](../entities/types_agent_AgentTeamReconciliationClass.md) | Type alias | 1095 | <pre><code>&#124; &#39;create&#39;&#10;    &#124; &#39;safe&#95;update&#39;&#10;    &#124; &#39;no&#95;change&#39;&#10;    &#124; &#39;blocked&#95;conflict&#39;&#10;    &#124; &#39;requires&#95;replacement&#39;&#10;    &#124; &#39;propose&#95;disable&#39;&#10;    &#124; &#39;unmanaged&#39;</code></pre> | — |
