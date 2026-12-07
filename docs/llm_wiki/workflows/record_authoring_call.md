# record_authoring_call

**Entry point:** `llm._record_authoring_call`
**Modules involved:** [authority](../modules/authority.md), [identity_service](../modules/identity_service.md), [models_identity](../modules/models_identity.md), [routers_llm](../modules/routers_llm.md)

> Audit one authoring call under the caller, then end the transaction before the slow provider call.

Whatever the route computed in its transaction (explain-schedule runs the
scheduler) is rolled back first; only the audit row is kept.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `identity_service.acting_principal_id`
2. `authority.internal_authority`
3. `models_identity.CommandAudit`

## Touches

- [authority](../modules/authority.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [routers_llm](../modules/routers_llm.md)

## Behavior

This workflow starts at `llm._record_authoring_call`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
