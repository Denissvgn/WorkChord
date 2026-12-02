# AgentWorkService_declare_review_harness_session

**Entry point:** `agent_work_service.AgentWorkService.declare_review_harness_session`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [models_agent](../modules/models_agent.md), [schemas_agent](../modules/schemas_agent.md)

> Record a runtime session the assigned verifier works in, before its verdict.

Only the actor the live verification assignment names may declare. A
pair already declared is returned unchanged; a new pair, such as the
session of a resumed review, is appended after the earlier ones.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.AgentPermissionError`
2. `agent_service.AgentPermissionError`
3. `agent_service.AgentConflictError`
4. `agent_service.AgentConflictError`
5. `agent_service.AgentConflictError`
6. `agent_service.AgentConflictError`
7. `models_agent.AgentHarnessSession`
8. `schemas_agent.AgentReviewHarnessSessionResponse`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [models_agent](../modules/models_agent.md)
- [schemas_agent](../modules/schemas_agent.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService.declare_review_harness_session`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
