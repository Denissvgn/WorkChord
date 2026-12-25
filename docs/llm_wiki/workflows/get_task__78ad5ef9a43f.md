# get_task__78ad5ef9a43f

**Entry point:** `mcp_agent_tools.get_task`
**Modules involved:** [agent_service](../modules/agent_service.md), [mcp_agent_tools](../modules/mcp_agent_tools.md), [task_approval_service](../modules/task_approval_service.md), [task_routing_service](../modules/task_routing_service.md)

> MCP handler: get task details.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.AgentService`
2. `task_routing_service.routing_check_on_read`
3. `task_approval_service.annotate`

## Touches

- [agent_service](../modules/agent_service.md)
- [mcp_agent_tools](../modules/mcp_agent_tools.md)
- [task_approval_service](../modules/task_approval_service.md)
- [task_routing_service](../modules/task_routing_service.md)

## Behavior

This workflow starts at `mcp_agent_tools.get_task`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
