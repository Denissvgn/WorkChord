# AgentWorkService__rework_worker_blocker

**Entry point:** `agent_work_service.AgentWorkService._rework_worker_blocker`
**Modules involved:** [agent_work_service](../modules/agent_work_service.md), [app_authority](../modules/app_authority.md), [config](../modules/config.md), [identity_service](../modules/identity_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `config.get_settings`
2. `app_authority.internal_authority`
3. `identity_service.IdentityService.context`
4. `identity_service.IdentityService`

## Touches

- [agent_work_service](../modules/agent_work_service.md)
- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [identity_service](../modules/identity_service.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService._rework_worker_blocker`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
