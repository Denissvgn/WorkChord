# CapacityService__overallocation_context

**Entry point:** `capacity_service.CapacityService._overallocation_context`
**Modules involved:** [app_authority](../modules/app_authority.md), [capacity_service](../modules/capacity_service.md), [config](../modules/config.md), [services_work_metrics](../modules/services_work_metrics.md)

> Name the profile, the conflicting day ranges and the iterations that share the profile on them.

Iterations of projects the caller cannot read are counted, never named. Another open iteration
whose applicable work exists and is all terminal is marked closable: closing it releases its rows
from the closing date, so it is offered only while a conflict date is today or later. A closable
entry carries the revision a close needs and whether the caller may close it. An iteration with any open applicable work, or with none at all, is never closable.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `services_work_metrics.working_today`
3. `config.get_settings`

## Touches

- [app_authority](../modules/app_authority.md)
- [capacity_service](../modules/capacity_service.md)
- [config](../modules/config.md)
- [services_work_metrics](../modules/services_work_metrics.md)

## Behavior

This workflow starts at `capacity_service.CapacityService._overallocation_context`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
