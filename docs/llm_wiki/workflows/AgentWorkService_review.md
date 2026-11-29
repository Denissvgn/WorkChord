# AgentWorkService_review

**Entry point:** `agent_work_service.AgentWorkService.review`
**Modules involved:** [agent_routing_observability](../modules/agent_routing_observability.md), [agent_routing_policy](../modules/agent_routing_policy.md), [agent_routing_service](../modules/agent_routing_service.md), [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [execution_planning_window](../modules/execution_planning_window.md), [models_agent](../modules/models_agent.md), [review_provenance](../modules/review_provenance.md), [schemas_agent](../modules/schemas_agent.md), [task_brief_service](../modules/task_brief_service.md), [task_service](../modules/task_service.md), [time](../modules/time.md)

> Apply an independent verification verdict and optional rework handback.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.validate_idempotency_key`
2. `agent_service.actor_has_scope`
3. `agent_service.AgentPermissionError`
4. `review_provenance.observe_review_candidate`
5. `agent_service.AgentConflictError`
6. `agent_service.AgentPermissionError`
7. `agent_service.AgentConflictError`
8. `agent_service.AgentConflictError`
9. `agent_routing_service.AgentRoutingConflictError`
10. `agent_service.actor_has_scope`
11. `agent_service.AgentPermissionError`
12. `agent_service.AgentConflictError`
13. `agent_service.AgentConflictError`
14. `agent_service.AgentConflictError`
15. `agent_service.AgentConflictError`
16. `time.as_utc`
17. `time.as_utc`
18. `time.utc_now`
19. `agent_service.AgentConflictError`
20. `execution_planning_window.assignment_matches`
21. `agent_service.AgentConflictError`
22. `execution_planning_window.require_window_authority`
23. `task_service.TaskVersionConflictError`
24. `review_provenance.different_publisher_required`
25. `review_provenance.verify_verdict`
26. `review_provenance.worker_submission_receipt`
27. `review_provenance.compatibility_submission_candidate`
28. `agent_routing_service.AgentRoutingConflictError`
29. `task_brief_service.TaskBriefService`
30. `task_brief_service.TaskBriefService.require_review`
31. `task_brief_service.TaskBriefService.record_review`
32. `agent_service.AgentConflictError`
33. `models_agent.AgentTaskAssignment`
34. `schemas_agent.AgentReviewVerdictResponse`
35. `agent_routing_policy.canonical_routing_json_bytes`
36. `review_provenance.ReworkReadCache`
37. `review_provenance.supervised_rework_evidence`
38. `time.utc_now`
39. `agent_routing_policy.canonical_routing_json_bytes`
40. `agent_routing_observability.record_routing_operational_event`
41. `agent_routing_observability.record_routing_operational_event`
42. `commands.commit_or_flush`

## Touches

- [agent_routing_observability](../modules/agent_routing_observability.md)
- [agent_routing_policy](../modules/agent_routing_policy.md)
- [agent_routing_service](../modules/agent_routing_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [models_agent](../modules/models_agent.md)
- [review_provenance](../modules/review_provenance.md)
- [schemas_agent](../modules/schemas_agent.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Behavior

The assigned verifier reports its observed model with the verdict. Where publisher independence is required, a pass also identifies the exact candidate digest. Before acceptance, the service revalidates the reviewer binding, contributor history, artifact revisions and applicable GitHub head or commit range.

Structured criterion findings must match the IDs and revisions in the reviewed submission. A rejection reopens the task and uses the saved submission receipt to identify the original worker. The response marks the handoff ready for that worker or held for the PM and includes reason codes and the rejection count. A mismatched worker hint or a count that reaches `escalate_after_failed_runs` (two by default) stops automatic assignment creation.
