# useWaitingAgents Module

**Path:** `frontend/src/features/agentTeamSetup/useWaitingAgents.ts`

## Description

Reads the team status and, when the team can be changed, the topology, under the same query keys the Connect tab uses, so the member drawer and Connect share one set of reads. Returns the status, the manifest and the members whose handoff can be resumed. Nothing is read without the admin key, and only a refused key (401 or 403) stops the optional polling.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `./connectAgent` | `waitingMembers` | — | compiler-dependent |
| `./teamQueries` | `teamStartingPointsKey`, `teamStatusOptions` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `useWaitingAgents` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/team/TeamProfileManager.tsx"]
    n1["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n2["frontend/src/features/agentTeamSetup/teamQueries.ts"]
    n3["frontend/src/features/agentTeamSetup/useWaitingAgents.ts"]
    n4["frontend/src/services/agentService.ts"]
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n2 --> n4
    n3 --> n1
    n3 --> n2
    n3 --> n4
    click n0 "../modules/TeamProfileManager.md"
    click n1 "../modules/connectAgent.md"
    click n2 "../modules/teamQueries.md"
    click n3 "../modules/useWaitingAgents.md"
    click n4 "../modules/agentService.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TeamProfileManager](../modules/TeamProfileManager.md) |
| Outbound | [connectAgent](../modules/connectAgent.md) |
| Outbound | [teamQueries](../modules/teamQueries.md) |
| Outbound | [agentService](../modules/agentService.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useWaitingAgents` | `(enabled: boolean, { topologyKey }: { topologyKey?: string } = {})` | — | The drawer shares status with Members and fetches the manifest only for setup. |
