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
    n1["frontend/src/components/planning/PlanBlockersSection.test.tsx"]
    n2["frontend/src/components/tasks/TaskApprovalsPanel.test.tsx"]
    n3["frontend/src/features/identity/IdentityProvider.tsx"]
    n4["frontend/src/features/planningMasters/planningNavigationInvalidation.ts"]
    n5["frontend/src/features/useLiveWindow.test.tsx"]
    n6["frontend/src/features/workQueryFreshness.ts"]
    n7["frontend/src/features/workspaceQueryPolicy.test.ts"]
    n8["frontend/src/features/workspaceQueryPolicy.ts"]
    n9["frontend/src/pages/TriagePage.views.test.tsx"]
    n0 --> n8
    n1 --> n8
    n2 --> n8
    n3 --> n8
    n5 --> n8
    n7 --> n6
    n7 --> n8
    n8 --> n4
    n8 --> n6
    n9 --> n8
    click n0 "../modules/QuotaReading.test.md"
    click n1 "../modules/PlanBlockersSection.test.md"
    click n2 "../modules/TaskApprovalsPanel.test.md"
    click n3 "../modules/IdentityProvider.md"
    click n4 "../modules/planningNavigationInvalidation.md"
    click n5 "../modules/useLiveWindow.test.md"
    click n6 "../modules/workQueryFreshness.md"
    click n7 "../modules/workspaceQueryPolicy.test.md"
    click n8 "../modules/workspaceQueryPolicy.md"
    click n9 "../modules/TriagePage.views.test.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [QuotaReading.test](../modules/QuotaReading.test.md) |
| Inbound | [PlanBlockersSection.test](../modules/PlanBlockersSection.test.md) |
| Inbound | [TaskApprovalsPanel.test](../modules/TaskApprovalsPanel.test.md) |
| Inbound | [IdentityProvider](../modules/IdentityProvider.md) |
| Inbound | [useLiveWindow.test](../modules/useLiveWindow.test.md) |
| Inbound | [workspaceQueryPolicy.test](../modules/workspaceQueryPolicy.test.md) |
| Inbound | [TriagePage.views.test](../modules/TriagePage.views.test.md) |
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
