# TeamService__resolve_profile_for_member

**Entry point:** `team_service.TeamService._resolve_profile_for_member`
**Modules involved:** [not_found](../modules/not_found.md), [profile_merge_service](../modules/profile_merge_service.md), [services_operating_teams](../modules/services_operating_teams.md), [sql_semantics](../modules/sql_semantics.md), [team_member](../modules/team_member.md), [team_service](../modules/team_service.md)

> Resolve explicit or inferred reusable profile for a team member.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `not_found.NotFoundError`
2. `profile_merge_service.refuse_merged_profile`
3. `services_operating_teams.teams_required`
4. `sql_semantics.portable_case_insensitive_equal`
5. `team_member.TeamMemberProfile`

## Touches

- [not_found](../modules/not_found.md)
- [profile_merge_service](../modules/profile_merge_service.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [sql_semantics](../modules/sql_semantics.md)
- [team_member](../modules/team_member.md)
- [team_service](../modules/team_service.md)

## Behavior

This workflow starts at `team_service.TeamService._resolve_profile_for_member`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
