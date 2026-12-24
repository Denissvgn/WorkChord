# IdentityContextValue

**Location:** `frontend/src/features/identity/identityContext.ts:12`
**Kind:** Type alias
**Bases:** —
**Module:** [identityContext](../modules/identityContext.md)
**Target:**

```typescript
{
    identity: WorkspaceIdentity | undefined;
    refresh: () => void;
    signOut: () => Promise<void>;
    banners?: IdentityBannerState;
    /** Records the first-visit decision across workspace cache rebuilds and returns true only the first time. */
    tryDecideFirstRunLanding?: () => boolean;
    /** A page layout that shows the banners itself claims them; the provider then stops showing its own copy. */
    claimBanners?: () => () => void;
}
```

## Description

_Auto-generated from `IdentityContextValue` in `frontend/src/features/identity/identityContext.ts`._

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [identityContext](../modules/identityContext.md) | 0 | — |
