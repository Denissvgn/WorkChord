# agent_context

**Entry point:** `mcp_server._agent_context`
**Modules involved:** [app_maintenance](../modules/app_maintenance.md), [commands](../modules/commands.md), [identity_service](../modules/identity_service.md), [mcp_server](../modules/mcp_server.md), [pm_harness_service](../modules/pm_harness_service.md), [pm_ownership_service](../modules/pm_ownership_service.md)

> Open an authenticated MCP agent DB context.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.command_transaction`
2. `identity_service.IdentityService.actor_context`
3. `identity_service.IdentityService`
4. `app_maintenance.scope_requirement_is_mutating`
5. `pm_ownership_service.begin_pm_command`
6. `pm_harness_service.observe_pm_harness`

## Touches

- [app_maintenance](../modules/app_maintenance.md)
- [commands](../modules/commands.md)
- [identity_service](../modules/identity_service.md)
- [mcp_server](../modules/mcp_server.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)

## Behavior

This workflow starts at `mcp_server._agent_context`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
