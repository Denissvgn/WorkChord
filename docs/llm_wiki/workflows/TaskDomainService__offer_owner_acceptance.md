# TaskDomainService__offer_owner_acceptance

**Entry point:** `task_domain_service.TaskDomainService._offer_owner_acceptance`
**Modules involved:** [app_authority](../modules/app_authority.md), [owner_acceptance](../modules/owner_acceptance.md), [refusal_next_steps](../modules/refusal_next_steps.md), [review_provenance](../modules/review_provenance.md), [task_brief_service](../modules/task_brief_service.md), [task_domain_service](../modules/task_domain_service.md)

> Say whether this owner may accept the task as owner, and point their refused review there when they may.

Only a signed-in workspace owner or operator gets the entry: nobody else can ever use it, and what
refuses it says who worked on the task.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.may_override_as_owner`
2. `task_brief_service.TaskBriefService`
3. `review_provenance.different_publisher_required`
4. `owner_acceptance.is_own_manual_work`
5. `refusal_next_steps.next_step_for`

## Touches

- [app_authority](../modules/app_authority.md)
- [owner_acceptance](../modules/owner_acceptance.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [review_provenance](../modules/review_provenance.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_domain_service](../modules/task_domain_service.md)

## Behavior

This workflow starts at `task_domain_service.TaskDomainService._offer_owner_acceptance`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
