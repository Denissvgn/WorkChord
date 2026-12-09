# merge_team_member_profile

**Entry point:** `team.merge_team_member_profile`
**Modules involved:** [not_found](../modules/not_found.md), [profile_merge_service](../modules/profile_merge_service.md), [routers_team](../modules/routers_team.md), [schemas_team](../modules/schemas_team.md), [team_service](../modules/team_service.md)

> Operator-only: merge the source profile into this one, as previewed; the source stays as a tombstone.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `profile_merge_service.ProfileMergeService`
2. `not_found.is_plain_lookup_error`
3. `team_service.TeamService.get_profile`
4. `team_service.TeamService`
5. `schemas_team.TeamMemberProfileMergeResult`

## Touches

- [not_found](../modules/not_found.md)
- [profile_merge_service](../modules/profile_merge_service.md)
- [routers_team](../modules/routers_team.md)
- [schemas_team](../modules/schemas_team.md)
- [team_service](../modules/team_service.md)

## Behavior

This workflow starts at `team.merge_team_member_profile`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
