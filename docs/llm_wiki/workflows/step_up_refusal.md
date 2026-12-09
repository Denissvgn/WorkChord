# step_up_refusal

**Entry point:** `http_authority.step_up_refusal`
**Modules involved:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), [identity_service](../modules/identity_service.md)

> The refusal for a sensitive write without a live elevation, naming how to get one.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.AuthorityError`
2. `config.get_settings`
3. `config.get_settings`
4. `identity_service.safe_return_path`
5. `app_authority.AuthorityError`
6. `config.get_settings`

## Touches

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)

## Behavior

This workflow starts at `http_authority.step_up_refusal`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
