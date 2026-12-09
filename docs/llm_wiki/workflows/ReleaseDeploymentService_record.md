# ReleaseDeploymentService_record

**Entry point:** `release_deployment_service.ReleaseDeploymentService.record`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [models_release](../modules/models_release.md), [release_deployment_service](../modules/release_deployment_service.md)

> Record one deployment, or return the one already recorded for it.

Returns None when the release is not in the project or not visible.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.require_project`
2. `models_release.ReleaseDeployment`
3. `commands.commit_or_flush`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [models_release](../modules/models_release.md)
- [release_deployment_service](../modules/release_deployment_service.md)

## Behavior

This workflow starts at `release_deployment_service.ReleaseDeploymentService.record`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
