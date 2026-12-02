# observation

**Entry point:** `iteration_review._observation`
**Modules involved:** [github_status_service](../modules/github_status_service.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_publish](../modules/iteration_publish.md), [iteration_review](../modules/iteration_review.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_ci_jobs.Hold`
2. `iteration_publish.GitHubCli.read_pull_request`
3. `iteration_publish.GitHubCli`
4. `github_status_service.GitHubStatusService.observation_from_payload`
5. `iteration_ci_jobs.Hold`
6. `iteration_ci_jobs.Hold`

## Touches

- [github_status_service](../modules/github_status_service.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_publish](../modules/iteration_publish.md)
- [iteration_review](../modules/iteration_review.md)

## Behavior

This workflow starts at `iteration_review._observation`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
