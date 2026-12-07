# step_up_refusal

**Entry point:** `http_authority.step_up_refusal`
**Modules involved:** [authority](../modules/authority.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), [identity_service](../modules/identity_service.md)

> The refusal for a sensitive write without a live elevation, naming how to get one.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `authority.AuthorityError`
2. `config.get_settings`
3. `config.get_settings`
4. `identity_service.safe_return_path`
5. `authority.AuthorityError`
6. `config.get_settings`

## Touches

- [authority](../modules/authority.md)
- [config](../modules/config.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)

## Behavior

Builds the `step_up_required` refusal for a sensitive admin write sent without a live elevation. A trusted-local caller is told to confirm with a local admin code and receives `local_confirm_url`. A signed-in admin receives `elevate_url`, pointing at `/auth/elevate` with a `return_to` of the page it came from when the Referer belongs to this server or an allowed origin, else `/`. Sensitive writes are the routes listed in `STEP_UP_ROUTES` (workspace and principal administration, runtime, email and webhook settings, team setup apply and identity acknowledgement, actor writes, snapshot restore, iteration import, seed keys); the admin key and agent keys are not sessions and are never asked.
