# releases_capacity

**Entry point:** `review_workload._releases_capacity`
**Modules involved:** [agent_model_catalog_service](../modules/agent_model_catalog_service.md), [agent_service](../modules/agent_service.md), [github_links](../modules/github_links.md), [review_provenance](../modules/review_provenance.md), [review_workload](../modules/review_workload.md), [services_operating_teams](../modules/services_operating_teams.md), [team_eligibility](../modules/team_eligibility.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `github_links.pull_request_key`
2. `review_provenance.latest_submitted_run`
3. `agent_service.actor_has_scope`
4. `services_operating_teams.resolve_project_team`
5. `team_eligibility.project_actors`
6. `agent_model_catalog_service.assignment_binding_stale_reasons`
7. `review_provenance.worker_submission_receipt`
8. `review_provenance.select_reviewer`
9. `review_provenance.different_publisher_required`
10. `review_provenance.require_independent_profile`
11. `review_provenance.compatibility_submission_candidate`
12. `github_links.parse_github_url`
13. `github_links.pull_request_key`
14. `github_links.pull_request_key`

## Touches

- [agent_model_catalog_service](../modules/agent_model_catalog_service.md)
- [agent_service](../modules/agent_service.md)
- [github_links](../modules/github_links.md)
- [review_provenance](../modules/review_provenance.md)
- [review_workload](../modules/review_workload.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [team_eligibility](../modules/team_eligibility.md)

## Behavior

This workflow starts at `review_workload._releases_capacity`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
