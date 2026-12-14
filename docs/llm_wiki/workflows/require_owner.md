# require_owner

**Entry point:** `task_domain_service.require_owner`
**Modules involved:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [profile_merge_service](../modules/profile_merge_service.md), [services_operating_teams](../modules/services_operating_teams.md), [task_domain_service](../modules/task_domain_service.md)

> Validate human ownership independently of capacity IDs and agent assignment.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.require_project`
2. `services_operating_teams.resolve_project_team`
3. `app_authority.internal_authority`
4. `profile_merge_service.refuse_merged_profile`
5. `config.get_settings`

## Touches

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [profile_merge_service](../modules/profile_merge_service.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [task_domain_service](../modules/task_domain_service.md)

## Behavior

This workflow starts at `task_domain_service.require_owner`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
