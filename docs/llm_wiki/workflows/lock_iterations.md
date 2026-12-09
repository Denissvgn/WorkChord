# lock_iterations

**Entry point:** `commands.lock_iterations`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [mutation_versions](../modules/mutation_versions.md), [not_found](../modules/not_found.md)

> Acquire aggregate locks in ascending ID order, then task locks in ascending ID order.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `mutation_versions.require_mutation_revision`
2. `not_found.NotFoundError`
3. `app_authority.internal_authority`
4. `app_authority.AuthorityError`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [mutation_versions](../modules/mutation_versions.md)
- [not_found](../modules/not_found.md)

## Behavior

This workflow starts at `commands.lock_iterations`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
