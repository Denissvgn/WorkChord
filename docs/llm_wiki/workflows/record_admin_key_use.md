# record_admin_key_use

**Entry point:** `admin_key_usage.record_admin_key_use`
**Modules involved:** [admin_key_usage](../modules/admin_key_usage.md), [app_authority](../modules/app_authority.md), [config](../modules/config.md), [time](../modules/time.md)

> Note a request made with a valid static key, throttled.

Called while the request's credentials are resolved, before the request
changes anything, and committed at once so the record stands even when the
request itself is later refused. Nothing is written while a deployment
write fence is active.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `config.get_settings`
2. `time.utc_now`
3. `app_authority.internal_authority`

## Touches

- [admin_key_usage](../modules/admin_key_usage.md)
- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `admin_key_usage.record_admin_key_use`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
