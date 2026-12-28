# LabelLookupNotice Module

**Path:** `frontend/src/components/labels/LabelLookupNotice.tsx`

## Description

_Auto-generated from `frontend/src/components/labels/LabelLookupNotice.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../feedback/QueryState` | `QueryErrorState` | — | compiler-dependent |
| `react` | `ComponentProps` | Specifier | compiler-dependent |
| `react` | `useLayoutEffect`, `useRef` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `LabelLookupNotice` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/feedback/QueryState.tsx"]
    n1["frontend/src/components/labels/LabelLookupNotice.tsx"]
    n2["frontend/src/components/labels/LabelSelector.tsx"]
    n3["frontend/src/components/tasks/TaskLabelNotice.tsx"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    n3 --> n1
    click n0 "../modules/QueryState.md"
    click n1 "../modules/LabelLookupNotice.md"
    click n2 "../modules/LabelSelector.md"
    click n3 "../modules/TaskLabelNotice.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [LabelSelector](../modules/LabelSelector.md) |
| Inbound | [TaskLabelNotice](../modules/TaskLabelNotice.md) |
| Outbound | [QueryState](../modules/QueryState.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [LabelLookupNoticeProps](../entities/LabelLookupNoticeProps.md) | Type alias | 4 | <pre><code>ComponentProps&#60;typeof QueryErrorState&#62; &#38; &#123;&#10;    &#47;&#42;&#42; Called while the notice leaves with the focus in it&#44; so that its owner can place the focus&#46; &#42;&#47;&#10;    onLeaveWithFocus&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;</code></pre> | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `LabelLookupNotice` | `({ onLeaveWithFocus, ...state }: LabelLookupNoticeProps)` | — | A failed label lookup: the shared error state, whose Retry stays in place and focused while it reads. |
