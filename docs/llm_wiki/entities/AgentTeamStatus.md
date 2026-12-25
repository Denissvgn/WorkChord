# AgentTeamStatus

**Location:** `frontend/src/types/agent.ts:1336`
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
    n5["indexTeamStatuses (frontend/src/components/team/directoryModel.ts)"]
    n6["frontend/src/components/team/IdentityChangeRemedy.test.tsx"]
    n7["PMProjectOwnership (frontend/src/components/team/PMProjectOwnership.tsx)"]
    n8["TeamManifestForm (frontend/src/components/team/TeamManifestForm.tsx)"]
    n9["frontend/src/components/team/TeamProfileManager.test.tsx"]
    n10["frontend/src/features/agentTeamSetup/connectAgent.test.ts"]
    n11["buildConnectedMember (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n12["currentPM (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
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
    click n5 "../modules/directoryModel.md"
    click n6 "../modules/IdentityChangeRemedy.test.md"
    click n7 "../modules/PMProjectOwnership.md"
    click n8 "../modules/TeamManifestForm.md"
    click n9 "../modules/TeamProfileManager.test.md"
    click n10 "../modules/connectAgent.test.md"
    click n11 "../modules/connectAgent.md"
    click n12 "../modules/connectAgent.md"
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
| `indexTeamStatuses` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
| `IdentityChangeRemedy.test` | import | [IdentityChangeRemedy.test](../modules/IdentityChangeRemedy.test.md) | — |
| `PMProjectOwnership` | type_reference | [PMProjectOwnership](../modules/PMProjectOwnership.md) | — |
| `TeamManifestForm` | type_reference | [TeamManifestForm](../modules/TeamManifestForm.md) | — |
| `TeamProfileManager.test` | import | [TeamProfileManager.test](../modules/TeamProfileManager.test.md) | — |
| `connectAgent.test` | import | [connectAgent.test](../modules/connectAgent.test.md) | — |
| `buildConnectedMember` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `currentPM` | type_reference | [connectAgent](../modules/connectAgent.md) | — |

> References: showing 12 of 22 logical references; 10 omitted by the 12-row generated summary limit.
