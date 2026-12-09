# IterationService__released_hours

**Entry point:** `iteration_service.IterationService._released_hours`
**Modules involved:** [capacity_adjustments](../modules/capacity_adjustments.md), [capacity_service](../modules/capacity_service.md), [iteration_service](../modules/iteration_service.md), [schemas_iteration](../modules/schemas_iteration.md), [team_service](../modules/team_service.md)

> Booked person-hours on released dates, after absences and dated adjustments, in total and per row.

The released dates run from the closing date (or the start, if later) to the planned end date.
Each row contributes its calendar hours on those dates times its effective percentage on each
date: a row at 0%, or with a dated adjustment to 0% on those dates, releases nothing. A close
after the planned end date releases 0.0. A row whose calendar misses a year on those dates has
unknown hours (None), and then the total is unknown too. The total is the sum of the rounded
row values, so the rows add up to it.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `team_service.TeamService.get_by_iteration`
2. `team_service.TeamService`
3. `schemas_iteration.ReleasedHoursRow`
4. `capacity_service.CapacityService`
5. `capacity_adjustments.load_dated_availability`
6. `capacity_service.CapacityService.coverage_for`
7. `capacity_service.CapacityService.absence_ranges`
8. `schemas_iteration.ReleasedHoursRow`

## Touches

- [capacity_adjustments](../modules/capacity_adjustments.md)
- [capacity_service](../modules/capacity_service.md)
- [iteration_service](../modules/iteration_service.md)
- [schemas_iteration](../modules/schemas_iteration.md)
- [team_service](../modules/team_service.md)

## Behavior

This workflow starts at `iteration_service.IterationService._released_hours`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
