# AgentService_create_actor

**Entry point:** `agent_service.AgentService.create_actor`
**Modules involved:** [admin_read](../modules/admin_read.md), [agent_service](../modules/agent_service.md), [commands](../modules/commands.md), [models_agent](../modules/models_agent.md), [models_identity](../modules/models_identity.md), [profile_merge_service](../modules/profile_merge_service.md)

> Create an actor and optional secret-free model binding atomically.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `profile_merge_service.refuse_merged_profile`
2. `models_agent.AgentActor`
3. `models_identity.Principal`
4. `admin_read.record_admin_read_grant`
5. `models_agent.AgentModelBinding`
6. `models_agent.TaskEvent`
7. `commands.commit_or_flush`

## Touches

- [admin_read](../modules/admin_read.md)
- [agent_service](../modules/agent_service.md)
- [commands](../modules/commands.md)
- [models_agent](../modules/models_agent.md)
- [models_identity](../modules/models_identity.md)
- [profile_merge_service](../modules/profile_merge_service.md)

## Behavior

This workflow starts at `agent_service.AgentService.create_actor`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
