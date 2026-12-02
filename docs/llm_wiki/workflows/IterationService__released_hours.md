# IterationService__released_hours

**Entry point:** `iteration_service.IterationService._released_hours`
**Modules involved:** [capacity_adjustments](../modules/capacity_adjustments.md), [capacity_service](../modules/capacity_service.md), [iteration_service](../modules/iteration_service.md), [team_service](../modules/team_service.md)

> Booked person-hours on released dates, after absences and dated adjustments.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `capacity_service.CapacityService`
2. `team_service.TeamService.get_by_iteration`
3. `team_service.TeamService`
4. `capacity_adjustments.load_dated_availability`
5. `capacity_service.CapacityService.coverage_for`
6. `capacity_service.CapacityService.absence_ranges`

## Touches

- [capacity_adjustments](../modules/capacity_adjustments.md)
- [capacity_service](../modules/capacity_service.md)
- [iteration_service](../modules/iteration_service.md)
- [team_service](../modules/team_service.md)

## Behavior

This workflow starts at `iteration_service.IterationService._released_hours`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
