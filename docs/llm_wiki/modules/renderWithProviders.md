# renderWithProviders Module

**Path:** `frontend/src/test/renderWithProviders.tsx`

## Description

_Auto-generated from `frontend/src/test/renderWithProviders.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../components/feedback/ToastProvider` | `ToastProvider` | — | compiler-dependent |
| `../features/identity/identityContext` | `IdentityContext` | — | compiler-dependent |
| `../features/identity/identityService` | `WorkspaceIdentity` | Declaration | erased |
| `../i18n/i18n` | — | — | present |
| `./adminSession` | `testAdminIdentity` | — | compiler-dependent |
| `@tanstack/react-query` | `QueryClient`, `QueryClientProvider` | — | compiler-dependent |
| `@testing-library/react` | `RenderOptions` | Specifier | compiler-dependent |
| `@testing-library/react` | `render` | — | compiler-dependent |
| `@testing-library/user-event` | `userEvent` | — | compiler-dependent |
| `react` | `ReactElement`, `ReactNode` | Declaration | erased |
| `react-router-dom` | `RouteObject` | Specifier | compiler-dependent |
| `react-router-dom` | `createMemoryRouter`, `MemoryRouter`, `RouterProvider` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `createTestQueryClient`, `renderWithDataRouter`, `renderWithProviders` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/test/renderWithProviders.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/renderWithProviders.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (164) |
| Outbound | `frontend` (5) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 5 | 0 |

> All 169 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [RenderWithProvidersOptions](../entities/RenderWithProvidersOptions.md) | Interface | 23 | `Omit<RenderOptions, 'wrapper'>` | — |
| [RenderWithDataRouterOptions](../entities/RenderWithDataRouterOptions.md) | Interface | 64 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `createTestQueryClient` | `()` | — | — |
| `renderWithProviders` | <pre><code>&#40;ui&#58; ReactElement&#44; &#123;&#10;        initialEntries &#61; &#91;&#39;&#47;&#39;&#93;&#44;&#10;        queryClient &#61; createTestQueryClient&#40;&#41;&#44;&#10;        identity &#61; testAdminIdentity&#40;&#41; &#63;&#63; undefined&#44;&#10;        refreshIdentity &#61; &#40;&#41; &#61;&#62; undefined&#44;&#10;        &#46;&#46;&#46;renderOptions&#10;    &#125;&#58; RenderWithProvidersOptions &#61; &#123;&#125;&#41;</code></pre> | — | — |
| `renderWithDataRouter` | <pre><code>&#40;routes&#58; RouteObject&#91;&#93;&#44; &#123;&#10;        initialEntries &#61; &#91;&#39;&#47;&#39;&#93;&#44;&#10;        queryClient &#61; createTestQueryClient&#40;&#41;&#44;&#10;    &#125;&#58; RenderWithDataRouterOptions &#61; &#123;&#125;&#41;</code></pre> | — | Like renderWithProviders, but inside a data router (createMemoryRouter), the way the app runs. |
