# AgentWorkService_review

**Entry point:** `agent_work_service.AgentWorkService.review`
**Modules involved:** [agent_routing_observability](../modules/agent_routing_observability.md), [agent_routing_policy](../modules/agent_routing_policy.md), [agent_routing_service](../modules/agent_routing_service.md), [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), [execution_planning_window](../modules/execution_planning_window.md), [models_agent](../modules/models_agent.md), [review_provenance](../modules/review_provenance.md), [schemas_agent](../modules/schemas_agent.md), [task_brief_service](../modules/task_brief_service.md), [task_service](../modules/task_service.md), [time](../modules/time.md)

> Apply an independent verification verdict and optional rework handback.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.validate_idempotency_key`
2. `agent_service.AgentPermissionError`
3. `review_provenance.observe_review_candidate`
4. `agent_service.AgentConflictError`
5. `review_provenance.latest_submitted_run`
6. `agent_service.AgentPermissionError`
7. `agent_service.AgentConflictError`
8. `agent_service.AgentConflictError`
9. `agent_routing_service.AgentRoutingConflictError`
10. `agent_service.AgentPermissionError`
11. `agent_service.AgentConflictError`
12. `agent_service.AgentConflictError`
13. `agent_service.AgentConflictError`
14. `agent_service.AgentConflictError`
15. `time.as_utc`
16. `time.as_utc`
17. `time.utc_now`
18. `agent_service.AgentConflictError`
19. `execution_planning_window.assignment_matches`
20. `agent_service.AgentConflictError`
21. `execution_planning_window.require_window_authority`
22. `task_service.TaskVersionConflictError`
23. `review_provenance.different_publisher_required`
24. `review_provenance.verify_verdict`
25. `review_provenance.require_independent_profile`
26. `review_provenance.latest_submitted_run`
27. `review_provenance.worker_submission_receipt`
28. `review_provenance.compatibility_submission_candidate`
29. `review_provenance.require_recorded_candidate_head`
30. `agent_routing_service.AgentRoutingConflictError`
31. `task_brief_service.TaskBriefService`
32. `delivery_merge_gate.merge_hold`
33. `task_brief_service.TaskBriefService.require_review`
34. `agent_service.AgentConflictError`
35. `models_agent.AgentTaskAssignment`
36. `schemas_agent.AgentReviewVerdictResponse`
37. `agent_routing_policy.canonical_routing_json_bytes`
38. `review_provenance.ReworkReadCache`
39. `review_provenance.supervised_rework_evidence`
40. `time.utc_now`
41. `agent_routing_policy.canonical_routing_json_bytes`
42. `agent_routing_observability.record_routing_operational_event`
43. `agent_routing_observability.record_routing_operational_event`
44. `commands.commit_or_flush`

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
- [review_provenance](../modules/review_provenance.md)
- [schemas_agent](../modules/schemas_agent.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Behavior

The assigned verifier reports its observed model with the verdict. Where publisher independence is required, a pass also identifies the exact candidate digest. Before acceptance, the service revalidates the reviewer binding, contributor history, artifact revisions and applicable GitHub head or commit range. A pass on Implemented work whose delivery pull request is not yet verified as merged is kept as a pending approval of the exact candidate, which lets dependants start on the work as accepted, awaiting merge; acceptance itself needs every prerequisite closed, judged when the command finishes.

Structured criterion findings must match the IDs and revisions in the reviewed submission. A rejection reopens the task and uses the saved submission receipt to identify the original worker. The response marks the handoff ready for that worker or held for the PM and includes reason codes and the rejection count. A mismatched worker hint or a count that reaches `escalate_after_failed_runs` (two by default) stops automatic assignment creation.
