# Setup_owns

**Entry point:** `iteration_delivery.Setup.owns`
**Modules involved:** [iteration_delivery](../modules/iteration_delivery.md), [iteration_profiles](../modules/iteration_profiles.md), [iteration_publish](../modules/iteration_publish.md), [iteration_release](../modules/iteration_release.md)

> Whether a delivery or release journal belongs to this instance, project and repository.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_release.scope`
2. `iteration_profiles._service_origin`
3. `iteration_publish._endpoint`

## Touches

- [iteration_delivery](../modules/iteration_delivery.md)
- [iteration_profiles](../modules/iteration_profiles.md)
- [iteration_publish](../modules/iteration_publish.md)
- [iteration_release](../modules/iteration_release.md)

## Behavior

This workflow starts at `iteration_delivery.Setup.owns`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
