# AgentAssignmentReadItem

**Location:** `frontend/src/types/agent.ts:846`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

An assignment as a person reads it, without routing evidence or the assigner's reason.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `task_id` | `number` | Yes | — | — |
| `actor_id` | `number` | Yes | — | — |
| `actor` | `{ id: number; name: string; display_name: string \| null; role: string } \| null` | Yes | — | — |
| `team_member_id` | `number \| null` | Yes | — | — |
| `purpose` | `AgentAssignmentPurpose \| string` | Yes | — | — |
| `queue_class` | `AgentAssignmentQueueClass \| string` | Yes | — | — |
| `state` | `AgentAssignmentState \| string` | Yes | — | — |
| `queue_rank` | `number` | Yes | — | — |
| `not_before` | `string \| null` | Yes | — | — |
| `task_version` | `number` | Yes | — | — |
| `model_binding_id` | `number \| null` | Yes | — | — |
| `model_binding_revision` | `number \| null` | Yes | — | — |
| `model_binding_status` | `AgentModelBindingStatus` | Yes | — | — |
| `model_binding_stale_reasons` | `string[]` | Yes | — | — |
| `model` | `{ model_catalog_key: string; provider: string; configured_model_alias: string } \| null` | Yes | — | — |
| `harness` | `AgentHarnessSession \| null` | No | — | — |
| `harness_sessions` | `AgentHarnessSession[]` | No | — | — |
| `created_at` | `string` | Yes | — | — |
| `updated_at` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentAssignmentReadItem (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/agent/AssignedAgentsSummary.test.tsx"]
    n2["frontend/src/components/agent/AssignedAgentsSummary.tsx"]
    n3["liveAssignment (frontend/src/features/agentTeamSetup/waitingWork.ts)"]
    n4["waitingStep (frontend/src/features/agentTeamSetup/waitingWork.ts)"]
    n5["frontend/src/services/agentService.ts"]
    n6["assignment (frontend/src/test/fixtures/waitingWork.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/AssignedAgentsSummary.test.md"
    click n2 "../modules/AssignedAgentsSummary.md"
    click n3 "../modules/agentTeamSetup_waitingWork.md"
    click n4 "../modules/agentTeamSetup_waitingWork.md"
    click n5 "../modules/agentService.md"
    click n6 "../modules/fixtures_waitingWork.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `actor`, `actor_id`, `created_at`, `harness`, `harness_sessions`, `id`, `model`, `model_binding_id`, `model_binding_revision`, `model_binding_stale_reasons`, `model_binding_status`, `not_before` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AssignedAgentsSummary.test` | import | [AssignedAgentsSummary.test](../modules/AssignedAgentsSummary.test.md) | — |
| `AssignedAgentsSummary` | import | [AssignedAgentsSummary](../modules/AssignedAgentsSummary.md) | — |
| `liveAssignment` | type_reference | [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) | — |
| `waitingStep` | type_reference | [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) | — |
| `agentService` | import | [agentService](../modules/agentService.md) | — |
| `assignment` | type_reference | [fixtures_waitingWork](../modules/fixtures_waitingWork.md) | — |
