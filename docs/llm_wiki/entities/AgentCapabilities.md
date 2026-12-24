# AgentCapabilities

**Location:** `frontend/src/types/agent.ts:148`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentCapabilities` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `readiness_semantics` | `Record<string, string>` | No | — | — |
| `server_version` | `string` | Yes | — | — |
| `api_contract` | `string` | Yes | — | — |
| `actor` | `AgentActor` | Yes | — | — |
| `scopes` | `string[]` | Yes | — | — |
| `lease_limits` | `Record<string, number>` | Yes | — | — |
| `features` | `string[]` | Yes | — | — |
| `model_aware_routing` | `ModelAwareRoutingStatus` | Yes | — | — |
| `recommended_skills` | `Record<string, string>` | Yes | — | — |
| `lifecycle_actions` | `string[]` | Yes | — | — |
| `skill_catalog_version` | `string \| null` | Yes | — | — |
| `skill_catalog_url` | `string \| null` | Yes | — | — |
| `skill_discovery_url` | `string \| null` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentCapabilities (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/agent/TaskRoutingPanel.test.tsx"]
    n2["frontend/src/components/agent/useReviewerFeasibility.ts"]
    n3["frontend/src/components/settings/AgentAccessPanel.test.tsx"]
    n4["frontend/src/components/team/AgentModelAdministration.test.tsx"]
    n5["frontend/src/services/agentService.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/TaskRoutingPanel.test.md"
    click n2 "../modules/useReviewerFeasibility.md"
    click n3 "../modules/AgentAccessPanel.test.md"
    click n4 "../modules/AgentModelAdministration.test.md"
    click n5 "../modules/agentService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `actor`, `api_contract`, `features`, `lease_limits`, `lifecycle_actions`, `model_aware_routing`, `readiness_semantics`, `recommended_skills`, `scopes`, `server_version`, `skill_catalog_url`, `skill_catalog_version` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskRoutingPanel.test` | import | [TaskRoutingPanel.test](../modules/TaskRoutingPanel.test.md) | — |
| `useReviewerFeasibility` | import | [useReviewerFeasibility](../modules/useReviewerFeasibility.md) | — |
| `AgentAccessPanel.test` | import | [AgentAccessPanel.test](../modules/AgentAccessPanel.test.md) | — |
| `AgentModelAdministration.test` | import | [AgentModelAdministration.test](../modules/AgentModelAdministration.test.md) | — |
| `agentService` | import | [agentService](../modules/agentService.md) | — |
