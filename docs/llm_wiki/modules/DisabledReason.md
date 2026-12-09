# DisabledReason Module

**Path:** `frontend/src/components/common/DisabledReason.tsx`

## Description

_Auto-generated from `frontend/src/components/common/DisabledReason.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `clsx` | `clsx` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `DisabledReason` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/common/DisabledReason.tsx"]
    n0 --> n1
    click n1 "../modules/DisabledReason.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (21) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

> All 21 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `DisabledReason` | `({ reason, className, id }: { reason?: string \| null \| false; className?: string; id?: string })` | — | Says, next to a disabled button, what would enable it. Renders nothing when there is no reason. |
