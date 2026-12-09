# AgentTeamMemberSpec

**Location:** `frontend/src/types/agent.ts:887`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentTeamMemberSpec` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `actor_key` | `string` | Yes | — | — |
| `actor_name` | `string` | Yes | — | — |
| `display_name` | `string` | Yes | — | — |
| `role` | `AgentTeamRole` | Yes | — | — |
| `scope_preset` | `'pm-v1' \| 'worker-v1' \| 'verifier-v1'` | Yes | — | — |
| `profile_key` | `string` | Yes | — | — |
| `skill_package` | `AgentTeamSkillPackage` | Yes | — | — |
| `assignment_modes` | `string[]` | Yes | — | — |
| `model_binding_keys` | `string[]` | Yes | — | — |
| `default_model_binding_key` | `string` | Yes | — | — |
| `runtime_ref` | `string` | Yes | — | — |
| `credential_ref` | `string` | Yes | — | — |
| `declared_tool_tags` | `Record<string, string[]>` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamMemberSpec (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/team/ConnectAgentSteps.test.tsx"]
    n2["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n3["frontend/src/components/team/ConnectionSteps.test.tsx"]
    n4["ConnectionSteps (frontend/src/components/team/ConnectionSteps.tsx)"]
    n5["frontend/src/components/team/TeamProfileManager.test.tsx"]
    n6["frontend/src/components/team/TeamProfileManager.tsx"]
    n7["frontend/src/features/agentTeamSetup/connectAgent.test.ts"]
    n8["buildConnectedMember (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n9["buildRecoveryManifest (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n10["credentialFilename (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n11["handoffModels (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n12["runtimeOfMember (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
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
    click n1 "../modules/ConnectAgentSteps.test.md"
    click n2 "../modules/ConnectAgentSteps.md"
    click n3 "../modules/ConnectionSteps.test.md"
    click n4 "../modules/ConnectionSteps.md"
    click n5 "../modules/TeamProfileManager.test.md"
    click n6 "../modules/TeamProfileManager.md"
    click n7 "../modules/connectAgent.test.md"
    click n8 "../modules/connectAgent.md"
    click n9 "../modules/connectAgent.md"
    click n10 "../modules/connectAgent.md"
    click n11 "../modules/connectAgent.md"
    click n12 "../modules/connectAgent.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `actor_key`, `actor_name`, `assignment_modes`, `credential_ref`, `declared_tool_tags`, `default_model_binding_key`, `display_name`, `model_binding_keys`, `profile_key`, `role`, `runtime_ref`, `scope_preset` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ConnectAgentSteps.test` | import | [ConnectAgentSteps.test](../modules/ConnectAgentSteps.test.md) | — |
| `ConnectAgentSteps` | import | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) | — |
| `ConnectionSteps.test` | import | [ConnectionSteps.test](../modules/ConnectionSteps.test.md) | — |
| `ConnectionSteps` | type_reference | [ConnectionSteps](../modules/ConnectionSteps.md) | — |
| `TeamProfileManager.test` | import | [TeamProfileManager.test](../modules/TeamProfileManager.test.md) | — |
| `TeamProfileManager` | import | [TeamProfileManager](../modules/TeamProfileManager.md) | — |
| `connectAgent.test` | import | [connectAgent.test](../modules/connectAgent.test.md) | — |
| `buildConnectedMember` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `buildRecoveryManifest` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `credentialFilename` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `handoffModels` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `runtimeOfMember` | type_reference | [connectAgent](../modules/connectAgent.md) | — |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.
