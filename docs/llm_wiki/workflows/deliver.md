# deliver

**Entry point:** `iteration_delivery.deliver`
**Modules involved:** [iteration_ci](../modules/iteration_ci.md), [iteration_coordinator](../modules/iteration_coordinator.md), [iteration_delivery](../modules/iteration_delivery.md), [iteration_publish](../modules/iteration_publish.md), [iteration_release](../modules/iteration_release.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_release.ReleaseWorkChord`
2. `iteration_publish.CoordinatorReadbackClient`
3. `iteration_publish.GitHubCli`
4. `iteration_release.ReleaseGitHub`
5. `iteration_ci.naming_files_beside`
6. `iteration_coordinator.utcnow`

## Touches

- [iteration_ci](../modules/iteration_ci.md)
- [iteration_coordinator](../modules/iteration_coordinator.md)
- [iteration_delivery](../modules/iteration_delivery.md)
- [iteration_publish](../modules/iteration_publish.md)
- [iteration_release](../modules/iteration_release.md)

## Behavior

This workflow starts at `iteration_delivery.deliver`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
