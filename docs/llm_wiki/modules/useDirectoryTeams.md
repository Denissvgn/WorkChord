# useDirectoryTeams Module

**Path:** `frontend/src/components/team/useDirectoryTeams.ts`

## Description

_Auto-generated from `frontend/src/components/team/useDirectoryTeams.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/teamQueries` | `teamLabel`, `teamStatusOptions`, `useTeamTargets` | — | compiler-dependent |
| `./directoryModel` | `indexTeamStatuses` | — | compiler-dependent |
| `@tanstack/react-query` | `useQueries` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `useDirectoryTeams` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/tasks/useWaitingWork.ts"]
    n1["frontend/src/components/team/directoryModel.ts"]
    n2["frontend/src/components/team/TeamDirectory.tsx"]
    n3["frontend/src/components/team/useDirectoryTeams.ts"]
    n4["frontend/src/features/agentTeamSetup/teamQueries.ts"]
    n0 --> n3
    n0 --> n4
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n3 --> n1
    n3 --> n4
    click n0 "../modules/useWaitingWork.md"
    click n1 "../modules/directoryModel.md"
    click n2 "../modules/TeamDirectory.md"
    click n3 "../modules/useDirectoryTeams.md"
    click n4 "../modules/teamQueries.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [useWaitingWork](../modules/useWaitingWork.md) |
| Inbound | [TeamDirectory](../modules/TeamDirectory.md) |
| Outbound | [directoryModel](../modules/directoryModel.md) |
| Outbound | [teamQueries](../modules/teamQueries.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useDirectoryTeams` | `(enabled: boolean, canList: boolean, interval: number)` | — | The directory reads status only. The member drawer loads the setup manifest on demand. |
