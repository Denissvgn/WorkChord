# manifest Module

**Path:** `frontend/src/features/agentTeamSetup/manifest.ts`

## Description

_Auto-generated from `frontend/src/features/agentTeamSetup/manifest.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/agent` | `AgentTeamMaster` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ManifestDraftError`, `assertAgentTeamMasterSecretFree`, `parseAgentTeamMasterEditor` |
| Constants | `SECRET_FIELDS`, `SECRET_VALUE_PATTERNS` |
| Module calls | `SECRET_FIELDS = Set` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n1["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n2["frontend/src/components/team/TeamManifestForm.tsx"]
    n3["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n4["frontend/src/features/agentTeamSetup/manifest.ts"]
    n5["frontend/src/features/agentTeamSetup/masters.test.ts"]
    n6["frontend/src/features/agentTeamSetup/requestFailure.ts"]
    n7["frontend/src/types/agent.ts"]
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n6
    n0 --> n7
    n1 --> n0
    n1 --> n3
    n1 --> n4
    n1 --> n6
    n1 --> n7
    n2 --> n3
    n2 --> n4
    n2 --> n7
    n3 --> n4
    n3 --> n7
    n4 --> n7
    n5 --> n4
    n5 --> n7
    n6 --> n3
    n6 --> n4
    click n0 "../modules/AgentManifestWorkflow.md"
    click n1 "../modules/ConnectAgentSteps.md"
    click n2 "../modules/TeamManifestForm.md"
    click n3 "../modules/connectAgent.md"
    click n4 "../modules/agentTeamSetup_manifest.md"
    click n5 "../modules/agentTeamSetup_masters.test.md"
    click n6 "../modules/requestFailure.md"
    click n7 "../modules/types_agent.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) |
| Inbound | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) |
| Inbound | [TeamManifestForm](../modules/TeamManifestForm.md) |
| Inbound | [connectAgent](../modules/connectAgent.md) |
| Inbound | [agentTeamSetup_masters.test](../modules/agentTeamSetup_masters.test.md) |
| Inbound | [requestFailure](../modules/requestFailure.md) |
| Outbound | [types_agent](../modules/types_agent.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ManifestDraftError](../entities/ManifestDraftError.md) | 33 | `Error` | A draft the page refuses before it asks the server. `rule` names the sentence the page shows for it. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `assertAgentTeamMasterSecretFree` | `(value: unknown, path = '$') -> void` | — | — |
| `parseAgentTeamMasterEditor` | `(text: string) -> AgentTeamMaster` | — | — |
