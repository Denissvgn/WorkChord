# require_agent_skill_bundle_access

**Entry point:** `agent_skill_bundles.require_agent_skill_bundle_access`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_skill_bundles](../modules/agent_skill_bundles.md), [config](../modules/config.md), [identity_service](../modules/identity_service.md)

> Require skills:read unless public code-artifact delivery is explicit.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `config.get_settings`
2. `agent_service.AgentService.authenticate`
3. `agent_service.AgentService`
4. `agent_service.actor_has_scope`
5. `identity_service.IdentityService.actor_context`
6. `identity_service.IdentityService`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_skill_bundles](../modules/agent_skill_bundles.md)
- [config](../modules/config.md)
- [identity_service](../modules/identity_service.md)

## Behavior

This workflow starts at `agent_skill_bundles.require_agent_skill_bundle_access`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
