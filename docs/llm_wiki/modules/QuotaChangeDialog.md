# QuotaChangeDialog Module

**Path:** `frontend/src/components/team/QuotaChangeDialog.tsx`

## Description

_Auto-generated from `frontend/src/components/team/QuotaChangeDialog.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/Modal` | `Modal` | — | compiler-dependent |
| `react` | `FormEvent` | Specifier | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `QuotaChange`, `QuotaChangeDialog` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/Input.tsx"]
    n2["frontend/src/components/common/Modal.tsx"]
    n3["frontend/src/components/team/QuotaChangeDialog.tsx"]
    n4["frontend/src/components/team/QuotaCostLimits.tsx"]
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n4 --> n0
    n4 --> n1
    n4 --> n3
    click n0 "../modules/Button.md"
    click n1 "../modules/Input.md"
    click n2 "../modules/Modal.md"
    click n3 "../modules/QuotaChangeDialog.md"
    click n4 "../modules/QuotaCostLimits.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [QuotaCostLimits](../modules/QuotaCostLimits.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Input](../modules/Input.md) |
| Outbound | [Modal](../modules/Modal.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [QuotaChange](../entities/QuotaChange.md) | Interface | 7 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `QuotaChangeDialog` | <pre><code>&#40;&#123;&#10;    change&#44; busy&#44; onCancel&#44; onConfirm&#44;&#10;&#125;&#58; &#123;&#10;    change&#58; QuotaChange &#124; null&#59;&#10;    busy&#58; boolean&#59;&#10;    onCancel&#58; &#40;&#41; &#61;&#62; void&#59;&#10;    onConfirm&#58; &#40;reason&#58; string&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | The confirmation for a cost limit change. It names the old and new amounts, asks for the reason a raise |
