# run_release

**Entry point:** `iteration_delivery._run_release`
**Modules involved:** [iteration_ci](../modules/iteration_ci.md), [iteration_delivery](../modules/iteration_delivery.md), [iteration_publish](../modules/iteration_publish.md), [iteration_release](../modules/iteration_release.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_publish._journal_lock`
2. `iteration_ci.load_json`
3. `iteration_release.new_journal`
4. `iteration_release.interrupted`
5. `iteration_release.Stop`
6. `iteration_release.continue_release`
7. `iteration_release.Context`
8. `iteration_release.LocalGit`
9. `iteration_release.status_view`

## Touches

- [iteration_ci](../modules/iteration_ci.md)
- [iteration_delivery](../modules/iteration_delivery.md)
- [iteration_publish](../modules/iteration_publish.md)
- [iteration_release](../modules/iteration_release.md)

## Behavior

This workflow starts at `iteration_delivery._run_release`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
