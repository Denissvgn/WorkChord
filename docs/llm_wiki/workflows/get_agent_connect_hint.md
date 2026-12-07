# get_agent_connect_hint

**Entry point:** `agent_connect.get_agent_connect_hint`
**Modules involved:** [config](../modules/config.md), [routers_agent_connect](../modules/routers_agent_connect.md), [schemas_agent_connect](../modules/schemas_agent_connect.md), [services_network_access](../modules/services_network_access.md)

> Tell an unauthenticated agent where to connect and what key it needs.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `config.get_settings`
2. `schemas_agent_connect.AgentConnectResponse`
3. `services_network_access.build_network_access`
4. `schemas_agent_connect.AgentConnectCredential`
5. `schemas_agent_connect.AgentConnectAdminRead`

## Touches

- [config](../modules/config.md)
- [routers_agent_connect](../modules/routers_agent_connect.md)
- [schemas_agent_connect](../modules/schemas_agent_connect.md)
- [services_network_access](../modules/services_network_access.md)

## Behavior

This workflow starts at `agent_connect.get_agent_connect_hint`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
