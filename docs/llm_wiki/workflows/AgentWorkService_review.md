# AgentWorkService_review

**Entry point:** `agent_work_service.AgentWorkService.review`
**Modules involved:** [agent_routing_observability](../modules/agent_routing_observability.md), [agent_routing_policy](../modules/agent_routing_policy.md), [agent_routing_service](../modules/agent_routing_service.md), [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), [execution_planning_window](../modules/execution_planning_window.md), [models_agent](../modules/models_agent.md), [not_found](../modules/not_found.md), [review_provenance](../modules/review_provenance.md), [schemas_agent](../modules/schemas_agent.md), [task_brief_service](../modules/task_brief_service.md), [task_service](../modules/task_service.md), [time](../modules/time.md)

> Apply an independent verification verdict and optional rework handback.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.validate_idempotency_key`
2. `not_found.NotFoundError`
3. `agent_service.AgentPermissionError`
4. `review_provenance.observe_review_candidate`
5. `not_found.NotFoundError`
6. `agent_service.AgentConflictError`
7. `review_provenance.latest_submitted_run`
8. `agent_service.AgentPermissionError`
9. `agent_service.AgentConflictError`
10. `agent_service.AgentConflictError`
11. `agent_routing_service.AgentRoutingConflictError`
12. `agent_service.AgentPermissionError`
13. `agent_service.AgentConflictError`
14. `agent_service.AgentConflictError`
15. `agent_service.AgentConflictError`
16. `agent_service.AgentConflictError`
17. `time.as_utc`
18. `time.as_utc`
19. `time.utc_now`
20. `agent_service.AgentConflictError`
21. `execution_planning_window.assignment_matches`
22. `agent_service.AgentConflictError`
23. `execution_planning_window.require_window_authority`
24. `task_service.TaskVersionConflictError`
25. `review_provenance.different_publisher_required`
26. `review_provenance.verify_verdict`
27. `review_provenance.require_independent_profile`
28. `review_provenance.latest_submitted_run`
29. `review_provenance.worker_submission_receipt`
30. `review_provenance.compatibility_submission_candidate`
31. `review_provenance.require_recorded_candidate_head`
32. `agent_routing_service.AgentRoutingConflictError`
33. `task_brief_service.TaskBriefService`
34. `delivery_merge_gate.merge_hold`
35. `task_brief_service.TaskBriefService.require_review`
36. `agent_service.AgentConflictError`
37. `models_agent.AgentTaskAssignment`
38. `schemas_agent.AgentReviewVerdictResponse`
39. `agent_routing_policy.canonical_routing_json_bytes`
40. `review_provenance.ReworkReadCache`
41. `review_provenance.supervised_rework_evidence`
42. `time.utc_now`
43. `agent_routing_policy.canonical_routing_json_bytes`
44. `agent_routing_observability.record_routing_operational_event`
45. `agent_routing_observability.record_routing_operational_event`
46. `commands.commit_or_flush`

## Touches

- [agent_routing_observability](../modules/agent_routing_observability.md)
- [agent_routing_policy](../modules/agent_routing_policy.md)
- [agent_routing_service](../modules/agent_routing_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [models_agent](../modules/models_agent.md)
- [not_found](../modules/not_found.md)
- [review_provenance](../modules/review_provenance.md)
- [schemas_agent](../modules/schemas_agent.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Behavior

The assigned verifier reports its observed model with the verdict. Where publisher independence is required, a pass also identifies the exact candidate digest. Before acceptance, the service revalidates the reviewer binding, contributor history, artifact revisions and applicable GitHub head or commit range.

Structured criterion findings must match the IDs and revisions in the reviewed submission. A rejection reopens the task and uses the saved submission receipt to identify the original worker. The response marks the handoff ready for that worker or held for the PM and includes reason codes and the rejection count. A mismatched worker hint or a count that reaches `escalate_after_failed_runs` (two by default) stops automatic assignment creation.
