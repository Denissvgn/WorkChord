# explain_schedule

**Entry point:** `llm.explain_schedule`
**Modules involved:** [app_authority](../modules/app_authority.md), [routers_llm](../modules/routers_llm.md), [scheduler_service](../modules/scheduler_service.md), [schemas_llm](../modules/schemas_llm.md)

> Generate human-readable explanation for iteration schedule.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.require_project`
2. `scheduler_service.SchedulerService`
3. `schemas_llm.ExplainScheduleRequest`

## Touches

- [app_authority](../modules/app_authority.md)
- [routers_llm](../modules/routers_llm.md)
- [scheduler_service](../modules/scheduler_service.md)
- [schemas_llm](../modules/schemas_llm.md)

## Behavior

This workflow starts at `llm.explain_schedule`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
