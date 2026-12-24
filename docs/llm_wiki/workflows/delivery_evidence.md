# delivery_evidence

**Entry point:** `delivery_evidence.delivery_evidence`
**Modules involved:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md), [services_delivery_evidence](../modules/services_delivery_evidence.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `accepted_prerequisites.awaiting_merge_approvals`
2. `schemas_delivery_evidence.DeliveryMerge`
3. `schemas_delivery_evidence.DeliveryChecks`
4. `schemas_delivery_evidence.DeliveryDeployment`
5. `schemas_delivery_evidence.DeliveryEvidence`
6. `schemas_delivery_evidence.DeliverySubmission`
7. `time.as_utc`

## Touches

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md)
- [services_delivery_evidence](../modules/services_delivery_evidence.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `delivery_evidence.delivery_evidence`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
