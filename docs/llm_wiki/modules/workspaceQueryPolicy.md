# workspaceQueryPolicy Module

**Path:** `frontend/src/features/workspaceQueryPolicy.ts`

## Description

Creates the identity/access-scoped workspace client and installs both shared work freshness and planning navigation invalidation on that client. Disposal unsubscribes both listeners, cancels pending requests and clears the old cache, preventing old-account responses from entering replacement access state. The outer shell client retains identity ownership without duplicate work-policy registration.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./planningMasters/planningNavigationInvalidation` | `installPlanningNavigationInvalidation` | — | compiler-dependent |
| `./workQueryFreshness` | `installWorkFreshness` | — | compiler-dependent |
| `@tanstack/react-query` | `QueryClient` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `createWorkspaceQueryClient`, `installWorkspaceQueryPolicy` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/capacity/QuotaReading.test.tsx"]
    n1["frontend/src/features/identity/IdentityProvider.tsx"]
    n2["frontend/src/features/planningMasters/planningNavigationInvalidation.ts"]
    n3["frontend/src/features/useLiveWindow.test.tsx"]
    n4["frontend/src/features/workQueryFreshness.ts"]
    n5["frontend/src/features/workspaceQueryPolicy.test.ts"]
    n6["frontend/src/features/workspaceQueryPolicy.ts"]
    n0 --> n6
    n1 --> n6
    n3 --> n6
    n5 --> n4
    n5 --> n6
    n6 --> n2
    n6 --> n4
    click n0 "../modules/QuotaReading.test.md"
    click n1 "../modules/IdentityProvider.md"
    click n2 "../modules/planningNavigationInvalidation.md"
    click n3 "../modules/useLiveWindow.test.md"
    click n4 "../modules/workQueryFreshness.md"
    click n5 "../modules/workspaceQueryPolicy.test.md"
    click n6 "../modules/workspaceQueryPolicy.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [QuotaReading.test](../modules/QuotaReading.test.md) |
| Inbound | [IdentityProvider](../modules/IdentityProvider.md) |
| Inbound | [useLiveWindow.test](../modules/useLiveWindow.test.md) |
| Inbound | [workspaceQueryPolicy.test](../modules/workspaceQueryPolicy.test.md) |
| Outbound | [planningNavigationInvalidation](../modules/planningNavigationInvalidation.md) |
| Outbound | [workQueryFreshness](../modules/workQueryFreshness.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `createWorkspaceQueryClient` | `(accessKey: string)` | — | — |
| `installWorkspaceQueryPolicy` | `(client: QueryClient)` | — | — |
