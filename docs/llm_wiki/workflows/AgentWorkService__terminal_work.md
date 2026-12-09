# AgentWorkService__terminal_work

**Entry point:** `agent_work_service.AgentWorkService._terminal_work`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [execution_planning_window](../modules/execution_planning_window.md), [not_found](../modules/not_found.md), [review_provenance](../modules/review_provenance.md), [schemas_agent](../modules/schemas_agent.md), [schemas_task_brief](../modules/schemas_task_brief.md), [task_brief_service](../modules/task_brief_service.md), [task_service](../modules/task_service.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.validate_idempotency_key`
2. `agent_service.AgentPermissionError`
3. `not_found.NotFoundError`
4. `agent_service.AgentPermissionError`
5. `agent_service.AgentPermissionError`
6. `agent_service.AgentPermissionError`
7. `agent_service.AgentConflictError`
8. `agent_service.AgentConflictError`
9. `not_found.NotFoundError`
10. `agent_service.AgentPermissionError`
11. `agent_service.AgentConflictError`
12. `execution_planning_window.assignment_matches`
13. `agent_service.AgentConflictError`
14. `execution_planning_window.require_window_authority`
15. `task_service.TaskVersionConflictError`
16. `review_provenance.different_publisher_required`
17. `review_provenance.record_terminal_observation`
18. `time.utc_now`
19. `task_brief_service.TaskBriefService`
20. `schemas_task_brief.ProgressWrite`
21. `agent_service.AgentConflictError`
22. `schemas_agent.AgentWorkTerminalResponse`
23. `commands.commit_or_flush`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [not_found](../modules/not_found.md)
- [review_provenance](../modules/review_provenance.md)
- [schemas_agent](../modules/schemas_agent.md)
- [schemas_task_brief](../modules/schemas_task_brief.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService._terminal_work`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
