# seed_delivery

**Entry point:** `demo_workspace._seed_delivery`
**Modules involved:** [delivery_merge_gate](../modules/delivery_merge_gate.md), [demo_workspace](../modules/demo_workspace.md), [github_links](../modules/github_links.md), [identity_service](../modules/identity_service.md), [merge_approval_service](../modules/merge_approval_service.md), [models_agent](../modules/models_agent.md), [models_external_link](../modules/models_external_link.md), [models_task_brief](../modules/models_task_brief.md), [task_brief_service](../modules/task_brief_service.md), [time](../modules/time.md)

> Make the resolved task a delivery that was independently approved while its pull request is still open.

Everything is written directly, with no call to GitHub: the run names the pull request and the commit, the
link holds an observation of the open pull request, and the approval comes from the seeded verifier
through the merge approval service, so its context digest is the one the task detail route checks.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `task_brief_service.render_brief`
2. `models_task_brief.TaskBriefRevision`
3. `models_task_brief.TaskProgressRecord`
4. `models_agent.AgentRun`
5. `time.utc_now`
6. `time.utc_now`
7. `github_links.parse_github_url`
8. `models_external_link.ExternalLink`
9. `models_agent.AgentTaskAssignment`
10. `delivery_merge_gate.merge_hold`
11. `identity_service.IdentityService.actor_context`
12. `identity_service.IdentityService`
13. `merge_approval_service.record_approval`

## Touches

- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [demo_workspace](../modules/demo_workspace.md)
- [github_links](../modules/github_links.md)
- [identity_service](../modules/identity_service.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [models_agent](../modules/models_agent.md)
- [models_external_link](../modules/models_external_link.md)
- [models_task_brief](../modules/models_task_brief.md)
- [task_brief_service](../modules/task_brief_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `demo_workspace._seed_delivery`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
