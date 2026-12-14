# roleAssignmentModes Module

**Path:** `frontend/src/components/team/roleAssignmentModes.ts`

## Description

_Auto-generated from `frontend/src/components/team/roleAssignmentModes.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/team` | `TeamMemberAssignmentMode` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ASSIGNMENT_MODES_FOR_ROLE` |
| Constants | `ASSIGNMENT_MODES_FOR_ROLE` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/RegisterAgentDialog.tsx"]
    n1["frontend/src/components/team/roleAssignmentModes.ts"]
    n2["frontend/src/components/team/TeamProfileManager.test.tsx"]
    n3["frontend/src/components/team/TeamProfileManager.tsx"]
    n4["frontend/src/types/team.ts"]
    n0 --> n1
    n1 --> n4
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n3 --> n1
    n3 --> n4
    click n0 "../modules/RegisterAgentDialog.md"
    click n1 "../modules/roleAssignmentModes.md"
    click n2 "../modules/TeamProfileManager.test.md"
    click n3 "../modules/TeamProfileManager.md"
    click n4 "../modules/types_team.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [RegisterAgentDialog](../modules/RegisterAgentDialog.md) |
| Inbound | [TeamProfileManager.test](../modules/TeamProfileManager.test.md) |
| Inbound | [TeamProfileManager](../modules/TeamProfileManager.md) |
| Outbound | [types_team](../modules/types_team.md) |
