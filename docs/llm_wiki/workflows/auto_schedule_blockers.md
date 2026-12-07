# auto_schedule_blockers

**Entry point:** `task_status_service.auto_schedule_blockers`
**Modules involved:** [capacity_service](../modules/capacity_service.md), [iteration_service](../modules/iteration_service.md), [quota_planning](../modules/quota_planning.md), [task_status_service](../modules/task_status_service.md), [team_service](../modules/team_service.md)

> Return why Auto-Schedule would currently be refused for an iteration, or nothing when it can run.

Explaining a refusal never replaces it with another error: when the capacity projection itself is refused
(hidden or missing profile, changed planning input) the blockers are unknown and the plain refusal stands.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_service.IterationService.get_by_id`
2. `iteration_service.IterationService`
3. `team_service.TeamService.get_by_iteration`
4. `team_service.TeamService`
5. `capacity_service.CapacityService.schedule_issues`
6. `capacity_service.CapacityService`
7. `quota_planning.blocking`

## Touches

- [capacity_service](../modules/capacity_service.md)
- [iteration_service](../modules/iteration_service.md)
- [quota_planning](../modules/quota_planning.md)
- [task_status_service](../modules/task_status_service.md)
- [team_service](../modules/team_service.md)

## Behavior

This workflow starts at `task_status_service.auto_schedule_blockers`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
