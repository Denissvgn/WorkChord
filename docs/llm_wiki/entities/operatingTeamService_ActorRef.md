# ActorRef

**Location:** `frontend/src/services/operatingTeamService.ts:4`
**Kind:** Interface
**Bases:** —
**Module:** [operatingTeamService](../modules/operatingTeamService.md)

## Description

_Auto-generated from `ActorRef` in `frontend/src/services/operatingTeamService.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `kind` | `'person' \| 'agent'` | Yes | — | — |
| `id` | `number` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ActorRef (frontend/src/services/operatingTeamService.ts)"]
    n1["DirectoryActor (frontend/src/services/operatingTeamService.ts)"]
    n2["frontend/src/components/team/OperatingTeams.tsx"]
    n3["actorRefKey (frontend/src/services/operatingTeamService.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/operatingTeamService.md"
    click n1 "../modules/operatingTeamService.md"
    click n2 "../modules/OperatingTeams.md"
    click n3 "../modules/operatingTeamService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [operatingTeamService](../modules/operatingTeamService.md) | 0 | `id`, `kind` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Subclass | `DirectoryActor` | [operatingTeamService](../modules/operatingTeamService.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `OperatingTeams` | import | [OperatingTeams](../modules/OperatingTeams.md) | — |
| `actorRefKey` | type_reference | [operatingTeamService](../modules/operatingTeamService.md) | — |
