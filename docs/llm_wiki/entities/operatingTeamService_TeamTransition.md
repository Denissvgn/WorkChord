# TeamTransition

**Location:** `frontend/src/services/operatingTeamService.ts:49`
**Kind:** Interface
**Bases:** `Record<ReviewGroup, number[]>`
**Module:** [operatingTeamService](../modules/operatingTeamService.md)

## Description

_Auto-generated from `TeamTransition` in `frontend/src/services/operatingTeamService.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `required` | `boolean` | Yes | — | — |
| `truncated` | `boolean` | Yes | — | — |
| `records` | `Partial<Record<ReviewGroup, TeamReviewRecord[]>>` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamTransition (frontend/src/services/operatingTeamService.ts)"]
    n1["Record#60;ReviewGroup, number[]#62;"]
    n2["frontend/src/components/team/OperatingTeams.test.tsx"]
    n3["TeamReview (frontend/src/components/team/TeamReview.tsx)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/operatingTeamService.md"
    click n2 "../modules/OperatingTeams.test.md"
    click n3 "../modules/TeamReview.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [operatingTeamService](../modules/operatingTeamService.md) | 0 | `records`, `required`, `truncated` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Record<ReviewGroup, number[]>` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `OperatingTeams.test` | import | [OperatingTeams.test](../modules/OperatingTeams.test.md) | — |
| `TeamReview` | type_reference | [TeamReview](../modules/TeamReview.md) | — |
