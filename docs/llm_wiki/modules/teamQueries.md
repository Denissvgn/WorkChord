# teamQueries Module

**Path:** `frontend/src/features/agentTeamSetup/teamQueries.ts`

## Description

_Auto-generated from `frontend/src/features/agentTeamSetup/teamQueries.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../types/agent` | `AgentTeamSetupTarget` | Declaration | erased |
| `@tanstack/react-query` | `queryOptions`, `useQuery` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TEAM_TARGETS_KEY`, `refusedRead`, `teamLabel`, `teamStartingPointsKey`, `teamStatusKey`, `teamStatusOptions`, `useTeamTargets` |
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
    n5["frontend/src/components/team/TeamDirectory.tsx"]
    n6["frontend/src/components/team/TeamProfileManager.tsx"]
    n7["frontend/src/components/team/useDirectoryTeams.ts"]
    n8["frontend/src/features/agentTeamSetup/teamQueries.ts"]
    n9["frontend/src/features/agentTeamSetup/useWaitingAgents.ts"]
    n10["frontend/src/services/agentService.ts"]
    n11["frontend/src/types/agent.ts"]
    n0 --> n8
    n0 --> n10
    n0 --> n11
    n1 --> n0
    n1 --> n8
    n1 --> n10
    n1 --> n11
    n2 --> n0
    n2 --> n8
    n2 --> n10
    n2 --> n11
    n3 --> n8
    n3 --> n10
    n4 --> n2
    n4 --> n8
    n4 --> n11
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n5 --> n10
    n6 --> n3
    n6 --> n8
    n6 --> n9
    n6 --> n10
    n6 --> n11
    n7 --> n8
    n8 --> n10
    n8 --> n11
    n9 --> n8
    n9 --> n10
    n10 --> n11
    click n0 "../modules/AgentManifestWorkflow.md"
    click n1 "../modules/AgentTeams.md"
    click n2 "../modules/ConnectAgentSteps.md"
    click n3 "../modules/IdentityChangeRemedy.md"
    click n4 "../modules/TeamConnect.md"
    click n5 "../modules/TeamDirectory.md"
    click n6 "../modules/TeamProfileManager.md"
    click n7 "../modules/useDirectoryTeams.md"
    click n8 "../modules/teamQueries.md"
    click n9 "../modules/useWaitingAgents.md"
    click n10 "../modules/agentService.md"
    click n11 "../modules/types_agent.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) |
| Inbound | [AgentTeams](../modules/AgentTeams.md) |
| Inbound | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) |
| Inbound | [IdentityChangeRemedy](../modules/IdentityChangeRemedy.md) |
| Inbound | [TeamConnect](../modules/TeamConnect.md) |
| Inbound | [TeamDirectory](../modules/TeamDirectory.md) |
| Inbound | [TeamProfileManager](../modules/TeamProfileManager.md) |
| Inbound | [useDirectoryTeams](../modules/useDirectoryTeams.md) |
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
| `refusedRead` | `(error: unknown)` | — | — |
| `useTeamTargets` | `(enabled: boolean, refetchInterval?: number)` | — | — |
| `teamLabel` | `(team: AgentTeamSetupTarget, targets: AgentTeamSetupTarget[]) -> string` | — | — |
| `teamStatusKey` | `(teamKey?: string)` | — | — |
| `teamStartingPointsKey` | `(teamKey?: string)` | — | — |
| `teamStatusOptions` | `(key?: string, interval?: number)` | — | — |
