# AgentWorkService__record_merge_approval

**Entry point:** `agent_work_service.AgentWorkService._record_merge_approval`
**Modules involved:** [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [merge_approval_service](../modules/merge_approval_service.md), [review_provenance](../modules/review_provenance.md), [schemas_agent](../modules/schemas_agent.md)

> Keep a verified pass as a non-closing approval while the delivery merge is not verified.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `review_provenance.latest_submitted_run`
2. `merge_approval_service.record_approval`
3. `merge_approval_service.approval_event`
4. `schemas_agent.AgentReviewVerdictResponse`
5. `merge_approval_service.receipt`
6. `commands.commit_or_flush`

## Touches

- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [review_provenance](../modules/review_provenance.md)
- [schemas_agent](../modules/schemas_agent.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService._record_merge_approval`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
