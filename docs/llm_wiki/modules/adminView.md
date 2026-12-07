# adminView Module

**Path:** `frontend/src/i18n/adminView.ts`

## Description

/**
 * Copy for the admin view: the indicator in the page chrome, the explanation shown in place of
 * anything that needs it, the confirmation prompt for sensitive changes, and the admin pages in
 * Settings → Access. How the view is unlocked is worded in `unlockHow`, `unlockAction`, `signInAction`
 * and `unlocked`, so a change of method touches those strings and the unlock component.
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
    n1["frontend/src/components/admin/AgentAdminSession.test.tsx"]
    n2["frontend/src/i18n/adminView.ts"]
    n3["frontend/src/i18n/resources.en.ts"]
    n4["frontend/src/i18n/resources.ru.ts"]
    n0 --> n2
    n1 --> n2
    n3 --> n2
    n4 --> n2
    click n0 "../modules/AdminLockedSurface.test.md"
    click n1 "../modules/AgentAdminSession.test.md"
    click n2 "../modules/adminView.md"
    click n3 "../modules/resources.en.md"
    click n4 "../modules/resources.ru.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AdminLockedSurface.test](../modules/AdminLockedSurface.test.md) |
| Inbound | [AgentAdminSession.test](../modules/AgentAdminSession.test.md) |
| Inbound | [resources.en](../modules/resources.en.md) |
| Inbound | [resources.ru](../modules/resources.ru.md) |
