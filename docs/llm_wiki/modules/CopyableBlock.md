# CopyableBlock Module

**Path:** `frontend/src/components/team/CopyableBlock.tsx`

## Description

A displayed block of non-secret text with a Copy button, built on `copyText`. The block names the artifact and the actor it belongs to in the button and in a status line, shows the result only for the exact text copied, and scrolls long lines inside its own box. Use it for any copy-ready snippet on the Team page; never for secrets.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../utils/copyText` | `copyText` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `lucide-react` | `Copy` | — | compiler-dependent |
| `react` | `useEffect`, `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `CopyableBlock` |
| Constants | `P` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/team/ConnectionSteps.tsx"]
    n2["frontend/src/components/team/CopyableBlock.tsx"]
    n3["frontend/src/components/team/PMHarnessPanel.tsx"]
    n4["frontend/src/utils/copyText.ts"]
    n1 --> n0
    n1 --> n2
    n2 --> n0
    n2 --> n4
    n3 --> n0
    n3 --> n2
    click n0 "../modules/Button.md"
    click n1 "../modules/ConnectionSteps.md"
    click n2 "../modules/CopyableBlock.md"
    click n3 "../modules/PMHarnessPanel.md"
    click n4 "../modules/copyText.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ConnectionSteps](../modules/ConnectionSteps.md) |
| Inbound | [PMHarnessPanel](../modules/PMHarnessPanel.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [copyText](../modules/copyText.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `CopyableBlock` | <pre><code>&#40;&#123; text&#44; label&#44; actor&#44; className &#61; &#39;&#39; &#125;&#58; &#123;&#10;    text&#58; string&#59;&#10;    &#47;&#42;&#42; What the block is&#44; for the accessible names and the status line&#46; &#42;&#47;&#10;    label&#58; string&#59;&#10;    &#47;&#42;&#42; The team member the artifact belongs to&#46; &#42;&#47;&#10;    actor&#58; string&#59;&#10;    className&#63;&#58; string&#59;&#10;&#125;&#41;</code></pre> | — | A displayed block of non-secret text with a Copy button. The button copies the `text` it is given, the same |
