# SavedViewsControl Module

**Path:** `frontend/src/components/tasks/SavedViewsControl.tsx`

## Description

Preserves authenticated saved-view ownership and legacy predicate adaptation. It distinguishes local modifications from saved filters and provides Save changes, Save as and reset controls. Unsaved filters are explicitly local; reloading follows the saved or linked view.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `i18n` | — | compiler-dependent |
| `../../i18n/seedDisplay` | `savedViewDisplay` | — | compiler-dependent |
| `../../types/savedView` | `SavedView`, `SavedViewScope` | Declaration | erased |
| `../common/Button` | `Button` | — | compiler-dependent |
| `clsx` | `clsx` | — | compiler-dependent |
| `lucide-react` | `Check`, `ChevronDown`, `Copy`, `RotateCcw`, `Save`, `Trash2` | — | compiler-dependent |
| `react` | `KeyboardEvent`, `ReactNode`, `RefObject` | Declaration | erased |
| `react` | `useEffect`, `useId`, `useRef`, `useState` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `SavedViewMenu`, `SavedViewPicker` |
| Constants | `t` |
| Module calls | `t = bind` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/tasks/SavedViewsControl.tsx"]
    n2["frontend/src/components/triage/useTriageSavedView.tsx"]
    n3["frontend/src/i18n/i18n.ts"]
    n4["frontend/src/i18n/seedDisplay.ts"]
    n5["frontend/src/pages/TasksPage.tsx"]
    n6["frontend/src/types/savedView.ts"]
    n1 --> n0
    n1 --> n3
    n1 --> n4
    n1 --> n6
    n2 --> n0
    n2 --> n1
    n2 --> n4
    n2 --> n6
    n4 --> n3
    n4 --> n6
    n5 --> n0
    n5 --> n1
    n5 --> n4
    n5 --> n6
    click n0 "../modules/Button.md"
    click n1 "../modules/SavedViewsControl.md"
    click n2 "../modules/useTriageSavedView.md"
    click n3 "../modules/i18n.md"
    click n4 "../modules/seedDisplay.md"
    click n5 "../modules/TasksPage.md"
    click n6 "../modules/savedView.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [useTriageSavedView](../modules/useTriageSavedView.md) |
| Inbound | [TasksPage](../modules/TasksPage.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [seedDisplay](../modules/seedDisplay.md) |
| Outbound | [savedView](../modules/savedView.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [SavedViewMenu](../entities/SavedViewMenu.md) | Interface | 19 | — | What the picker needs from a page's saved views: the list, the one shown and the actions on it. |
| [PickerItem](../entities/PickerItem.md) | Type alias | 38 | <pre><code>&#124; &#123; kind&#58; &#39;view&#39;&#59; key&#58; string&#59; label&#58; ReactNode&#59; checked&#58; boolean&#59; disabled&#63;&#58; boolean&#59; onSelect&#58; &#40;&#41; &#61;&#62; void &#125;&#10;    &#124; &#123; kind&#58; &#39;action&#39;&#59; key&#58; string&#59; label&#58; ReactNode&#59; icon&#58; ReactNode&#59; disabled&#63;&#58; boolean&#59; tone&#63;&#58; &#39;danger&#39;&#59; onSelect&#58; &#40;&#41; &#61;&#62; void&#59; disabledReason&#63;&#58; string &#124; null &#125;</code></pre> | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `SavedViewPicker` | <pre><code>&#40;&#123; manager&#44; label&#44; readOnlyReason&#44; triggerRef&#44; allViewsLabel &#125;&#58; &#123;&#10;    manager&#58; SavedViewMenu&#59;&#10;    label&#58; string&#59;&#10;    &#47;&#42;&#42; The first entry&#44; which shows no view&#59; &#34;All tasks&#34; when left out&#46; &#42;&#47;&#10;    allViewsLabel&#63;&#58; string&#59;&#10;    &#47;&#42;&#42; Why this session may save&#44; copy or delete no view &#40;a read&#45;only session&#44; or no signed&#45;in person&#41;&#59; choosing a view stays open&#46; &#42;&#47;&#10;    readOnlyReason&#63;&#58; string &#124; null&#59;&#10;    triggerRef&#58; RefObject&#60;HTMLButtonElement &#124; null&#62;&#59;&#10;&#125;&#41;</code></pre> | — | The page title of Tasks and Triage: the name of the view shown, opening a menu with every saved |
