# CapacityAdjustment

**Location:** `frontend/src/types/team.ts:177`
**Kind:** Interface
**Bases:** —
**Module:** [types_team](../modules/types_team.md)

## Description

A dated replacement of a capacity row's availability percentage.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number \| null` | Yes | — | — |
| `team_member_id` | `number` | Yes | — | — |
| `start_date` | `string` | Yes | — | — |
| `end_date` | `string` | Yes | — | — |
| `availability_percent` | `number` | Yes | — | — |
| `base_availability_percent` | `number` | Yes | — | — |
| `reason` | `string` | Yes | — | — |
| `active` | `boolean` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CapacityAdjustment (frontend/src/types/team.ts)"]
    n1["frontend/src/components/capacity/TeamList.test.tsx"]
    n1 --> n0
    click n0 "../modules/types_team.md"
    click n1 "../modules/TeamList.test.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_team](../modules/types_team.md) | 0 | `active`, `availability_percent`, `base_availability_percent`, `end_date`, `id`, `reason`, `start_date`, `team_member_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TeamList.test` | import | [TeamList.test](../modules/TeamList.test.md) | — |
