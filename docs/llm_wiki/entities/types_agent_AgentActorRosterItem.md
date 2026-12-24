# AgentActorRosterItem

**Location:** `frontend/src/types/agent.ts:528`
**Kind:** Interface
**Bases:** `AgentActor`
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentActorRosterItem` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `actor_revision` | `number` | Yes | — | — |
| `directory_archived` | `boolean` | No | — | — |
| `profile_revision` | `string \| null` | Yes | — | — |
| `profile` | `AgentActorRosterProfile \| null` | Yes | — | — |
| `eligible_model_bindings` | `AgentModelBinding[]` | Yes | — | — |
| `queued_assignments` | `number` | Yes | — | — |
| `accepted_assignments` | `number` | Yes | — | — |
| `running_runs` | `number` | Yes | — | — |
| `project_access` | `boolean` | No | — | — |
| `warnings` | `AgentActorWarning[]` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentActorRosterItem (frontend/src/types/agent.ts)"]
    n1["AgentActor (frontend/src/types/agent.ts)"]
    n2["frontend/src/components/agent/RoutingCandidateComparison.tsx"]
    n3["frontend/src/components/agent/TaskRoutingPanel.test.tsx"]
    n4["frontend/src/components/agent/useReviewerFeasibility.ts"]
    n5["frontend/src/components/tasks/TaskReassign.capability.test.tsx"]
    n6["frontend/src/components/team/AgentModelAdministration.test.tsx"]
    n7["frontend/src/components/team/AgentModelAdministration.tsx"]
    n8["frontend/src/components/team/ConnectAgentSteps.test.tsx"]
    n9["frontend/src/components/team/directoryModel.test.ts"]
    n10["actorName (frontend/src/components/team/directoryModel.ts)"]
    n11["agentStatus (frontend/src/components/team/directoryModel.ts)"]
    n12["buildDirectory (frontend/src/components/team/directoryModel.ts)"]
    n13["rosterActorLabel (frontend/src/components/team/directoryModel.ts)"]
    n0 --> n1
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
    n13 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/types_agent.md"
    click n2 "../modules/RoutingCandidateComparison.md"
    click n3 "../modules/TaskRoutingPanel.test.md"
    click n4 "../modules/useReviewerFeasibility.md"
    click n5 "../modules/TaskReassign.capability.test.md"
    click n6 "../modules/AgentModelAdministration.test.md"
    click n7 "../modules/AgentModelAdministration.md"
    click n8 "../modules/ConnectAgentSteps.test.md"
    click n9 "../modules/directoryModel.test.md"
    click n10 "../modules/directoryModel.md"
    click n11 "../modules/directoryModel.md"
    click n12 "../modules/directoryModel.md"
    click n13 "../modules/directoryModel.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `accepted_assignments`, `actor_revision`, `directory_archived`, `eligible_model_bindings`, `profile`, `profile_revision`, `project_access`, `queued_assignments`, `running_runs`, `warnings` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentActor` | [types_agent](../modules/types_agent.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `RoutingCandidateComparison` | import | [RoutingCandidateComparison](../modules/RoutingCandidateComparison.md) | — |
| `TaskRoutingPanel.test` | import | [TaskRoutingPanel.test](../modules/TaskRoutingPanel.test.md) | — |
| `useReviewerFeasibility` | import | [useReviewerFeasibility](../modules/useReviewerFeasibility.md) | — |
| `TaskReassign.capability.test` | import | [TaskReassign.capability.test](../modules/TaskReassign.capability.test.md) | — |
| `AgentModelAdministration.test` | import | [AgentModelAdministration.test](../modules/AgentModelAdministration.test.md) | — |
| `AgentModelAdministration` | import | [AgentModelAdministration](../modules/AgentModelAdministration.md) | — |
| `ConnectAgentSteps.test` | import | [ConnectAgentSteps.test](../modules/ConnectAgentSteps.test.md) | — |
| `directoryModel.test` | import | [directoryModel.test](../modules/directoryModel.test.md) | — |
| `actorName` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `agentStatus` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `buildDirectory` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `rosterActorLabel` | type_reference | [directoryModel](../modules/directoryModel.md) | — |

> References: showing 12 of 22 logical references; 10 omitted by the 12-row generated summary limit.
