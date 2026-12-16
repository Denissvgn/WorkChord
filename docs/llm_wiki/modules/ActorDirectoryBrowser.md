# ActorDirectoryBrowser Module

**Path:** `frontend/src/components/team/ActorDirectoryBrowser.tsx`

## Description

_Auto-generated from `frontend/src/components/team/ActorDirectoryBrowser.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../hooks/useAdminAccess` | `useAdminAccess` | — | compiler-dependent |
| `../../services/operatingTeamService` | `DirectoryActor` | Specifier | compiler-dependent |
| `../../services/operatingTeamService` | `actorDirectoryKey`, `actorRefKey`, `operatingTeamService` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `./AgentDeletionDialog` | `AgentDeletionDialog` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ActorDirectoryBrowser` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/Input.tsx"]
    n2["frontend/src/components/common/Select.tsx"]
    n3["frontend/src/components/feedback/QueryState.tsx"]
    n4["frontend/src/components/team/ActorDirectoryBrowser.tsx"]
    n5["frontend/src/components/team/AgentDeletionDialog.tsx"]
    n6["frontend/src/components/team/OperatingTeams.test.tsx"]
    n7["frontend/src/components/team/OperatingTeams.tsx"]
    n8["frontend/src/features/identity/useReadOnly.ts"]
    n9["frontend/src/hooks/useAdminAccess.ts"]
    n10["frontend/src/pages/TeamPage.tsx"]
    n11["frontend/src/services/operatingTeamService.ts"]
    n2 --> n1
    n3 --> n0
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n8
    n4 --> n9
    n4 --> n11
    n5 --> n3
    n5 --> n11
    n6 --> n4
    n6 --> n7
    n6 --> n11
    n7 --> n0
    n7 --> n1
    n7 --> n3
    n7 --> n4
    n7 --> n8
    n7 --> n11
    n10 --> n0
    n10 --> n4
    n10 --> n7
    n10 --> n8
    click n0 "../modules/Button.md"
    click n1 "../modules/Input.md"
    click n2 "../modules/Select.md"
    click n3 "../modules/QueryState.md"
    click n4 "../modules/ActorDirectoryBrowser.md"
    click n5 "../modules/AgentDeletionDialog.md"
    click n6 "../modules/OperatingTeams.test.md"
    click n7 "../modules/OperatingTeams.md"
    click n8 "../modules/useReadOnly.md"
    click n9 "../modules/useAdminAccess.md"
    click n10 "../modules/TeamPage.md"
    click n11 "../modules/operatingTeamService.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [OperatingTeams.test](../modules/OperatingTeams.test.md) |
| Inbound | [OperatingTeams](../modules/OperatingTeams.md) |
| Inbound | [TeamPage](../modules/TeamPage.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Input](../modules/Input.md) |
| Outbound | [Select](../modules/Select.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [AgentDeletionDialog](../modules/AgentDeletionDialog.md) |
| Outbound | [useReadOnly](../modules/useReadOnly.md) |
| Outbound | [useAdminAccess](../modules/useAdminAccess.md) |
| Outbound | [operatingTeamService](../modules/operatingTeamService.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ActorDirectoryBrowser` | <pre><code>&#40;&#123; selected&#44; onToggle&#44; onOpen &#125;&#58; &#123;&#10;    selected&#63;&#58; Set&#60;string&#62;&#59;&#10;    onToggle&#63;&#58; &#40;actor&#58; DirectoryActor&#41; &#61;&#62; void&#59;&#10;    onOpen&#63;&#58; &#40;actor&#58; DirectoryActor&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | — |
