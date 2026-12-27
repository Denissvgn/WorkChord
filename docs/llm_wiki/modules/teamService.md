# teamService Module

**Path:** `frontend/src/services/teamService.ts`

## Description

_Auto-generated from `frontend/src/services/teamService.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../types/supplierQuota` | `ProfileSupplierQuota` | Declaration | erased |
| `../types/team` | `MemberCapacity`, `MemberWorkload`, `TeamMember`, `TeamMemberCreate`, `TeamMemberOption`, `TeamMemberProfile`, `TeamMemberProfileCreate`, `TeamMemberProfileMergePreview`, `TeamMemberProfileMergeResult`, `TeamMemberProfileSkill`, `TeamMemberProfileSkillCreate`, `TeamMemberProfileSkillUpdate`, `TeamMemberProfileUpdate`, `Vacation`, `VacationCreate`, `VacationImportResponse` | Declaration | erased |
| `./api` | `api` | — | compiler-dependent |
| `./planningInputService` | `ObservedRevisions` | Specifier | compiler-dependent |
| `./planningInputService` | `revisionHeaders` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AgentDeletionPreview`, `BindingCleanupPreview`, `ModelCleanupPreview`, `TeamCleanupPreview`, `teamService` |
| Constants | `teamService` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/services/teamService.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/teamService.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (44) |
| Outbound | `frontend` (4) |

> All 48 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ModelCleanupPreview](../entities/teamService_ModelCleanupPreview.md) | Interface | 23 | — | — |
| [BindingCleanupPreview](../entities/teamService_BindingCleanupPreview.md) | Interface | 32 | — | — |
| [AgentDeletionPreview](../entities/teamService_AgentDeletionPreview.md) | Interface | 40 | — | — |
| [TeamCleanupPreview](../entities/teamService_TeamCleanupPreview.md) | Interface | 54 | — | — |
