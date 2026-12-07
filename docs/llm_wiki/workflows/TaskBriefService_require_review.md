# TaskBriefService_require_review

**Entry point:** `task_brief_service.TaskBriefService.require_review`
**Modules involved:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [authority](../modules/authority.md), [autonomy_canonical](../modules/autonomy_canonical.md), [commands](../modules/commands.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), [review_provenance](../modules/review_provenance.md), [task_brief_service](../modules/task_brief_service.md), [task_replacement_service](../modules/task_replacement_service.md), [task_review_projection](../modules/task_review_projection.md)

> One independence and evidence boundary for human and assigned-agent review.

Acceptance also needs a verified merge of the delivery pull request. Only the
assigned verifier's non-closing approval checks everything else without it.
``defer_prerequisites`` is for a real acceptance: closed prerequisites are then
judged when its command finishes. Availability probes leave it off.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `authority.require_project`
2. `task_replacement_service.require_acceptable`
3. `review_provenance.different_publisher_required`
4. `commands.current_command`
5. `authority.AuthorityError`
6. `commands.current_command`
7. `authority.AuthorityError`
8. `task_review_projection.acting_reviewer_contributed`
9. `authority.AuthorityError`
10. `delivery_dependency_service.DeliveryDependencyService.ready`
11. `delivery_dependency_service.DeliveryDependencyService`
12. `delivery_merge_gate.require_merged_delivery`
13. `accepted_prerequisites.require_closed_prerequisites`
14. `authority.AuthorityError`
15. `autonomy_canonical.sha256_hex`
16. `authority.AuthorityError`

## Touches

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [authority](../modules/authority.md)
- [autonomy_canonical](../modules/autonomy_canonical.md)
- [commands](../modules/commands.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [review_provenance](../modules/review_provenance.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_review_projection](../modules/task_review_projection.md)

## Behavior

This workflow starts at `task_brief_service.TaskBriefService.require_review`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
