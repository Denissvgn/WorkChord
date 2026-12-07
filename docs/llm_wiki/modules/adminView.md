# adminView Module

**Path:** `frontend/src/i18n/adminView.ts`

## Description

/**
 * Copy for the admin view: the indicator in the page chrome and the explanation shown in place of
 * anything that needs it. How the view is unlocked is worded only in `unlockHow`, `unlockAction`
 * and `unlocked`, so a change of method touches those three strings and the unlock component.
 */

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `adminViewEnglish`, `adminViewRussian` |
| Constants | `adminViewEnglish`, `adminViewRussian` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/admin/AdminLockedSurface.test.tsx"]
    n1["frontend/src/i18n/adminView.ts"]
    n2["frontend/src/i18n/resources.en.ts"]
    n3["frontend/src/i18n/resources.ru.ts"]
    n0 --> n1
    n2 --> n1
    n3 --> n1
    click n0 "../modules/AdminLockedSurface.test.md"
    click n1 "../modules/adminView.md"
    click n2 "../modules/resources.en.md"
    click n3 "../modules/resources.ru.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AdminLockedSurface.test](../modules/AdminLockedSurface.test.md) |
| Inbound | [resources.en](../modules/resources.en.md) |
| Inbound | [resources.ru](../modules/resources.ru.md) |
