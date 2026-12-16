# AgentWorkService_requeue_recovery

**Entry point:** `agent_work_service.AgentWorkService.requeue_recovery`
**Modules involved:** [agent_routing_policy](../modules/agent_routing_policy.md), [agent_routing_service](../modules/agent_routing_service.md), [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [models_agent](../modules/models_agent.md), [not_found](../modules/not_found.md), [review_provenance](../modules/review_provenance.md), [schemas_agent](../modules/schemas_agent.md), [supplier_limit_service](../modules/supplier_limit_service.md), [task_service](../modules/task_service.md), [team_eligibility](../modules/team_eligibility.md), [time](../modules/time.md)

> Cancel stale ownership and create one ordered recovery assignment.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.validate_idempotency_key`
2. `not_found.NotFoundError`
3. `agent_service.AgentConflictError`
4. `agent_service.AgentConflictError`
5. `task_service.TaskVersionConflictError`
6. `team_eligibility.require_task_actor`
7. `supplier_limit_service.SupplierLimitService.require_dispatchable`
8. `supplier_limit_service.SupplierLimitService`
9. `agent_service.AgentConflictError`
10. `time.utc_now`
11. `agent_service.AgentConflictError`
12. `agent_service.AgentConflictError`
13. `agent_service.AgentConflictError`
14. `agent_service.AgentConflictError`
15. `review_provenance.different_publisher_required`
16. `agent_service.AgentConflictError`
17. `agent_service.AgentConflictError`
18. `agent_service.AgentConflictError`
19. `agent_service.AgentConflictError`
20. `agent_service.AgentConflictError`
21. `agent_service.AgentConflictError`
22. `agent_routing_service.AgentRoutingConflictError`
23. `commands.current_command`
24. `agent_service.AgentConflictError`
25. `models_agent.AgentTaskAssignment`
26. `schemas_agent.AgentRecoveryRequeueResponse`
27. `agent_routing_policy.canonical_routing_json_bytes`
28. `commands.commit_or_flush`

## Touches

- [agent_routing_policy](../modules/agent_routing_policy.md)
- [agent_routing_service](../modules/agent_routing_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)
- [models_agent](../modules/models_agent.md)
- [not_found](../modules/not_found.md)
- [review_provenance](../modules/review_provenance.md)
- [schemas_agent](../modules/schemas_agent.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [task_service](../modules/task_service.md)
- [team_eligibility](../modules/team_eligibility.md)
- [time](../modules/time.md)

## Behavior

The controller submits the task version, live assignment IDs, running run IDs and claim generation from the recovery list. The service locks the task and owners, compares that tuple and checks team membership before changing a queue. It cancels stale execution, clears the old claim and records one recovery assignment and its audit event. In shadow mode, an explicitly selected worker can begin eligible supervised recovery. Governed history retains its fresh-selection requirement.
