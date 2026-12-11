# begin_pm_command

**Entry point:** `pm_ownership_service.begin_pm_command`
**Modules involved:** [agent_service](../modules/agent_service.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [identity_service](../modules/identity_service.md), [pm_harness_service](../modules/pm_harness_service.md), [pm_ownership_service](../modules/pm_ownership_service.md)

> Authorize the request before it can enter any PM mutation or see its receipts.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.lock_planning`
2. `app_authority.internal_authority`
3. `agent_service.hash_api_key`
4. `app_authority.AuthorityError`
5. `app_authority.AuthorityError`
6. `app_authority.AuthorityError`
7. `pm_harness_service.PMHarnessService.require_writer`
8. `pm_harness_service.PMHarnessService`
9. `app_authority.AuthorityError`
10. `identity_service.IdentityService.actor_context`
11. `identity_service.IdentityService`

## Touches

- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [identity_service](../modules/identity_service.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)

## Behavior

This workflow starts at `pm_ownership_service.begin_pm_command`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
