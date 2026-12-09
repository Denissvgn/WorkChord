# AgentWorkService_close_after_merge

**Entry point:** `agent_work_service.AgentWorkService.close_after_merge`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), [merge_approval_service](../modules/merge_approval_service.md), [not_found](../modules/not_found.md), [review_provenance](../modules/review_provenance.md), [schemas_agent](../modules/schemas_agent.md), [time](../modules/time.md)

> Close a task from the reviewer's pending approval once the merge of that candidate is verified.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.validate_idempotency_key`
2. `not_found.NotFoundError`
3. `agent_service.AgentPermissionError`
4. `not_found.NotFoundError`
5. `agent_service.AgentPermissionError`
6. `agent_service.AgentConflictError`
7. `agent_service.AgentConflictError`
8. `merge_approval_service.require_redeemable`
9. `merge_approval_service.stale_reasons`
10. `agent_service.AgentConflictError`
11. `delivery_merge_gate.require_merged_delivery`
12. `review_provenance.different_publisher_required`
13. `commands.current_command`
14. `agent_service.AgentConflictError`
15. `time.utc_now`
16. `schemas_agent.AgentMergeCloseResponse`
17. `merge_approval_service.receipt`
18. `commands.commit_or_flush`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [not_found](../modules/not_found.md)
- [review_provenance](../modules/review_provenance.md)
- [schemas_agent](../modules/schemas_agent.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService.close_after_merge`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
