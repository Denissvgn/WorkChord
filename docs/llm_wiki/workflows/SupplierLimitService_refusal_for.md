# SupplierLimitService_refusal_for

**Entry point:** `supplier_limit_service.SupplierLimitService.refusal_for`
**Modules involved:** [app_authority](../modules/app_authority.md), [quota_coverage](../modules/quota_coverage.md), [supplier_limit_service](../modules/supplier_limit_service.md), [supplier_quota_service](../modules/supplier_quota_service.md), [time](../modules/time.md)

> Why no work may be handed to this agent now, as a refusal, or None. Reserves nothing.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.as_utc`
2. `time.utc_now`
3. `app_authority.internal_authority`
4. `quota_coverage.resolve_coverage`
5. `supplier_quota_service._amount`

## Touches

- [app_authority](../modules/app_authority.md)
- [quota_coverage](../modules/quota_coverage.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `supplier_limit_service.SupplierLimitService.refusal_for`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
