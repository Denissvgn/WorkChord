# AgentWorkService_get_work

**Entry point:** `agent_work_service.AgentWorkService.get_work`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [review_provenance](../modules/review_provenance.md), [schemas_agent](../modules/schemas_agent.md), [supplier_limit_service](../modules/supplier_limit_service.md), [time](../modules/time.md)

> Return the authoritative resume/begin/wait/recovery decision.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.utc_now`
2. `review_provenance.ReworkReadCache`
3. `agent_service.AgentConflictError`
4. `schemas_agent.AgentWorkDecisionResponse`
5. `agent_service.AgentConflictError`
6. `schemas_agent.AgentWorkDecisionResponse`
7. `supplier_limit_service.SupplierLimitService.blockers`
8. `supplier_limit_service.SupplierLimitService`
9. `agent_service.AgentConflictError`
10. `schemas_agent.AgentWorkDecisionResponse`
11. `time.as_utc`
12. `time.as_utc`
13. `time.as_utc`
14. `schemas_agent.AgentWorkDecisionResponse`
15. `schemas_agent.AgentWorkDecisionResponse`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [review_provenance](../modules/review_provenance.md)
- [schemas_agent](../modules/schemas_agent.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService.get_work`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
