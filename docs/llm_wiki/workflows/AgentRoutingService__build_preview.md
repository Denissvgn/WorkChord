# AgentRoutingService__build_preview

**Entry point:** `agent_routing_service.AgentRoutingService._build_preview`
**Modules involved:** [agent_routing](../modules/agent_routing.md), [agent_routing_policy](../modules/agent_routing_policy.md), [agent_routing_service](../modules/agent_routing_service.md), [agent_service](../modules/agent_service.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [query_limits](../modules/query_limits.md), [quota_coverage](../modules/quota_coverage.md), [review_provenance](../modules/review_provenance.md), [routing_calibration_contract_service](../modules/routing_calibration_contract_service.md), [routing_qualification_key_service](../modules/routing_qualification_key_service.md), [services_operating_teams](../modules/services_operating_teams.md), [services_review_evidence](../modules/services_review_evidence.md), [supplier_limit_service](../modules/supplier_limit_service.md), [task_service](../modules/task_service.md), [team_eligibility](../modules/team_eligibility.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_team_setup_service.AgentTeamSetupService.membership_boundary`
2. `agent_team_setup_service.AgentTeamSetupService`
3. `query_limits.CollectionLimitExceededError`
4. `query_limits.CollectionLimitExceededError`
5. `task_service.TaskVersionConflictError`
6. `agent_routing.TaskRoutingAssessmentResponse.from_record`
7. `routing_qualification_key_service.active_qualification_keys`
8. `review_provenance.different_publisher_required`
9. `services_operating_teams.resolve_project_team`
10. `team_eligibility.project_actors`
11. `quota_coverage.coverage_by_actor`
12. `supplier_limit_service.SupplierLimitService.binding_blockers`
13. `supplier_limit_service.SupplierLimitService`
14. `review_provenance.review_history`
15. `review_provenance.execution_profile_history`
16. `services_review_evidence.resolve`
17. `services_review_evidence.assignment_observation`
18. `agent_routing_policy.canonical_routing_json_bytes`
19. `review_provenance.historical_profile`
20. `agent_routing_policy.evaluate_actor_authorization`
21. `agent_service.actor_scopes`
22. `agent_routing_policy.evaluate_assignment_compatibility`
23. `agent_routing_policy.evaluate_required_skills`
24. `query_limits.CollectionLimitExceededError`
25. `agent_routing_policy.evaluate_model_envelope`
26. `services_review_evidence.requirements_for`
27. `agent_routing_policy.routing_candidate_rank_key`
28. `time.as_utc`
29. `routing_calibration_contract_service.approved_calibration_contract_count`
30. `agent_routing_policy.canonical_routing_json_bytes`
31. `agent_routing.AgentRoutingPreviewResponse`

## Touches

- [agent_routing](../modules/agent_routing.md)
- [agent_routing_policy](../modules/agent_routing_policy.md)
- [agent_routing_service](../modules/agent_routing_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [query_limits](../modules/query_limits.md)
- [quota_coverage](../modules/quota_coverage.md)
- [review_provenance](../modules/review_provenance.md)
- [routing_calibration_contract_service](../modules/routing_calibration_contract_service.md)
- [routing_qualification_key_service](../modules/routing_qualification_key_service.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [services_review_evidence](../modules/services_review_evidence.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [task_service](../modules/task_service.md)
- [team_eligibility](../modules/team_eligibility.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_routing_service.AgentRoutingService._build_preview`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
