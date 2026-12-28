# sessionService Module

**Path:** `frontend/src/services/sessionService.ts`

## Description

_Auto-generated from `frontend/src/services/sessionService.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./api` | `api` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `UserSession`, `sessionService` |
| Constants | `sessionService` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/useSavedViewManager.tsx"]
    n1["frontend/src/components/triage/useTriageSavedView.tsx"]
    n2["frontend/src/components/UserSessionBadge.tsx"]
    n3["frontend/src/services/api.ts"]
    n4["frontend/src/services/sessionService.ts"]
    n0 --> n4
    n1 --> n4
    n2 --> n4
    n4 --> n3
    click n0 "../modules/useSavedViewManager.md"
    click n1 "../modules/useTriageSavedView.md"
    click n2 "../modules/UserSessionBadge.md"
    click n3 "../modules/api.md"
    click n4 "../modules/sessionService.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [useSavedViewManager](../modules/useSavedViewManager.md) |
| Inbound | [useTriageSavedView](../modules/useTriageSavedView.md) |
| Inbound | [UserSessionBadge](../modules/UserSessionBadge.md) |
| Outbound | [api](../modules/api.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [UserSession](../entities/sessionService_UserSession.md) | Interface | 3 | — | — |
