# identityFixtures Module

**Path:** `frontend/src/test/identityFixtures.ts`

## Description

_Auto-generated from `frontend/src/test/identityFixtures.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../features/identity/identityService` | `WorkspaceIdentity` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `adminIdentity`, `confirmedLocalIdentity`, `localIdentity`, `memberIdentity`, `ownerIdentity` |
| Constants | `base` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/test/identityFixtures.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/identityFixtures.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (44) |
| Outbound | `frontend` (1) |

> All 45 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `adminIdentity` | `(overrides: Partial<WorkspaceIdentity> = {}) -> WorkspaceIdentity` | — | A signed-in workspace admin whose elevation has expired or never began. |
| `ownerIdentity` | `(overrides: Partial<WorkspaceIdentity> = {}) -> WorkspaceIdentity` | — | A signed-in workspace owner. |
| `memberIdentity` | `(overrides: Partial<WorkspaceIdentity> = {}) -> WorkspaceIdentity` | — | A signed-in member without the admin capability. |
| `localIdentity` | `(overrides: Partial<WorkspaceIdentity> = {}) -> WorkspaceIdentity` | — | A trusted-local browser that has not been confirmed with a server code. |
| `confirmedLocalIdentity` | `(overrides: Partial<WorkspaceIdentity> = {}) -> WorkspaceIdentity` | — | A trusted-local browser confirmed with a server code. |
