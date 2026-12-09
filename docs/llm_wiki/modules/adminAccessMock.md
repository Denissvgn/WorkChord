# adminAccessMock Module

**Path:** `frontend/src/test/adminAccessMock.ts`

## Description

_Auto-generated from `frontend/src/test/adminAccessMock.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../hooks/useAdminAccess` | `useAdminAccess`, `useKeylessReader` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `adminAccess`, `keylessReader` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/test/adminAccessMock.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/adminAccessMock.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (16) |
| Outbound | `frontend` (1) |

> All 17 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AdminAccess](../entities/AdminAccess.md) | Type alias | 3 | `ReturnType<typeof useAdminAccess>` | — |
| [KeylessReader](../entities/KeylessReader.md) | Type alias | 4 | `ReturnType<typeof useKeylessReader>` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `adminAccess` | `(overrides: Partial<AdminAccess> = {}) -> AdminAccess` | — | A typed return value for a mocked `useAdminAccess`. Without overrides it is a session without the admin view. |
| `keylessReader` | `(overrides: Partial<KeylessReader> = {}) -> KeylessReader` | — | A typed return value for a mocked `useKeylessReader`. Without overrides no settings or work views are readable. |
