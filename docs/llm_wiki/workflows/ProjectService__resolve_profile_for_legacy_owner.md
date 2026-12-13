# ProjectService__resolve_profile_for_legacy_owner

**Entry point:** `project_service.ProjectService._resolve_profile_for_legacy_owner`
**Modules involved:** [profile_merge_service](../modules/profile_merge_service.md), [project_service](../modules/project_service.md), [services_operating_teams](../modules/services_operating_teams.md), [team_member](../modules/team_member.md)

> Return or create the global profile for a legacy team-member owner.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `profile_merge_service.refuse_merged_profile`
2. `services_operating_teams.teams_required`
3. `team_member.TeamMemberProfile`

## Touches

- [profile_merge_service](../modules/profile_merge_service.md)
- [project_service](../modules/project_service.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [team_member](../modules/team_member.md)

## Behavior

This workflow starts at `project_service.ProjectService._resolve_profile_for_legacy_owner`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
