# teamQueries Module

**Path:** `frontend/src/features/agentTeamSetup/teamQueries.ts`

## Description

_Auto-generated from `frontend/src/features/agentTeamSetup/teamQueries.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../types/agent` | `AgentTeamSetupTarget` | Declaration | erased |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TEAM_TARGETS_KEY`, `teamLabel`, `teamStartingPointsKey`, `teamStatusKey`, `useTeamTargets` |
| Constants | `TEAM_TARGETS_KEY` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n1["frontend/src/components/team/AgentTeams.tsx"]
    n2["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n3["frontend/src/components/team/IdentityChangeRemedy.tsx"]
    n4["frontend/src/components/team/TeamConnect.tsx"]
    n5["frontend/src/components/team/TeamProfileManager.tsx"]
    n6["frontend/src/features/agentTeamSetup/teamQueries.ts"]
    n7["frontend/src/features/agentTeamSetup/useWaitingAgents.ts"]
    n8["frontend/src/services/agentService.ts"]
    n9["frontend/src/types/agent.ts"]
    n0 --> n6
    n0 --> n8
    n0 --> n9
    n1 --> n0
    n1 --> n6
    n1 --> n8
    n1 --> n9
    n2 --> n0
    n2 --> n6
    n2 --> n8
    n2 --> n9
    n3 --> n6
    n3 --> n8
    n4 --> n2
    n4 --> n6
    n4 --> n9
    n5 --> n3
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n6 --> n8
    n6 --> n9
    n7 --> n6
    n7 --> n8
    n8 --> n9
    click n0 "../modules/AgentManifestWorkflow.md"
    click n1 "../modules/AgentTeams.md"
    click n2 "../modules/ConnectAgentSteps.md"
    click n3 "../modules/IdentityChangeRemedy.md"
    click n4 "../modules/TeamConnect.md"
    click n5 "../modules/TeamProfileManager.md"
    click n6 "../modules/teamQueries.md"
    click n7 "../modules/useWaitingAgents.md"
    click n8 "../modules/agentService.md"
    click n9 "../modules/types_agent.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) |
| Inbound | [AgentTeams](../modules/AgentTeams.md) |
| Inbound | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) |
| Inbound | [IdentityChangeRemedy](../modules/IdentityChangeRemedy.md) |
| Inbound | [TeamConnect](../modules/TeamConnect.md) |
| Inbound | [TeamProfileManager](../modules/TeamProfileManager.md) |
| Inbound | [useWaitingAgents](../modules/useWaitingAgents.md) |
| Outbound | [agentService](../modules/agentService.md) |
| Outbound | [types_agent](../modules/types_agent.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useTeamTargets` | `(enabled: boolean)` | — | — |
| `teamLabel` | `(team: AgentTeamSetupTarget, targets: AgentTeamSetupTarget[]) -> string` | — | — |
| `teamStatusKey` | `(teamKey?: string)` | — | — |
| `teamStartingPointsKey` | `(teamKey?: string)` | — | — |
