# TriagePage.views.test Module

**Path:** `frontend/src/pages/TriagePage.views.test.tsx`

## Description

_Auto-generated from `frontend/src/pages/TriagePage.views.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../components/feedback/ToastProvider` | `ToastProvider` | — | compiler-dependent |
| `../features/identity/identityContext` | `IdentityContext` | — | compiler-dependent |
| `../features/identity/identityService` | `WorkspaceIdentity` | Declaration | erased |
| `../features/workspaceQueryPolicy` | `createWorkspaceQueryClient`, `installWorkspaceQueryPolicy` | — | compiler-dependent |
| `../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../test/identityFixtures` | `confirmedLocalIdentity`, `localIdentity`, `memberIdentity` | — | compiler-dependent |
| `../test/pageChrome` | `expectPageChrome` | — | compiler-dependent |
| `../test/renderWithProviders` | `createTestQueryClient`, `renderWithDataRouter`, `renderWithProviders` | — | compiler-dependent |
| `../types/savedView` | `SavedView` | Declaration | erased |
| `../types/triage` | `TriageItem` | Declaration | erased |
| `./TriagePage` | `TriagePage` | — | compiler-dependent |
| `@tanstack/react-query` | `QueryClient`, `QueryClientProvider` | — | compiler-dependent |
| `@testing-library/react` | `act`, `fireEvent`, `render`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `@testing-library/user-event` | `userEvent` | — | compiler-dependent |
| `react` | `startTransition`, `StrictMode`, `useEffect`, `useReducer` | — | compiler-dependent |
| `react-router-dom` | `NavigateFunction` | Specifier | compiler-dependent |
| `react-router-dom` | `createBrowserRouter`, `Link`, `Route`, `RouterProvider`, `Routes`, `useLocation`, `useNavigate` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `api`, `LANGUAGES`, `TEXT`, `F0`, `stamp`, `builtIn`, `items`, `cleanups`, `draftKey` |
| Module calls | `api = hoisted`, `mock`, `builtIn = view`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/feedback/ToastProvider.tsx"]
    n1["frontend/src/features/identity/identityContext.ts"]
    n2["frontend/src/features/identity/identityService.ts"]
    n3["frontend/src/features/workspaceQueryPolicy.ts"]
    n4["frontend/src/i18n/i18n.ts"]
    n5["frontend/src/pages/TriagePage.tsx"]
    n6["frontend/src/pages/TriagePage.views.test.tsx"]
    n7["frontend/src/test/identityFixtures.ts"]
    n8["frontend/src/test/pageChrome.ts"]
    n9["frontend/src/test/renderWithProviders.tsx"]
    n10["frontend/src/types/savedView.ts"]
    n11["frontend/src/types/triage.ts"]
    n1 --> n2
    n5 --> n11
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n6 --> n5
    n6 --> n7
    n6 --> n8
    n6 --> n9
    n6 --> n10
    n6 --> n11
    n7 --> n2
    n9 --> n0
    n9 --> n1
    n9 --> n2
    n9 --> n4
    click n0 "../modules/ToastProvider.md"
    click n1 "../modules/identityContext.md"
    click n2 "../modules/identityService.md"
    click n3 "../modules/workspaceQueryPolicy.md"
    click n4 "../modules/i18n.md"
    click n5 "../modules/TriagePage.md"
    click n6 "../modules/TriagePage.views.test.md"
    click n7 "../modules/identityFixtures.md"
    click n8 "../modules/pageChrome.md"
    click n9 "../modules/renderWithProviders.md"
    click n10 "../modules/savedView.md"
    click n11 "../modules/types_triage.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [ToastProvider](../modules/ToastProvider.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [workspaceQueryPolicy](../modules/workspaceQueryPolicy.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [TriagePage](../modules/TriagePage.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [pageChrome](../modules/pageChrome.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [savedView](../modules/savedView.md) |
| Outbound | [types_triage](../modules/types_triage.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 6 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [OpenOptions](../entities/OpenOptions.md) | Interface | 209 | — | — |
| [Language](../entities/TriagePage.views.test_Language.md) | Type alias | 22 | `'en' \| 'ru'` | — |
| [User](../entities/TriagePage.views.test_User.md) | Type alias | 223 | `ReturnType<typeof open>['user']` | — |
