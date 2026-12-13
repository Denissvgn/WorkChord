# TeamService_delete_profile

**Entry point:** `team_service.TeamService.delete_profile`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [services_operating_teams](../modules/services_operating_teams.md), [team_service](../modules/team_service.md)

> Delete a reusable profile and detach linked team members.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `services_operating_teams.profile_referenced`
3. `commands.PlanningConflict`
4. `commands.PlanningConflict`
5. `commands.PlanningConflict`
6. `commands.commit_or_flush`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [team_service](../modules/team_service.md)

## Behavior

This workflow starts at `team_service.TeamService.delete_profile`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
