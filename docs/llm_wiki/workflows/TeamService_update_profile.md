# TeamService_update_profile

**Entry point:** `team_service.TeamService.update_profile`
**Modules involved:** [commands](../modules/commands.md), [profile_merge_service](../modules/profile_merge_service.md), [services_operating_teams](../modules/services_operating_teams.md), [team_service](../modules/team_service.md)

> Update profile metadata, optionally deferring the commit.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `profile_merge_service.refuse_merged_profile`
2. `services_operating_teams.profile_referenced`
3. `commands.PlanningConflict`
4. `commands.commit_or_flush`

## Touches

- [commands](../modules/commands.md)
- [profile_merge_service](../modules/profile_merge_service.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [team_service](../modules/team_service.md)

## Behavior

This workflow starts at `team_service.TeamService.update_profile`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
