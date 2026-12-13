# get_agent_pipeline_page

**Entry point:** `mcp_agent_tools.get_agent_pipeline_page`
**Modules involved:** [mcp_agent_tools](../modules/mcp_agent_tools.md), [pipeline_read_service](../modules/pipeline_read_service.md), [schemas_agent](../modules/schemas_agent.md), [task_service](../modules/task_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `pipeline_read_service.PipelineReadService.page`
2. `pipeline_read_service.PipelineReadService`
3. `task_service.TaskService`
4. `schemas_agent.AgentPipelinePageQuery`

## Touches

- [mcp_agent_tools](../modules/mcp_agent_tools.md)
- [pipeline_read_service](../modules/pipeline_read_service.md)
- [schemas_agent](../modules/schemas_agent.md)
- [task_service](../modules/task_service.md)

## Behavior

This workflow starts at `mcp_agent_tools.get_agent_pipeline_page`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
