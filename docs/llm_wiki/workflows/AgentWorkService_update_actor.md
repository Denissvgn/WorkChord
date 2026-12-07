# AgentWorkService_update_actor

**Entry point:** `agent_work_service.AgentWorkService.update_actor`
**Modules involved:** [admin_read](../modules/admin_read.md), [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md)

> Apply an administrative actor update in one transaction, never leaving a disabled actor holding work.

Disabling an actor, or disabling it again, while it holds live assignments, running
runs or claims is refused with that work listed, unless ``drain_held_work`` drains it
in the same transaction. A disabled actor can no longer authenticate, so even a live
lease is released. ``drain_held_work`` also drains an actor that is already disabled.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.actor_scopes`
2. `admin_read.record_admin_read_grant`
3. `agent_service.actor_scopes`
4. `commands.commit_or_flush`

## Touches

- [admin_read](../modules/admin_read.md)
- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService.update_actor`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
