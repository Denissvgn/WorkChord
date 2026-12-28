# SavedViewDialogs Module

**Path:** `frontend/src/components/tasks/SavedViewDialogs.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/SavedViewDialogs.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `i18n` | — | compiler-dependent |
| `../../types/savedView` | `SavedViewScope` | Declaration | erased |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/ConfirmDialog` | `ConfirmDialog` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/Modal` | `Modal` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../common/Textarea` | `Textarea` | — | compiler-dependent |
| `react` | `FormEvent`, `ReactNode`, `RefObject` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `DeleteViewDialog`, `EditableScope`, `SaveViewDialog` |
| Constants | `t` |
| Module calls | `t = bind` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/ConfirmDialog.tsx"]
    n2["frontend/src/components/common/Input.tsx"]
    n3["frontend/src/components/common/Modal.tsx"]
    n4["frontend/src/components/common/Select.tsx"]
    n5["frontend/src/components/common/Textarea.tsx"]
    n6["frontend/src/components/tasks/SavedViewDialogs.tsx"]
    n7["frontend/src/components/tasks/useSavedViewManager.tsx"]
    n8["frontend/src/components/triage/useTriageSavedView.tsx"]
    n9["frontend/src/i18n/i18n.ts"]
    n10["frontend/src/types/savedView.ts"]
    n1 --> n0
    n1 --> n3
    n4 --> n2
    n5 --> n2
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n6 --> n5
    n6 --> n9
    n6 --> n10
    n7 --> n6
    n7 --> n9
    n7 --> n10
    n8 --> n0
    n8 --> n6
    n8 --> n10
    click n0 "../modules/Button.md"
    click n1 "../modules/ConfirmDialog.md"
    click n2 "../modules/Input.md"
    click n3 "../modules/Modal.md"
    click n4 "../modules/Select.md"
    click n5 "../modules/Textarea.md"
    click n6 "../modules/SavedViewDialogs.md"
    click n7 "../modules/useSavedViewManager.md"
    click n8 "../modules/useTriageSavedView.md"
    click n9 "../modules/i18n.md"
    click n10 "../modules/savedView.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [useSavedViewManager](../modules/useSavedViewManager.md) |
| Inbound | [useTriageSavedView](../modules/useTriageSavedView.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [ConfirmDialog](../modules/ConfirmDialog.md) |
| Outbound | [Input](../modules/Input.md) |
| Outbound | [Modal](../modules/Modal.md) |
| Outbound | [Select](../modules/Select.md) |
| Outbound | [Textarea](../modules/Textarea.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [savedView](../modules/savedView.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [EditableScope](../entities/EditableScope.md) | Type alias | 13 | `Exclude<SavedViewScope, 'system'>` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `SaveViewDialog` | <pre><code>&#40;&#123;&#10;    open&#44; title&#44; submitLabel&#44; pending&#44; name&#44; onNameChange&#44; description&#44; onDescriptionChange&#44; scope&#44; onScopeChange&#44;&#10;    nameError&#44; error&#44; errorRole&#44; notes&#44; nameRef&#44; onSubmit&#44; onClose&#44;&#10;&#125;&#58; &#123;&#10;    open&#58; boolean&#59;&#10;    title&#58; string&#59;&#10;    submitLabel&#58; string&#59;&#10;    pending&#58; boolean&#59;&#10;    name&#58; string&#59;&#10;    onNameChange&#58; &#40;name&#58; string&#41; &#61;&#62; void&#59;&#10;    description&#58; string&#59;&#10;    onDescriptionChange&#58; &#40;description&#58; string&#41; &#61;&#62; void&#59;&#10;    scope&#63;&#58; EditableScope&#59;&#10;    onScopeChange&#63;&#58; &#40;scope&#58; EditableScope&#41; &#61;&#62; void&#59;&#10;    &#47;&#42;&#42; A problem with the name itself&#59; the name field shows it and is marked invalid&#46; &#42;&#47;&#10;    nameError&#63;&#58; string &#124; null&#59;&#10;    error&#63;&#58; ReactNode&#59;&#10;    errorRole&#63;&#58; &#39;alert&#39;&#59;&#10;    &#47;&#42;&#42; Sentences that say what saving will do&#44; read before the person saves&#46; &#42;&#47;&#10;    notes&#63;&#58; string&#91;&#93;&#59;&#10;    nameRef&#58; RefObject&#60;HTMLInputElement &#124; null&#62;&#59;&#10;    onSubmit&#58; &#40;event&#58; FormEvent&#60;HTMLFormElement&#62;&#41; &#61;&#62; void&#59;&#10;    onClose&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | The form that saves or copies a view. A page without a scope choice leaves `scope` out and always saves a personal view. |
| `DeleteViewDialog` | <pre><code>&#40;&#123; open&#44; pending&#44; error&#44; onConfirm&#44; onCancel &#125;&#58; &#123;&#10;    open&#58; boolean&#59;&#10;    pending&#58; boolean&#59;&#10;    error&#58; string &#124; null&#59;&#10;    onConfirm&#58; &#40;&#41; &#61;&#62; void&#59;&#10;    onCancel&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | Asks before a saved view is deleted; a failure stays inside the confirmation, where the person is looking. |
