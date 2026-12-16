# OperatingTeam

**Location:** `frontend/src/services/operatingTeamService.ts:26`
**Kind:** Interface
**Bases:** —
**Module:** [operatingTeamService](../modules/operatingTeamService.md)

## Description

_Auto-generated from `OperatingTeam` in `frontend/src/services/operatingTeamService.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `name` | `string` | Yes | — | — |
| `version` | `number` | Yes | — | — |
| `archived` | `boolean` | Yes | — | — |
| `members` | `ActorRef[]` | Yes | — | — |
| `roster_complete` | `boolean` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OperatingTeam (frontend/src/services/operatingTeamService.ts)"]
    n1["frontend/src/components/team/OperatingTeams.tsx"]
    n2["frontend/src/features/firstRun/GetStartedFlow.test.tsx"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/operatingTeamService.md"
    click n1 "../modules/OperatingTeams.md"
    click n2 "../modules/GetStartedFlow.test.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [operatingTeamService](../modules/operatingTeamService.md) | 0 | `archived`, `id`, `members`, `name`, `roster_complete`, `version` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `OperatingTeams` | import | [OperatingTeams](../modules/OperatingTeams.md) | — |
| `GetStartedFlow.test` | import | [GetStartedFlow.test](../modules/GetStartedFlow.test.md) | — |
