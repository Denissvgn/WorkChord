# TaskBriefService_require_review

**Entry point:** `task_brief_service.TaskBriefService.require_review`
**Modules involved:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [app_authority](../modules/app_authority.md), [autonomy_canonical](../modules/autonomy_canonical.md), [commands](../modules/commands.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), [owner_acceptance](../modules/owner_acceptance.md), [refusal_next_steps](../modules/refusal_next_steps.md), [review_provenance](../modules/review_provenance.md), [task_brief_service](../modules/task_brief_service.md), [task_replacement_service](../modules/task_replacement_service.md)

> One independence and evidence boundary for human and assigned-agent review.

Acceptance also needs a verified merge of the delivery pull request. Only the
assigned verifier's non-closing approval checks everything else without it.
``defer_prerequisites`` is for a real acceptance: closed prerequisites are then
judged when its command finishes. Availability probes leave it off.
``probe`` is the ground ``owner_acceptance_ground`` returned, for a read that asks what an
owner acceptance would meet. A command never passes it: its grants are on the command.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.require_project`
2. `task_replacement_service.require_acceptable`
3. `review_provenance.different_publisher_required`
4. `commands.current_command`
5. `app_authority.AuthorityError`
6. `commands.current_command`
7. `app_authority.AuthorityError`
8. `owner_acceptance.is_own_manual_work`
9. `app_authority.AuthorityError`
10. `refusal_next_steps.next_step_for`
11. `app_authority.AuthorityError`
12. `refusal_next_steps.ReviewRefused`
13. `delivery_dependency_service.DeliveryDependencyService.ready`
14. `delivery_dependency_service.DeliveryDependencyService`
15. `refusal_next_steps.ReviewRefused`
16. `delivery_merge_gate.require_merged_delivery`
17. `accepted_prerequisites.require_closed_prerequisites`
18. `app_authority.AuthorityError`
19. `autonomy_canonical.sha256_hex`
20. `app_authority.AuthorityError`
21. `refusal_next_steps.ReviewRefused`
22. `refusal_next_steps.ReviewRefused`

## Touches

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [app_authority](../modules/app_authority.md)
- [autonomy_canonical](../modules/autonomy_canonical.md)
- [commands](../modules/commands.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [owner_acceptance](../modules/owner_acceptance.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [review_provenance](../modules/review_provenance.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)

## Behavior

This workflow starts at `task_brief_service.TaskBriefService.require_review`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
