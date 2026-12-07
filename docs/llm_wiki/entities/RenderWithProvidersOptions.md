# RenderWithProvidersOptions

**Location:** `frontend/src/test/renderWithProviders.tsx:23`
**Kind:** Interface
**Bases:** `Omit<RenderOptions, 'wrapper'>`
**Module:** [renderWithProviders](../modules/renderWithProviders.md)

## Description

_Auto-generated from `RenderWithProvidersOptions` in `frontend/src/test/renderWithProviders.tsx`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `initialEntries` | `string[]` | No | — | — |
| `queryClient` | `QueryClient` | No | — | — |
| `identity` | `WorkspaceIdentity \| (() => WorkspaceIdentity)` | No | — | — |
| `refreshIdentity` | `() => void` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RenderWithProvidersOptions (frontend/src/test/renderWithProviders.tsx)"]
    n1["Omit#60;RenderOptions, 'wrapper'#62;"]
    n2["renderWithProviders (frontend/src/test/renderWithProviders.tsx)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/renderWithProviders.md"
    click n2 "../modules/renderWithProviders.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [renderWithProviders](../modules/renderWithProviders.md) | 0 | `identity`, `initialEntries`, `queryClient`, `refreshIdentity` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Omit<RenderOptions, 'wrapper'>` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `renderWithProviders` | type_reference | [renderWithProviders](../modules/renderWithProviders.md) | — |
