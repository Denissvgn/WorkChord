# IdentityProvider Module

**Path:** `frontend/src/features/identity/IdentityProvider.tsx`

## Description

_Auto-generated from `frontend/src/features/identity/IdentityProvider.tsx`._

The web shell exposes managed identity, profile and access state. Work queries are partitioned by principal and grants, cleared across account changes, and periodically refreshed. Expiry retains a same-account draft; a task editor provides a reachable sign-in path even when a modal covers the shell. Explicit logout clears private drafts, credentials and work caches before document navigation. A validated native connection request stays on its consent route to support a different browser account; ordinary or invalid routes return to the homepage.

The workspace factory owns both query freshness and planning invalidation. Account or grant replacement disposes subscriptions and cancels old work requests before clearing that cache; the outer identity client does not install duplicate work policies.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../components/common/Button` | `Button` | — | compiler-dependent |
| `../../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../../services/api` | `setSessionIntegrity`, `IDENTITY_EXPIRED_EVENT` | — | compiler-dependent |
| `../../services/stepUp` | `ELEVATION_COMPLETE_PATH` | — | compiler-dependent |
| `../../utils/agentAccess` | `AgentApiKeyChange` | Specifier | compiler-dependent |
| `../../utils/agentAccess` | `AGENT_API_KEY_CHANGED_EVENT`, `clearAgentApiKey` | — | compiler-dependent |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../../utils/sessionMode` | `setAgentAdminSessionMode` | — | compiler-dependent |
| `../MutationSuccessFeedback` | `MutationSuccessFeedback` | — | compiler-dependent |
| `../scope/scopeStore` | `useScopeStore` | — | compiler-dependent |
| `../workspaceQueryPolicy` | `createWorkspaceQueryClient`, `installWorkspaceQueryPolicy` | — | compiler-dependent |
| `./ElevationComplete` | `ElevationComplete` | — | compiler-dependent |
| `./IdentityBanners` | `IdentityBanners` | — | compiler-dependent |
| `./StepUpPrompt` | `StepUpPrompt` | — | compiler-dependent |
| `./identityContext` | `IdentityContext` | — | compiler-dependent |
| `./identityService` | `WorkspaceIdentity` | Declaration | erased |
| `./identityService` | `identityService` | — | compiler-dependent |
| `@tanstack/react-query` | `QueryClientProvider`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `lucide-react` | `LogIn` | — | compiler-dependent |
| `react` | `ReactNode` | Declaration | erased |
| `react` | `useCallback`, `useEffect`, `useMemo`, `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `useLocation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `IdentityProvider` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/features/identity/IdentityProvider.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/IdentityProvider.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (7) |
| Outbound | `frontend` (15) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 5 | 0 |

> All 22 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `IdentityProvider` | `({ children, navigateAfterSignOut = target => window.location.assign(target) }: { children: ReactNode; navigateAfterSignOut?: (target: string) => void })` | — | — |
