# AgentTeamMemberStatus

**Location:** `frontend/src/types/agent.ts:1241`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentTeamMemberStatus` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `actor_key` | `string` | Yes | — | — |
| `actor_id` | `number \| null` | Yes | — | — |
| `actor_name` | `string` | Yes | — | — |
| `display_name` | `string` | Yes | — | — |
| `role` | `AgentTeamRole` | Yes | — | — |
| `desired` | `boolean` | Yes | — | — |
| `configured` | `boolean` | Yes | — | — |
| `lifecycle_state` | `AgentTeamLifecycle` | Yes | — | — |
| `enabled` | `boolean` | Yes | — | — |
| `directory_archived` | `boolean` | No | — | — |
| `profile_key` | `string` | Yes | — | — |
| `profile_revision` | `string \| null` | Yes | — | — |
| `binding_revisions` | `Record<string, number>` | Yes | — | — |
| `skill_package` | `AgentTeamSkillPackage` | Yes | — | — |
| `package_acknowledged` | `boolean` | Yes | — | — |
| `acknowledgement_state` | `'missing' \| 'current' \| 'stale'` | No | — | — |
| `runtime_identity` | `AgentTeamRuntimeIdentityStatus` | No | — | — |
| `model_attestation` | `'not_independently_attested'` | No | — | — |
| `credential_delivery_state` | `'pending' \| 'delivered' \| 'uncertain' \| 'not_required'` | Yes | — | — |
| `connection_state` | `'unobserved' \| 'observed' \| 'stale'` | Yes | — | — |
| `last_seen_at` | `string \| null` | Yes | — | — |
| `queued_assignments` | `number \| null` | Yes | — | — |
| `accepted_assignments` | `number \| null` | Yes | — | — |
| `running_runs` | `number \| null` | Yes | — | — |
| `runtime_ready` | `boolean` | Yes | — | — |
| `availability` | `'availability_unknown'` | Yes | — | — |
| `blocker_codes` | `string[]` | Yes | — | — |
| `handoff` | `AgentTeamRuntimeHandoff \| null` | Yes | — | — |
| `declared_tool_tags` | `Record<string, string[]>` | No | — | — |
| `unverified_tool_tags` | `Record<string, string[]>` | No | — | — |
| `tool_capability_next_action` | `string \| null` | No | — | — |
| `primary_pm` | `boolean` | No | — | — |
| `pm_harness_sessions_required` | `boolean` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamMemberStatus (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/tasks/WaitingWorkNotice.test.tsx"]
    n2["frontend/src/components/team/ConnectAgentSteps.test.tsx"]
    n3["frontend/src/components/team/ConnectionSteps.test.tsx"]
    n4["ConnectionSteps (frontend/src/components/team/ConnectionSteps.tsx)"]
    n5["frontend/src/components/team/directoryModel.test.ts"]
    n6["frontend/src/components/team/directoryModel.ts"]
    n7["frontend/src/components/team/IdentityChangeRemedy.test.tsx"]
    n8["frontend/src/components/team/TeamProfileManager.test.tsx"]
    n9["frontend/src/features/agentTeamSetup/connectAgent.test.ts"]
    n10["buildConnectedMember (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n11["handoffModels (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n12["isConnected (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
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
    click n1 "../modules/WaitingWorkNotice.test.md"
    click n2 "../modules/ConnectAgentSteps.test.md"
    click n3 "../modules/ConnectionSteps.test.md"
    click n4 "../modules/ConnectionSteps.md"
    click n5 "../modules/directoryModel.test.md"
    click n6 "../modules/directoryModel.md"
    click n7 "../modules/IdentityChangeRemedy.test.md"
    click n8 "../modules/TeamProfileManager.test.md"
    click n9 "../modules/connectAgent.test.md"
    click n10 "../modules/connectAgent.md"
    click n11 "../modules/connectAgent.md"
    click n12 "../modules/connectAgent.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `accepted_assignments`, `acknowledgement_state`, `actor_id`, `actor_key`, `actor_name`, `availability`, `binding_revisions`, `blocker_codes`, `configured`, `connection_state`, `credential_delivery_state`, `declared_tool_tags` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `WaitingWorkNotice.test` | import | [WaitingWorkNotice.test](../modules/WaitingWorkNotice.test.md) | — |
| `ConnectAgentSteps.test` | import | [ConnectAgentSteps.test](../modules/ConnectAgentSteps.test.md) | — |
| `ConnectionSteps.test` | import | [ConnectionSteps.test](../modules/ConnectionSteps.test.md) | — |
| `ConnectionSteps` | type_reference | [ConnectionSteps](../modules/ConnectionSteps.md) | — |
| `directoryModel.test` | import | [directoryModel.test](../modules/directoryModel.test.md) | — |
| `directoryModel` | import | [directoryModel](../modules/directoryModel.md) | — |
| `IdentityChangeRemedy.test` | import | [IdentityChangeRemedy.test](../modules/IdentityChangeRemedy.test.md) | — |
| `TeamProfileManager.test` | import | [TeamProfileManager.test](../modules/TeamProfileManager.test.md) | — |
| `connectAgent.test` | import | [connectAgent.test](../modules/connectAgent.test.md) | — |
| `buildConnectedMember` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `handoffModels` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `isConnected` | type_reference | [connectAgent](../modules/connectAgent.md) | — |

> References: showing 12 of 17 logical references; 5 omitted by the 12-row generated summary limit.
