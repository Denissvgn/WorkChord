# useReadOnly Module

**Path:** `frontend/src/features/identity/useReadOnly.ts`

## Description

_Auto-generated from `frontend/src/features/identity/useReadOnly.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./identityContext` | `useIdentity` | — | compiler-dependent |
| `./identityService` | `WorkspaceIdentity` | Declaration | erased |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ReadOnlyState`, `isReadOnlySession`, `useReadOnly` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/features/identity/useReadOnly.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/useReadOnly.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (53) |
| Outbound | `frontend` (2) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

> All 55 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ReadOnlyState](../entities/ReadOnlyState.md) | Interface | 6 | — | Whether this browser session may change nothing, and the one reason a disabled control gives for it. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `isReadOnlySession` | `(identity: WorkspaceIdentity \| null \| undefined) -> boolean` | — | Whether the identity payload describes a read-only session. It mirrors the server, which treats any |
| `useReadOnly` | `() -> ReadOnlyState` | — | The one read-only signal for controls that change data. Read it where a control is drawn and pass |
