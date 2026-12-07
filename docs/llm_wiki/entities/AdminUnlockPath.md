# AdminUnlockPath

**Location:** `frontend/src/features/identity/adminUnlockPath.ts:11`
**Kind:** Type alias
**Bases:** —
**Module:** [adminUnlockPath](../modules/adminUnlockPath.md)
**Target:**

```typescript
'local_code' | 'sign_in' | 'none'
```

## Description

How a session could turn the admin view on, as the server's own answer allows it.
- `local_code`: a trusted-local browser, confirmed with a code from the server.
- `sign_in`: the session ended; signing in again restores it.
- `none`: nothing a person can press here would succeed (not an admin, a read-only session,
  or the view is already on). The explanation says who can change that.

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AdminUnlockPath (frontend/src/features/identity/adminUnlockPath.ts)"]
    n1["useAdminUnlockPath (frontend/src/features/identity/adminUnlockPath.ts)"]
    n1 --> n0
    click n0 "../modules/adminUnlockPath.md"
    click n1 "../modules/adminUnlockPath.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [adminUnlockPath](../modules/adminUnlockPath.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `useAdminUnlockPath` | type_reference | [adminUnlockPath](../modules/adminUnlockPath.md) | — |
