# readiness_check

**Entry point:** `main.readiness_check`
**Modules involved:** [app_main](../modules/app_main.md), [config](../modules/config.md), [observability](../modules/observability.md), [session_service](../modules/session_service.md)

> Fail when the database is unavailable or not at packaged Alembic head.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `observability.readiness_snapshot`
2. `config.get_settings`
3. `session_service.untrusted_proxy_warnings`

## Touches

- [app_main](../modules/app_main.md)
- [config](../modules/config.md)
- [observability](../modules/observability.md)
- [session_service](../modules/session_service.md)

## Behavior

This workflow starts at `main.readiness_check`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
