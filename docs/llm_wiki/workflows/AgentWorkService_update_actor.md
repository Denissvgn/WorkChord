# AgentWorkService_update_actor

**Entry point:** `agent_work_service.AgentWorkService.update_actor`
**Modules involved:** [admin_read](../modules/admin_read.md), [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [not_found](../modules/not_found.md), [profile_merge_service](../modules/profile_merge_service.md)

> Apply an administrative actor update in one transaction, never leaving a disabled actor holding work.

Disabling an actor, or disabling it again, while it holds live assignments, running
runs or claims is refused with that work listed, unless ``drain_held_work`` drains it
in the same transaction. A disabled actor can no longer authenticate, so even a live
lease is released. ``drain_held_work`` also drains an actor that is already disabled.
``preserve_other_work`` keeps other actors' live task versions valid during a drain.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.PlanningConflict`
2. `not_found.NotFoundError`
3. `profile_merge_service.refuse_merged_profile`
4. `agent_service.refuse_person_profile_link`
5. `agent_service.refuse_pm_work_execute`
6. `agent_service.actor_scopes`
7. `agent_service.actor_scopes`
8. `admin_read.record_admin_read_grant`
9. `agent_service.actor_scopes`
10. `commands.commit_or_flush`

## Touches

- [admin_read](../modules/admin_read.md)
- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)
- [not_found](../modules/not_found.md)
- [profile_merge_service](../modules/profile_merge_service.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService.update_actor`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
