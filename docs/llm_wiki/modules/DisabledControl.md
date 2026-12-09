# DisabledControl Module

**Path:** `frontend/src/components/common/DisabledControl.tsx`

## Description

_Auto-generated from `frontend/src/components/common/DisabledControl.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./DisabledReason` | `DisabledReason` | — | compiler-dependent |
| `clsx` | `clsx` | — | compiler-dependent |
| `react` | `ReactNode` | Declaration | erased |
| `react` | `useId` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `DisabledControl`, `DisabledControlProps` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/common/DisabledControl.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/DisabledControl.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (49) |
| Outbound | `frontend` (1) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

> All 50 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [DisabledControlProps](../entities/DisabledControlProps.md) | Interface | 7 | — | What `DisabledControl` hands its control to spread onto the element that takes input. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `DisabledControl` | <pre><code>&#40;&#123; reason&#44; disabled &#61; false&#44; showReason &#61; false&#44; className&#44; children &#125;&#58; &#123;&#10;    reason&#63;&#58; string &#124; null&#59;&#10;    &#47;&#42;&#42; Disabled for a cause that needs no stated reason here&#44; such as a save in flight&#46; &#42;&#47;&#10;    disabled&#63;&#58; boolean&#59;&#10;    showReason&#63;&#58; boolean&#59;&#10;    &#47;&#42;&#42; Classes for the wrapper&#44; which is drawn only while a reason applies&#46; &#42;&#47;&#10;    className&#63;&#58; string&#59;&#10;    children&#58; &#40;props&#58; DisabledControlProps&#41; &#61;&#62; ReactNode&#59;&#10;&#125;&#41;</code></pre> | — | Wraps one control that a stated reason can make unavailable, such as a read-only session |
