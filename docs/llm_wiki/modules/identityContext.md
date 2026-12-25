# identityContext Module

**Path:** `frontend/src/features/identity/identityContext.ts`

## Description

_Auto-generated from `frontend/src/features/identity/identityContext.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./identityService` | `WorkspaceIdentity` | Declaration | erased |
| `react` | `createContext`, `useContext`, `useLayoutEffect` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `IdentityBannerState`, `IdentityContext`, `useClaimIdentityBanners`, `useIdentity` |
| Constants | `IdentityContext` |
| Module calls | `IdentityContext = createContext` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/features/identity/identityContext.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/identityContext.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (63) |
| Outbound | `frontend` (1) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

> All 64 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [IdentityBannerState](../entities/IdentityBannerState.md) | Type alias | 5 | <pre><code>&#123;&#10;    expired&#58; boolean&#59;&#10;    error&#58; string &#124; null&#59;&#10;    membershipMissing&#58; boolean&#59;&#10;    signInHref&#58; string&#59;&#10;&#125;</code></pre> | What the identity banners show: the session ended, a sign-out failed, or a sign-in without any access. |
| [IdentityContextValue](../entities/IdentityContextValue.md) | Type alias | 12 | <pre><code>&#123;&#10;    identity&#58; WorkspaceIdentity &#124; undefined&#59;&#10;    refresh&#58; &#40;&#41; &#61;&#62; void&#59;&#10;    signOut&#58; &#40;&#41; &#61;&#62; Promise&#60;void&#62;&#59;&#10;    banners&#63;&#58; IdentityBannerState&#59;&#10;    &#47;&#42;&#42; Records the first&#45;visit decision across workspace cache rebuilds and returns true only the first time&#46; &#42;&#47;&#10;    tryDecideFirstRunLanding&#63;&#58; &#40;&#41; &#61;&#62; boolean&#59;&#10;    &#47;&#42;&#42; A page layout that shows the banners itself claims them&#59; the provider then stops showing its own copy&#46; &#42;&#47;&#10;    claimBanners&#63;&#58; &#40;&#41; &#61;&#62; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;</code></pre> | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useIdentity` | `()` | — | — |
| `useClaimIdentityBanners` | `()` | — | Called by the app shell: while it is mounted, the banners belong to its main area. |
