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
    n0["frontend"]
    n1["frontend/src/features/agentTeamSetup/teamQueries.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/teamQueries.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (10) |
| Outbound | `frontend` (2) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `refusedRead` | `(error: unknown)` | — | — |
| `useTeamTargets` | `(enabled: boolean, refetchInterval?: number)` | — | — |
| `teamLabel` | `(team: AgentTeamSetupTarget, targets: AgentTeamSetupTarget[]) -> string` | — | — |
| `teamStatusKey` | `(teamKey?: string)` | — | — |
| `teamStartingPointsKey` | `(teamKey?: string)` | — | — |
| `teamStatusOptions` | `(key?: string, interval?: number)` | — | — |
