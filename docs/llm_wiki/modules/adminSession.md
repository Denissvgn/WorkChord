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
    n3["frontend/src/components/team/TeamProfileManager.test.tsx"]
    n4["frontend/src/features/identity/identityService.ts"]
    n5["frontend/src/pages/destinationEmptyStates.test.tsx"]
    n6["frontend/src/pages/TeamPage.test.tsx"]
    n7["frontend/src/pages/TeamPage.transport.test.tsx"]
    n8["frontend/src/test/adminSession.ts"]
    n9["frontend/src/test/identityFixtures.ts"]
    n10["frontend/src/test/renderWithProviders.tsx"]
    n0 --> n8
    n0 --> n10
    n1 --> n8
    n1 --> n10
    n2 --> n4
    n2 --> n8
    n2 --> n9
    n2 --> n10
    n3 --> n8
    n3 --> n9
    n3 --> n10
    n5 --> n4
    n5 --> n8
    n5 --> n10
    n6 --> n4
    n6 --> n8
    n6 --> n9
    n6 --> n10
    n7 --> n8
    n7 --> n10
    n8 --> n4
    n8 --> n9
    n9 --> n4
    n10 --> n4
    n10 --> n8
    click n0 "../modules/identityBanners.test.md"
    click n1 "../modules/shellViewport.test.md"
    click n2 "../modules/AgentModelAdministration.test.md"
    click n3 "../modules/TeamProfileManager.test.md"
    click n4 "../modules/identityService.md"
    click n5 "../modules/destinationEmptyStates.test.md"
    click n6 "../modules/TeamPage.test.md"
    click n7 "../modules/TeamPage.transport.test.md"
    click n8 "../modules/adminSession.md"
    click n9 "../modules/identityFixtures.md"
    click n10 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [identityBanners.test](../modules/identityBanners.test.md) |
| Inbound | [shellViewport.test](../modules/shellViewport.test.md) |
| Inbound | [AgentModelAdministration.test](../modules/AgentModelAdministration.test.md) |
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
