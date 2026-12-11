# useWaitingAgents Module

**Path:** `frontend/src/features/agentTeamSetup/useWaitingAgents.ts`

## Description

Reads the team status and, when the team can be changed, the topology, under the same query keys the Connect tab uses, so the member drawer and Connect share one set of reads. Returns the status, the manifest and the members whose handoff can be resumed. Nothing is read without the admin key, and only a refused key (401 or 403) stops the optional polling.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `./connectAgent` | `waitingMembers` | — | compiler-dependent |
| `./teamQueries` | `teamStartingPointsKey`, `teamStatusKey` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `refusedRead`, `useWaitingAgents` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/team/TeamDirectory.tsx"]
    n1["frontend/src/components/team/TeamProfileManager.tsx"]
    n2["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n3["frontend/src/features/agentTeamSetup/teamQueries.ts"]
    n4["frontend/src/features/agentTeamSetup/useWaitingAgents.ts"]
    n5["frontend/src/services/agentService.ts"]
    n0 --> n1
    n0 --> n4
    n0 --> n5
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n3 --> n5
    n4 --> n2
    n4 --> n3
    n4 --> n5
    click n0 "../modules/TeamDirectory.md"
    click n1 "../modules/TeamProfileManager.md"
    click n2 "../modules/connectAgent.md"
    click n3 "../modules/teamQueries.md"
    click n4 "../modules/useWaitingAgents.md"
    click n5 "../modules/agentService.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TeamDirectory](../modules/TeamDirectory.md) |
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
| `refusedRead` | `(error: unknown)` | — | A read refused for its credential (401 or 403), which reading again will not change. |
| `useWaitingAgents` | `(enabled: boolean, { refetchInterval, topologyKey }: { refetchInterval?: number; topologyKey?: string } = {})` | — | The team status and topology the Connect steps read, under the same query keys, so a drawer and the |
