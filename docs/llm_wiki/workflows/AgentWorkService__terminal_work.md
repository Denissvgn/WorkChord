# AgentWorkService__terminal_work

**Entry point:** `agent_work_service.AgentWorkService._terminal_work`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [live_attempt](../modules/live_attempt.md), [not_found](../modules/not_found.md), [review_provenance](../modules/review_provenance.md), [schemas_agent](../modules/schemas_agent.md), [schemas_task_brief](../modules/schemas_task_brief.md), [task_brief_service](../modules/task_brief_service.md), [task_service](../modules/task_service.md), [time](../modules/time.md)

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
12. `live_attempt.live_task_versions`
13. `task_service.TaskVersionConflictError`
14. `live_attempt.require_observed_head`
15. `review_provenance.different_publisher_required`
16. `review_provenance.record_terminal_observation`
17. `time.utc_now`
18. `task_brief_service.TaskBriefService`
19. `schemas_task_brief.ProgressWrite`
20. `agent_service.AgentConflictError`
21. `schemas_agent.AgentWorkTerminalResponse`
22. `commands.commit_or_flush`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)
- [live_attempt](../modules/live_attempt.md)
- [not_found](../modules/not_found.md)
- [review_provenance](../modules/review_provenance.md)
- [schemas_agent](../modules/schemas_agent.md)
- [schemas_task_brief](../modules/schemas_task_brief.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService._terminal_work`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
