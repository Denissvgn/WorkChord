# AgentTeamConnectRequest

**Location:** `frontend/src/types/agent.ts:1024`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentTeamConnectRequest` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `existing_actor_id` | `number` | No | — | — |
| `topology_key` | `string` | Yes | — | — |
| `expected_topology_revision` | `number` | Yes | — | — |
| `member` | `AgentTeamMemberSpec` | Yes | — | — |
| `additional_pm` | `boolean` | No | — | — |
| `team_display_name` | `string` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamConnectRequest (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/team/ConnectAgentSteps.test.tsx"]
    n2["frontend/src/services/agentService.ts"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/ConnectAgentSteps.test.md"
    click n2 "../modules/agentService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `additional_pm`, `existing_actor_id`, `expected_topology_revision`, `member`, `team_display_name`, `topology_key` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ConnectAgentSteps.test` | import | [ConnectAgentSteps.test](../modules/ConnectAgentSteps.test.md) | — |
| `agentService` | import | [agentService](../modules/agentService.md) | — |
