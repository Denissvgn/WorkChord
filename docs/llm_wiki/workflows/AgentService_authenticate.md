# AgentService_authenticate

**Entry point:** `agent_service.AgentService.authenticate`
**Modules involved:** [agent_service](../modules/agent_service.md), [commands](../modules/commands.md), [config](../modules/config.md), [pm_harness_service](../modules/pm_harness_service.md), [time](../modules/time.md)

> Authenticate an API key against stored enabled agent actors.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `pm_harness_service.is_pm_harness_credential`
2. `pm_harness_service.authenticate_pm_harness`
3. `config.get_settings`
4. `time.utc_now`
5. `time.as_utc`
6. `commands.commit_or_flush`

## Touches

- [agent_service](../modules/agent_service.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_service.AgentService.authenticate`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
