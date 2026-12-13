# TeamService_create

**Entry point:** `team_service.TeamService.create`
**Modules involved:** [commands](../modules/commands.md), [services_operating_teams](../modules/services_operating_teams.md), [team_member](../modules/team_member.md), [team_service](../modules/team_service.md)

> Create a team member, optionally leaving commit ownership to the caller.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `services_operating_teams.require_capacity_profile`
2. `team_member.TeamMember`
3. `commands.commit_or_flush`

## Touches

- [commands](../modules/commands.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [team_member](../modules/team_member.md)
- [team_service](../modules/team_service.md)

## Behavior

This workflow starts at `team_service.TeamService.create`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
