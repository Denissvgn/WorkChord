# require_task_actor

**Entry point:** `team_eligibility.require_task_actor`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [services_operating_teams](../modules/services_operating_teams.md), [team_eligibility](../modules/team_eligibility.md)

> Revalidate the selected identity when receiving work, never when giving it up.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `services_operating_teams.resolve_project_team`
2. `commands.PlanningConflict`
3. `commands.PlanningConflict`
4. `app_authority.internal_authority`
5. `commands.PlanningConflict`
6. `app_authority.internal_authority`
7. `commands.PlanningConflict`
8. `commands.PlanningConflict`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [team_eligibility](../modules/team_eligibility.md)

## Behavior

This workflow starts at `team_eligibility.require_task_actor`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
