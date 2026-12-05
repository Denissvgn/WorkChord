# AgentTeamStatus

**Location:** `frontend/src/types/agent.ts:972`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentTeamStatus` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `schema_version` | `'agent-team-status-v1'` | Yes | — | — |
| `topology_key` | `string \| null` | Yes | — | — |
| `topology_revision` | `number \| null` | Yes | — | — |
| `manifest_digest` | `string \| null` | Yes | — | — |
| `topology_state` | `'absent' \| 'configured' \| 'onboarding' \| 'runtime_ready' \| 'blocked' \| 'disabled'` | Yes | — | — |
| `runtime_ready` | `boolean` | Yes | — | — |
| `availability` | `'availability_unknown'` | Yes | — | — |
| `blocker_codes` | `string[]` | Yes | — | — |
| `steps` | `AgentTeamSetupStep[]` | Yes | — | — |
| `members` | `AgentTeamMemberStatus[]` | Yes | — | — |
| `pending_action_ids` | `string[]` | Yes | — | — |
| `can_mutate` | `boolean` | Yes | — | — |
| `caller_binding` | `'operator' \| 'bound' \| 'unbound'` | No | — | — |
| `roster_scope` | `'team' \| 'workspace' \| 'none'` | No | — | — |
| `next_action` | `string \| null` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamStatus (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/team/AgentManifestWorkflow.test.tsx"]
    n2["frontend/src/components/team/ConnectAgentSteps.test.tsx"]
    n3["frontend/src/components/team/directoryModel.test.ts"]
    n4["indexTeamStatus (frontend/src/components/team/directoryModel.ts)"]
    n5["frontend/src/components/team/TeamProfileManager.test.tsx"]
    n6["frontend/src/features/agentTeamSetup/connectAgent.test.ts"]
    n7["buildConnectedMember (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n8["hasPM (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n9["replacesPendingPM (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n10["waitingMembers (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n11["frontend/src/features/agentTeamSetup/statusScopes.test.ts"]
    n12["deriveAgentTeamStatusScopes (frontend/src/features/agentTeamSetup/statusScopes.ts)"]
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
    click n1 "../modules/AgentManifestWorkflow.test.md"
    click n2 "../modules/ConnectAgentSteps.test.md"
    click n3 "../modules/directoryModel.test.md"
    click n4 "../modules/directoryModel.md"
    click n5 "../modules/TeamProfileManager.test.md"
    click n6 "../modules/connectAgent.test.md"
    click n7 "../modules/connectAgent.md"
    click n8 "../modules/connectAgent.md"
    click n9 "../modules/connectAgent.md"
    click n10 "../modules/connectAgent.md"
    click n11 "../modules/statusScopes.test.md"
    click n12 "../modules/statusScopes.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `availability`, `blocker_codes`, `caller_binding`, `can_mutate`, `manifest_digest`, `members`, `next_action`, `pending_action_ids`, `roster_scope`, `runtime_ready`, `schema_version`, `steps` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AgentManifestWorkflow.test` | import | [AgentManifestWorkflow.test](../modules/AgentManifestWorkflow.test.md) | — |
| `ConnectAgentSteps.test` | import | [ConnectAgentSteps.test](../modules/ConnectAgentSteps.test.md) | — |
| `directoryModel.test` | import | [directoryModel.test](../modules/directoryModel.test.md) | — |
| `indexTeamStatus` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `TeamProfileManager.test` | import | [TeamProfileManager.test](../modules/TeamProfileManager.test.md) | — |
| `connectAgent.test` | import | [connectAgent.test](../modules/connectAgent.test.md) | — |
| `buildConnectedMember` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `hasPM` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `replacesPendingPM` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `waitingMembers` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `statusScopes.test` | import | [statusScopes.test](../modules/statusScopes.test.md) | — |
| `deriveAgentTeamStatusScopes` | type_reference | [statusScopes](../modules/statusScopes.md) | — |

> References: showing 12 of 14 logical references; 2 omitted by the 12-row generated summary limit.
