# AgentTeamMaster

**Location:** `frontend/src/types/agent.ts:1023`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentTeamMaster` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `schema_version` | `'agent-team-master-v1' \| 'agent-team-master-v2'` | Yes | — | — |
| `topology_key` | `string` | Yes | — | — |
| `server_url` | `string` | Yes | — | — |
| `credential_sink_ref` | `string` | Yes | — | — |
| `required_server_features` | `string[]` | Yes | — | — |
| `controller` | `AgentTeamMemberSpec` | Yes | — | — |
| `additional_pms` | `AgentTeamMemberSpec[]` | No | — | — |
| `workers` | `AgentTeamMemberSpec[]` | Yes | — | — |
| `verifiers` | `AgentTeamMemberSpec[]` | Yes | — | — |
| `readiness_policy` | <pre><code>&#123;&#10;        minimum&#95;execution&#95;workers&#58; number&#59;&#10;        require&#95;independent&#95;verifier&#95;when&#95;assessed&#58; boolean&#59;&#10;        maximum&#95;runtime&#95;staleness&#95;seconds&#58; number&#59;&#10;    &#125;</code></pre> | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamMaster (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n2["frontend/src/components/team/ConnectAgentSteps.test.tsx"]
    n3["frontend/src/components/team/ConnectionSteps.test.tsx"]
    n4["ConnectionSteps (frontend/src/components/team/ConnectionSteps.tsx)"]
    n5["TeamManifestForm (frontend/src/components/team/TeamManifestForm.tsx)"]
    n6["frontend/src/components/team/TeamProfileManager.test.tsx"]
    n7["frontend/src/features/agentTeamSetup/connectAgent.test.ts"]
    n8["buildConnectedMember (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n9["buildRecoveryManifest (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n10["currentPM (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n11["hasPendingPM (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n12["hasPM (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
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
    click n1 "../modules/AgentManifestWorkflow.md"
    click n2 "../modules/ConnectAgentSteps.test.md"
    click n3 "../modules/ConnectionSteps.test.md"
    click n4 "../modules/ConnectionSteps.md"
    click n5 "../modules/TeamManifestForm.md"
    click n6 "../modules/TeamProfileManager.test.md"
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
| [types_agent](../modules/types_agent.md) | 0 | `additional_pms`, `controller`, `credential_sink_ref`, `readiness_policy`, `required_server_features`, `schema_version`, `server_url`, `topology_key`, `verifiers`, `workers` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AgentManifestWorkflow` | import | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) | — |
| `ConnectAgentSteps.test` | import | [ConnectAgentSteps.test](../modules/ConnectAgentSteps.test.md) | — |
| `ConnectionSteps.test` | import | [ConnectionSteps.test](../modules/ConnectionSteps.test.md) | — |
| `ConnectionSteps` | type_reference | [ConnectionSteps](../modules/ConnectionSteps.md) | — |
| `TeamManifestForm` | type_reference | [TeamManifestForm](../modules/TeamManifestForm.md) | — |
| `TeamProfileManager.test` | import | [TeamProfileManager.test](../modules/TeamProfileManager.test.md) | — |
| `connectAgent.test` | import | [connectAgent.test](../modules/connectAgent.test.md) | — |
| `buildConnectedMember` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `buildRecoveryManifest` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `currentPM` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `hasPendingPM` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `hasPM` | type_reference | [connectAgent](../modules/connectAgent.md) | — |

> References: showing 12 of 21 logical references; 9 omitted by the 12-row generated summary limit.
