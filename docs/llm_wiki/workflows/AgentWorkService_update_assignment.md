# AgentWorkService_update_assignment

**Entry point:** `agent_work_service.AgentWorkService.update_assignment`
**Modules involved:** [agent_routing_service](../modules/agent_routing_service.md), [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [not_found](../modules/not_found.md), [review_provenance](../modules/review_provenance.md), [services_review_evidence](../modules/services_review_evidence.md), [time](../modules/time.md)

> Reassign, reorder, or cancel queued work.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.validate_idempotency_key`
2. `not_found.NotFoundError`
3. `agent_routing_service.AgentRoutingService`
4. `agent_routing_service.AgentRoutingService.lock_selection_inputs`
5. `agent_service.AgentConflictError`
6. `agent_service.AgentConflictError`
7. `agent_service.AgentConflictError`
8. `agent_service.AgentConflictError`
9. `agent_service.AgentConflictError`
10. `agent_service.AgentConflictError`
11. `agent_service.AgentConflictError`
12. `agent_service.AgentConflictError`
13. `agent_routing_service.AgentRoutingConflictError`
14. `time.utc_now`
15. `agent_routing_service.AgentRoutingConflictError`
16. `agent_routing_service.AgentRoutingConflictError`
17. `review_provenance.select_reviewer`
18. `services_review_evidence.check_supervised_selection`
19. `review_provenance.require_independent_profile`
20. `commands.commit_or_flush`

## Touches

- [agent_routing_service](../modules/agent_routing_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)
- [not_found](../modules/not_found.md)
- [review_provenance](../modules/review_provenance.md)
- [services_review_evidence](../modules/services_review_evidence.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService.update_assignment`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
