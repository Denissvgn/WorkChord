# operatingTeamService Module

**Path:** `frontend/src/services/operatingTeamService.ts`

## Description

_Auto-generated from `frontend/src/services/operatingTeamService.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./api` | `api` | — | compiler-dependent |
| `@tanstack/react-query` | `QueryClient` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ActorDirectory`, `ActorRef`, `DirectoryActor`, `OperatingTeam`, `ReviewGroup`, `TeamReviewRecord`, `TeamTransition`, `actorDirectoryKey`, `actorRefKey`, `operatingTeamKey`, `operatingTeamService`, `refreshTeamScope` |
| Constants | `operatingTeamKey`, `actorDirectoryKey`, `operatingTeamService` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/services/operatingTeamService.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/operatingTeamService.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (23) |
| Outbound | `frontend` (1) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

> All 24 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ActorRef](../entities/operatingTeamService_ActorRef.md) | Interface | 4 | — | — |
| [DirectoryActor](../entities/operatingTeamService_DirectoryActor.md) | Interface | 9 | `ActorRef` | — |
| [ActorDirectory](../entities/operatingTeamService_ActorDirectory.md) | Interface | 18 | — | — |
| [OperatingTeam](../entities/operatingTeamService_OperatingTeam.md) | Interface | 26 | — | — |
| [TeamReviewRecord](../entities/operatingTeamService_TeamReviewRecord.md) | Interface | 35 | — | — |
| [TeamTransition](../entities/operatingTeamService_TeamTransition.md) | Interface | 49 | `Record<ReviewGroup, number[]>` | — |
| [ReviewGroup](../entities/ReviewGroup.md) | Type alias | 47 | `'unmapped_initiatives' \| 'unmapped_projects' \| 'unlinked_agents' \| 'shared_profiles' \| 'unmapped_allocations'` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `actorRefKey` | `({ kind, id }: ActorRef)` | — | — |
| `refreshTeamScope` | *(async)* `(client: QueryClient)` | — | — |
