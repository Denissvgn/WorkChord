# AgentWorkService_create_assignment

**Entry point:** `agent_work_service.AgentWorkService.create_assignment`
**Modules involved:** [agent_routing_service](../modules/agent_routing_service.md), [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [models_agent](../modules/models_agent.md), [review_provenance](../modules/review_provenance.md), [services_review_evidence](../modules/services_review_evidence.md), [supplier_limit_service](../modules/supplier_limit_service.md), [task_service](../modules/task_service.md), [time](../modules/time.md)

> Dispatch one task to one provisioned actor.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.validate_idempotency_key`
2. `agent_routing_service.AgentRoutingService`
3. `agent_routing_service.AgentRoutingService.lock_selection_inputs`
4. `agent_service.AgentConflictError`
5. `task_service.TaskVersionConflictError`
6. `agent_service.AgentConflictError`
7. `agent_service.AgentConflictError`
8. `agent_service.AgentConflictError`
9. `agent_service.AgentConflictError`
10. `agent_service.AgentConflictError`
11. `agent_routing_service.AgentRoutingService.validate_assignment_selection`
12. `time.utc_now`
13. `review_provenance.select_reviewer`
14. `review_provenance.require_verifiable_candidate`
15. `services_review_evidence.check_supervised_selection`
16. `review_provenance.require_independent_profile`
17. `supplier_limit_service.SupplierLimitService.require_dispatchable`
18. `supplier_limit_service.SupplierLimitService`
19. `models_agent.AgentTaskAssignment`
20. `commands.commit_or_flush`

## Touches

- [agent_routing_service](../modules/agent_routing_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)
- [models_agent](../modules/models_agent.md)
- [review_provenance](../modules/review_provenance.md)
- [services_review_evidence](../modules/services_review_evidence.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService.create_assignment`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
