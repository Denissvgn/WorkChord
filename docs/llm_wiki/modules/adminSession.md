# adminSession Module

**Path:** `frontend/src/test/adminSession.ts`

## Description

_Auto-generated from `frontend/src/test/adminSession.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../features/identity/identityService` | `WorkspaceIdentity` | Declaration | erased |
| `./identityFixtures` | `confirmedLocalIdentity` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `grantTestAdmin`, `revokeTestAdmin`, `setTestIdentity`, `testAdminIdentity` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/layout/identityBanners.test.tsx"]
    n1["frontend/src/components/layout/shellViewport.test.tsx"]
    n2["frontend/src/components/team/AgentModelAdministration.test.tsx"]
    n3["frontend/src/components/team/TaskModelPicker.test.tsx"]
    n4["frontend/src/components/team/TeamProfileManager.test.tsx"]
    n5["frontend/src/features/identity/identityService.ts"]
    n6["frontend/src/pages/destinationEmptyStates.test.tsx"]
    n7["frontend/src/pages/TeamPage.test.tsx"]
    n8["frontend/src/pages/TeamPage.transport.test.tsx"]
    n9["frontend/src/test/adminSession.ts"]
    n10["frontend/src/test/identityFixtures.ts"]
    n11["frontend/src/test/renderWithProviders.tsx"]
    n0 --> n9
    n0 --> n11
    n1 --> n9
    n1 --> n11
    n2 --> n5
    n2 --> n9
    n2 --> n10
    n2 --> n11
    n3 --> n9
    n3 --> n11
    n4 --> n9
    n4 --> n10
    n4 --> n11
    n6 --> n5
    n6 --> n9
    n6 --> n11
    n7 --> n5
    n7 --> n9
    n7 --> n10
    n7 --> n11
    n8 --> n9
    n8 --> n11
    n9 --> n5
    n9 --> n10
    n10 --> n5
    n11 --> n5
    n11 --> n9
    click n0 "../modules/identityBanners.test.md"
    click n1 "../modules/shellViewport.test.md"
    click n2 "../modules/AgentModelAdministration.test.md"
    click n3 "../modules/TaskModelPicker.test.md"
    click n4 "../modules/TeamProfileManager.test.md"
    click n5 "../modules/identityService.md"
    click n6 "../modules/destinationEmptyStates.test.md"
    click n7 "../modules/TeamPage.test.md"
    click n8 "../modules/TeamPage.transport.test.md"
    click n9 "../modules/adminSession.md"
    click n10 "../modules/identityFixtures.md"
    click n11 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [identityBanners.test](../modules/identityBanners.test.md) |
| Inbound | [shellViewport.test](../modules/shellViewport.test.md) |
| Inbound | [AgentModelAdministration.test](../modules/AgentModelAdministration.test.md) |
| Inbound | [TaskModelPicker.test](../modules/TaskModelPicker.test.md) |
| Inbound | [TeamProfileManager.test](../modules/TeamProfileManager.test.md) |
| Inbound | [destinationEmptyStates.test](../modules/destinationEmptyStates.test.md) |
| Inbound | [TeamPage.test](../modules/TeamPage.test.md) |
| Inbound | [TeamPage.transport.test](../modules/TeamPage.transport.test.md) |
| Inbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `grantTestAdmin` | `(identity: WorkspaceIdentity = confirmedLocalIdentity())` | — | Makes `renderWithProviders` supply an admin session to everything it renders, the way the |
| `revokeTestAdmin` | `()` | — | — |
| `testAdminIdentity` | `()` | — | — |
| `setTestIdentity` | `(identity: WorkspaceIdentity \| null)` | — | Supplies any identity (for example a locked trusted-local browser) as the default for `renderWithProviders`. |
