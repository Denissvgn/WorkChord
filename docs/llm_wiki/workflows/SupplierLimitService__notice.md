# SupplierLimitService__notice

**Entry point:** `supplier_limit_service.SupplierLimitService._notice`
**Modules involved:** [models_supplier_quota](../modules/models_supplier_quota.md), [outbound_webhook_service](../modules/outbound_webhook_service.md), [supplier_limit_service](../modules/supplier_limit_service.md), [supplier_quota_service](../modules/supplier_quota_service.md)

> Record and send a notice once per window instance and limit. Call under the account lock.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `models_supplier_quota.SupplierLimitNotice`
2. `supplier_quota_service._json`
3. `outbound_webhook_service.emit_outbound_webhook_event`
4. `supplier_quota_service._json`

## Touches

- [models_supplier_quota](../modules/models_supplier_quota.md)
- [outbound_webhook_service](../modules/outbound_webhook_service.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)

## Behavior

This workflow starts at `supplier_limit_service.SupplierLimitService._notice`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
