# IdentityService_actor_context

**Entry point:** `identity_service.IdentityService.actor_context`
**Modules involved:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [identity_service](../modules/identity_service.md), [models_identity](../modules/models_identity.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `app_authority.Authority`
3. `config.get_settings`
4. `models_identity.Principal`
5. `app_authority.AuthorityError`

## Touches

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)

## Behavior

This workflow starts at `identity_service.IdentityService.actor_context`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
