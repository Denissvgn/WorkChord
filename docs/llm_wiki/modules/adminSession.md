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
    n0["frontend/src/components/team/AgentModelAdministration.test.tsx"]
    n1["frontend/src/components/team/TeamProfileManager.test.tsx"]
    n2["frontend/src/features/identity/identityService.ts"]
    n3["frontend/src/pages/destinationEmptyStates.test.tsx"]
    n4["frontend/src/pages/TeamPage.test.tsx"]
    n5["frontend/src/pages/TeamPage.transport.test.tsx"]
    n6["frontend/src/test/adminSession.ts"]
    n7["frontend/src/test/identityFixtures.ts"]
    n8["frontend/src/test/renderWithProviders.tsx"]
    n0 --> n2
    n0 --> n6
    n0 --> n7
    n0 --> n8
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n3 --> n2
    n3 --> n6
    n3 --> n8
    n4 --> n2
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n5 --> n6
    n5 --> n8
    n6 --> n2
    n6 --> n7
    n7 --> n2
    n8 --> n2
    n8 --> n6
    click n0 "../modules/AgentModelAdministration.test.md"
    click n1 "../modules/TeamProfileManager.test.md"
    click n2 "../modules/identityService.md"
    click n3 "../modules/destinationEmptyStates.test.md"
    click n4 "../modules/TeamPage.test.md"
    click n5 "../modules/TeamPage.transport.test.md"
    click n6 "../modules/adminSession.md"
    click n7 "../modules/identityFixtures.md"
    click n8 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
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
