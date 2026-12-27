# AgentModelBinding

**Location:** `frontend/src/types/agent.ts:400`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentModelBinding` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `actor_id` | `number` | Yes | — | — |
| `model_catalog_id` | `number` | Yes | — | — |
| `is_default` | `boolean` | Yes | — | — |
| `enabled` | `boolean` | Yes | — | — |
| `tool_tags` | `string[]` | Yes | — | — |
| `data_policy_tags` | `string[]` | Yes | — | — |
| `revision` | `number` | Yes | — | — |
| `model_catalog_key` | `string \| null` | Yes | — | — |
| `selectable` | `boolean` | Yes | — | — |
| `model_catalog` | `AgentModelCatalogEntry \| null` | Yes | — | — |
| `live_assignment_count` | `number` | Yes | — | — |
| `historical_assignment_count` | `number` | Yes | — | — |
| `run_reference_count` | `number` | Yes | — | — |
| `created_at` | `string` | Yes | — | — |
| `updated_at` | `string` | Yes | — | — |
| `capacity` | `SupplierCapacity \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentModelBinding (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/agent/RoutingCandidateComparison.tsx"]
    n2["frontend/src/components/agent/TaskRoutingPanel.test.tsx"]
    n3["frontend/src/components/capacity/QuotaReading.test.tsx"]
    n4["frontend/src/components/tasks/TaskReassign.capability.test.tsx"]
    n5["frontend/src/components/team/AgentModelAdministration.test.tsx"]
    n6["frontend/src/components/team/AgentModelAdministration.tsx"]
    n7["catalogLiveAssignments (frontend/src/components/team/auditedChange.ts)"]
    n8["frontend/src/components/team/directoryModel.test.ts"]
    n9["modelName (frontend/src/components/team/directoryModel.ts)"]
    n10["ModelBindings (frontend/src/components/team/ModelBindings.tsx)"]
    n11["cardAgents (frontend/src/components/team/modelCardsModel.ts)"]
    n12["frontend/src/components/team/ModelCardsView.test.tsx"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/RoutingCandidateComparison.md"
    click n2 "../modules/TaskRoutingPanel.test.md"
    click n3 "../modules/QuotaReading.test.md"
    click n4 "../modules/TaskReassign.capability.test.md"
    click n5 "../modules/AgentModelAdministration.test.md"
    click n6 "../modules/AgentModelAdministration.md"
    click n7 "../modules/auditedChange.md"
    click n8 "../modules/directoryModel.test.md"
    click n9 "../modules/directoryModel.md"
    click n10 "../modules/ModelBindings.md"
    click n11 "../modules/modelCardsModel.md"
    click n12 "../modules/ModelCardsView.test.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `actor_id`, `capacity`, `created_at`, `data_policy_tags`, `enabled`, `historical_assignment_count`, `id`, `is_default`, `live_assignment_count`, `model_catalog`, `model_catalog_id`, `model_catalog_key` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `RoutingCandidateComparison` | import | [RoutingCandidateComparison](../modules/RoutingCandidateComparison.md) | — |
| `TaskRoutingPanel.test` | import | [TaskRoutingPanel.test](../modules/TaskRoutingPanel.test.md) | — |
| `QuotaReading.test` | import | [QuotaReading.test](../modules/QuotaReading.test.md) | — |
| `TaskReassign.capability.test` | import | [TaskReassign.capability.test](../modules/TaskReassign.capability.test.md) | — |
| `AgentModelAdministration.test` | import | [AgentModelAdministration.test](../modules/AgentModelAdministration.test.md) | — |
| `AgentModelAdministration` | import | [AgentModelAdministration](../modules/AgentModelAdministration.md) | — |
| `catalogLiveAssignments` | type_reference | [auditedChange](../modules/auditedChange.md) | — |
| `directoryModel.test` | import | [directoryModel.test](../modules/directoryModel.test.md) | — |
| `modelName` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `ModelBindings` | type_reference | [ModelBindings](../modules/ModelBindings.md) | — |
| `cardAgents` | type_reference | [modelCardsModel](../modules/modelCardsModel.md) | — |
| `ModelCardsView.test` | import | [ModelCardsView.test](../modules/ModelCardsView.test.md) | — |

> References: showing 12 of 17 logical references; 5 omitted by the 12-row generated summary limit.
