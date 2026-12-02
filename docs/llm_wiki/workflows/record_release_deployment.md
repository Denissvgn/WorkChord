# record_release_deployment

**Entry point:** `mcp_agent_tools.record_release_deployment`
**Modules involved:** [agent_service](../modules/agent_service.md), [mcp_agent_tools](../modules/mcp_agent_tools.md), [release_deployment_service](../modules/release_deployment_service.md), [schemas_release](../modules/schemas_release.md)

> MCP handler: record one deployment of a release, or return the recorded one.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `release_deployment_service.ReleaseDeploymentService.record`
2. `release_deployment_service.ReleaseDeploymentService`
3. `agent_service.AgentConflictError`
4. `schemas_release.ReleaseDeploymentRecordResult`

## Touches

- [agent_service](../modules/agent_service.md)
- [mcp_agent_tools](../modules/mcp_agent_tools.md)
- [release_deployment_service](../modules/release_deployment_service.md)
- [schemas_release](../modules/schemas_release.md)

## Behavior

This workflow starts at `mcp_agent_tools.record_release_deployment`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
