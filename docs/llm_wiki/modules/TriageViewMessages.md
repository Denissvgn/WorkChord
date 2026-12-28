# TriageViewMessages Module

**Path:** `frontend/src/components/triage/TriageViewMessages.tsx`

## Description

_Auto-generated from `frontend/src/components/triage/TriageViewMessages.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../feedback/QueryState` | `QueryErrorState` | — | compiler-dependent |
| `lucide-react` | `AlertTriangle` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TriageViewMeta`, `TriageViewNotices`, `TriageViewStatus` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/feedback/QueryState.tsx"]
    n1["frontend/src/components/triage/TriageViewMessages.tsx"]
    n2["frontend/src/components/triage/useTriageSavedView.tsx"]
    n1 --> n0
    n2 --> n1
    click n0 "../modules/QueryState.md"
    click n1 "../modules/TriageViewMessages.md"
    click n2 "../modules/useTriageSavedView.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [useTriageSavedView](../modules/useTriageSavedView.md) |
| Outbound | [QueryState](../modules/QueryState.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [TriageViewStatus](../entities/TriageViewStatus.md) | Interface | 5 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TriageViewMeta` | <pre><code>&#40;&#123; modified&#44; help&#44; status &#125;&#58; &#123;&#10;    modified&#58; boolean&#59;&#10;    &#47;&#42;&#42; What the difference means for this session&#59; null when there is nothing to add&#46; &#42;&#47;&#10;    help&#58; string &#124; null&#59;&#10;    status&#58; TriageViewStatus &#124; null&#59;&#10;&#125;&#41;</code></pre> | — | Under the page title: that the filters differ from what is saved, and what the last save or delete did. |
| `TriageViewNotices` | <pre><code>&#40;&#123; loading&#44; unavailable&#44; failed&#44; partial&#44; onRetry &#125;&#58; &#123;&#10;    loading&#58; boolean&#59;&#10;    unavailable&#58; boolean&#59;&#10;    failed&#58; boolean&#59;&#10;    partial&#58; string &#124; null&#59;&#10;    onRetry&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | What the page says about the view its link names, and what that view holds that the page cannot show. |
