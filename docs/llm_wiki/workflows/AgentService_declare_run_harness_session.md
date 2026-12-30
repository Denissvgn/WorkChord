# AgentService_declare_run_harness_session

**Entry point:** `agent_service.AgentService.declare_run_harness_session`
**Modules involved:** [agent_run_read_service](../modules/agent_run_read_service.md), [agent_service](../modules/agent_service.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [models_agent](../modules/models_agent.md), [schemas_agent](../modules/schemas_agent.md), [time](../modules/time.md)

> Record a runtime session the owning actor works in while its run is running.

A run that began without a session takes this one as its first. A pair
already declared is returned unchanged; a new pair, such as the session
of a resumed worker, is appended after the earlier ones. The run row
lock serializes the read, deduplication and append.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `commands.before_table_locks`
3. `time.as_utc`
4. `time.as_utc`
5. `time.utc_now`
6. `agent_run_read_service.run_harness_sessions`
7. `models_agent.AgentHarnessSession`
8. `commands.commit_or_flush`
9. `schemas_agent.AgentRunHarnessSessionResponse`

## Touches

- [agent_run_read_service](../modules/agent_run_read_service.md)
- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [models_agent](../modules/models_agent.md)
- [schemas_agent](../modules/schemas_agent.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_service.AgentService.declare_run_harness_session`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
