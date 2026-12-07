# admin_read_context

**Entry point:** `mcp_server._admin_read_context`
**Modules involved:** [admin_read](../modules/admin_read.md), [agent_service](../modules/agent_service.md), [commands](../modules/commands.md), [identity_service](../modules/identity_service.md), [mcp_server](../modules/mcp_server.md), [routers_agent](../modules/routers_agent.md)

> Open the context of an admin:read read: the agent's own key, read-only, audited per route.

It mirrors what the REST transport does for the listed admin reads: the
authority is marked admin_read, the read services see the transient admin
reader (never the stored actor), and one admin_read audit row names each
route template read. Callers pass the result through the same redaction.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.command_transaction`
2. `agent_service.actor_scopes`
3. `agent_service.AgentPermissionError`
4. `identity_service.IdentityService.actor_context`
5. `identity_service.IdentityService`
6. `admin_read.record_admin_read`
7. `routers_agent.admin_reader_actor`

## Touches

- [admin_read](../modules/admin_read.md)
- [agent_service](../modules/agent_service.md)
- [commands](../modules/commands.md)
- [identity_service](../modules/identity_service.md)
- [mcp_server](../modules/mcp_server.md)
- [routers_agent](../modules/routers_agent.md)

## Behavior

This workflow starts at `mcp_server._admin_read_context`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
