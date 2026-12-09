# AgentWorkService_create_project_update

**Entry point:** `agent_work_service.AgentWorkService.create_project_update`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [not_found](../modules/not_found.md), [project_service](../modules/project_service.md), [schemas_project](../modules/schemas_project.md)

> Append one evidence-backed project update with agent attribution.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.validate_idempotency_key`
2. `agent_service.AgentConflictError`
3. `not_found.NotFoundError`
4. `project_service.ProjectService.create_project_update`
5. `project_service.ProjectService`
6. `schemas_project.ProjectUpdateEntryCreate`
7. `not_found.NotFoundError`
8. `commands.commit_or_flush`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)
- [not_found](../modules/not_found.md)
- [project_service](../modules/project_service.md)
- [schemas_project](../modules/schemas_project.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService.create_project_update`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
