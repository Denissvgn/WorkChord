# adminState Module

**Path:** `frontend/src/features/identity/adminState.ts`

## Description

_Auto-generated from `frontend/src/features/identity/adminState.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./identityService` | `WorkspaceIdentity` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `isAdminIdentity` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/AgentModelAdministration.test.tsx"]
    n1["frontend/src/features/identity/adminState.ts"]
    n2["frontend/src/features/identity/adminUnlockPath.ts"]
    n3["frontend/src/features/identity/identityService.ts"]
    n4["frontend/src/hooks/useAdminAccess.ts"]
    n0 --> n1
    n0 --> n3
    n1 --> n3
    n2 --> n1
    n4 --> n1
    click n0 "../modules/AgentModelAdministration.test.md"
    click n1 "../modules/adminState.md"
    click n2 "../modules/adminUnlockPath.md"
    click n3 "../modules/identityService.md"
    click n4 "../modules/useAdminAccess.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentModelAdministration.test](../modules/AgentModelAdministration.test.md) |
| Inbound | [adminUnlockPath](../modules/adminUnlockPath.md) |
| Inbound | [useAdminAccess](../modules/useAdminAccess.md) |
| Outbound | [identityService](../modules/identityService.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `isAdminIdentity` | `(identity: WorkspaceIdentity \| undefined)` | — | Whether this session holds the admin view. The server's own answer (`admin` on the identity) is |
