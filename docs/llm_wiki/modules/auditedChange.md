# auditedChange Module

**Path:** `frontend/src/components/team/auditedChange.ts`

## Description

The data an audited confirmation shows: `AuditedChange` (scope, operation, model name and key, optional actor label, live assignment count; null when a create cannot reconcile any) and `catalogLiveAssignments`, which sums the live assignments of every binding of one catalog entry. `AuditedChangeDialog` renders it.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/agent` | `AgentModelBinding` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AuditedChange`, `AuditedOperation`, `AuditedScope`, `catalogLiveAssignments` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/AgentModelAdministration.tsx"]
    n1["frontend/src/components/team/auditedChange.ts"]
    n2["frontend/src/components/team/AuditedChangeDialog.tsx"]
    n3["frontend/src/types/agent.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n1 --> n3
    n2 --> n1
    click n0 "../modules/AgentModelAdministration.md"
    click n1 "../modules/auditedChange.md"
    click n2 "../modules/AuditedChangeDialog.md"
    click n3 "../modules/types_agent.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentModelAdministration](../modules/AgentModelAdministration.md) |
| Inbound | [AuditedChangeDialog](../modules/AuditedChangeDialog.md) |
| Outbound | [types_agent](../modules/types_agent.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AuditedChange](../entities/AuditedChange.md) | Interface | 10 | — | One audited model change, as its confirmation names it: the operation, the exact catalog entry (and the |
| [AuditedScope](../entities/AuditedScope.md) | Type alias | 3 | `'catalog' \| 'binding'` | — |
| [AuditedOperation](../entities/AuditedOperation.md) | Type alias | 4 | `'create' \| 'edit' \| 'disable' \| 'enable'` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `catalogLiveAssignments` | `(catalogId: number, bindings: AgentModelBinding[])` | — | Live assignments of every binding that runs one catalog entry. |
