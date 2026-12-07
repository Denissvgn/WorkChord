# AdminLockedSurface Module

**Path:** `frontend/src/components/admin/AdminLockedSurface.tsx`

## Description

_Auto-generated from `frontend/src/components/admin/AdminLockedSurface.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/adminUnlockPath` | `useAdminUnlockPath` | — | compiler-dependent |
| `../../hooks/useAdminView` | `useAdminView` | — | compiler-dependent |
| `./AdminUnlockButton` | `AdminUnlockButton` | — | compiler-dependent |
| `./useAdminUnlock` | `useAdminUnlock` | — | compiler-dependent |
| `clsx` | `clsx` | — | compiler-dependent |
| `lucide-react` | `LockKeyhole` | — | compiler-dependent |
| `react` | `ReactNode` | Declaration | erased |
| `react` | `useId` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AdminLockedSurface`, `AdminSurface` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/admin/AdminLockedSurface.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/AdminLockedSurface.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (12) |
| Outbound | `frontend` (4) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AdminSurface](../entities/AdminSurface.md) | Type alias | 12 | <pre><code>&#124; &#39;connect&#39; &#124; &#39;models&#39; &#124; &#39;members&#39; &#124; &#39;memberConnection&#39; &#124; &#39;profileLink&#39;&#10;    &#124; &#39;quotas&#39; &#124; &#39;setup&#39; &#124; &#39;pipeline&#39; &#124; &#39;evidence&#39; &#124; &#39;snapshots&#39; &#124; &#39;settings&#39;</code></pre> | The admin-only surfaces that share the explanation. Each has a name and a line on what is hidden. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AdminLockedSurface` | <pre><code>&#40;&#123;&#10;    surface&#44;&#10;    headingLevel &#61; 3&#44;&#10;    returnFocusTo&#44;&#10;    defaultOpen &#61; false&#44;&#10;    saveVariant&#44;&#10;    compact &#61; false&#44;&#10;    unlockElsewhere &#61; false&#44;&#10;    unlockVariant &#61; &#39;secondary&#39;&#44;&#10;    extra&#44;&#10;    className&#44;&#10;&#125;&#58; &#123;&#10;    surface&#58; AdminSurface&#59;&#10;    headingLevel&#63;&#58; 2 &#124; 3 &#124; 4&#59;&#10;    returnFocusTo&#63;&#58; string&#59;&#10;    defaultOpen&#63;&#58; boolean&#59;&#10;    saveVariant&#63;&#58; &#39;primary&#39; &#124; &#39;secondary&#39;&#59;&#10;    &#47;&#42;&#42; Smaller type and padding&#44; for a section inside a drawer or dialog&#46; &#42;&#47;&#10;    compact&#63;&#58; boolean&#59;&#10;    &#47;&#42;&#42; The page carries one unlock control for all of its sections&#44; so this card points to it instead of repeating it&#46; &#42;&#47;&#10;    unlockElsewhere&#63;&#58; boolean&#59;&#10;    &#47;&#42;&#42; Primary when the surface is the only thing on its page to act on&#46; &#42;&#47;&#10;    unlockVariant&#63;&#58; &#39;primary&#39; &#124; &#39;secondary&#39;&#59;&#10;    &#47;&#42;&#42; Extra recovery content placed under the explanation&#46; &#42;&#47;&#10;    extra&#63;&#58; ReactNode&#59;&#10;    className&#63;&#58; string&#59;&#10;&#125;&#41;</code></pre> | — | Stands where an admin-only surface would be while the admin view is off: it names the surface, |
