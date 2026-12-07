# init_db

**Entry point:** `database.init_db`
**Modules involved:** [app_database](../modules/app_database.md), [config](../modules/config.md), [demo_mode](../modules/demo_mode.md), [upgrade_service](../modules/upgrade_service.md)

> Verify the database schema is Alembic-current before serving traffic.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `upgrade_service.assert_database_current`
2. `config.get_settings`
3. `demo_mode.assert_demo_database`

## Touches

- [app_database](../modules/app_database.md)
- [config](../modules/config.md)
- [demo_mode](../modules/demo_mode.md)
- [upgrade_service](../modules/upgrade_service.md)

## Behavior

This workflow starts at `database.init_db`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
