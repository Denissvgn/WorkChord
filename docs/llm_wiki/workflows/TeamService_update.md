# TeamService_update

**Entry point:** `team_service.TeamService.update`
**Modules involved:** [commands](../modules/commands.md), [not_found](../modules/not_found.md), [profile_merge_service](../modules/profile_merge_service.md), [services_operating_teams](../modules/services_operating_teams.md), [team_service](../modules/team_service.md)

> Update a team member, optionally leaving commit ownership to the caller.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `services_operating_teams.require_capacity_profile`
2. `services_operating_teams.teams_required`
3. `not_found.NotFoundError`
4. `profile_merge_service.refuse_merged_profile`
5. `commands.commit_or_flush`

## Touches

- [commands](../modules/commands.md)
- [not_found](../modules/not_found.md)
- [profile_merge_service](../modules/profile_merge_service.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [team_service](../modules/team_service.md)

## Behavior

This workflow starts at `team_service.TeamService.update`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
