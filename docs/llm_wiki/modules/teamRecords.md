# teamRecords Module

**Path:** `frontend/src/navigation/teamRecords.ts`

## Description

_Auto-generated from `frontend/src/navigation/teamRecords.ts`._

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TeamRecord`, `recordId`, `taskReturnHref`, `teamCollection`, `teamRecordHref` |
| Constants | `recordKeys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/TaskModelPicker.tsx"]
    n1["frontend/src/components/team/TeamRecordLink.tsx"]
    n2["frontend/src/navigation/teamRecords.ts"]
    n3["frontend/src/pages/TeamPage.tsx"]
    n0 --> n2
    n1 --> n2
    n3 --> n0
    n3 --> n2
    click n0 "../modules/TaskModelPicker.md"
    click n1 "../modules/TeamRecordLink.md"
    click n2 "../modules/teamRecords.md"
    click n3 "../modules/TeamPage.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskModelPicker](../modules/TaskModelPicker.md) |
| Inbound | [TeamRecordLink](../modules/TeamRecordLink.md) |
| Inbound | [TeamPage](../modules/TeamPage.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [TeamRecord](../entities/TeamRecord.md) | Type alias | 1 | <pre><code>&#124; &#123; tab&#58; &#39;members&#39;&#59; profileId&#58; number &#125;&#10;    &#124; &#123; tab&#58; &#39;members&#39;&#59; actorId&#58; number &#125;&#10;    &#124; &#123; tab&#58; &#39;models&#39;&#59; bindingId&#58; number &#125;&#10;    &#124; &#123; tab&#58; &#39;models&#39;&#59; catalogKey&#58; string &#125;&#10;    &#124; &#123; tab&#58; &#39;models&#39;&#59; modelTask&#58; number &#125;&#10;    &#124; &#123; tab&#58; &#39;cards&#39;&#59; cardKey&#58; string &#125;&#10;    &#124; &#123; tab&#58; &#39;quotas&#39;&#59; accountId&#63;&#58; number&#59; actorId&#63;&#58; number &#125;&#10;    &#124; &#123; tab&#58; &#39;connect&#39;&#59; profileId&#63;&#58; number&#59; team&#63;&#58; string&#59; actor&#63;&#58; string&#59; createTeam&#63;&#58; 1 &#125;&#10;    &#124; &#123; tab&#58; &#39;teams&#39;&#59; team&#63;&#58; string &#125;</code></pre> | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `teamCollection` | `(search: URLSearchParams, tab: TeamRecord['tab'])` | — | — |
| `teamRecordHref` | `(target: TeamRecord, search = '', taskId?: number)` | — | — |
| `recordId` | `(params: URLSearchParams, key: string)` | — | — |
| `taskReturnHref` | `(params: URLSearchParams)` | — | — |
