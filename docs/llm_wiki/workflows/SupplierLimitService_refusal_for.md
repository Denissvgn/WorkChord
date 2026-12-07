# SupplierLimitService_refusal_for

**Entry point:** `supplier_limit_service.SupplierLimitService.refusal_for`
**Modules involved:** [authority](../modules/authority.md), [supplier_limit_service](../modules/supplier_limit_service.md), [supplier_quota_service](../modules/supplier_quota_service.md), [time](../modules/time.md)

> Why no work may be handed to this agent now, as a refusal, or None. Reserves nothing.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.as_utc`
2. `time.utc_now`
3. `authority.internal_authority`
4. `supplier_quota_service._amount`

## Touches

- [authority](../modules/authority.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `supplier_limit_service.SupplierLimitService.refusal_for`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
