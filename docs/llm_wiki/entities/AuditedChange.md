# AuditedChange

**Location:** `frontend/src/components/team/auditedChange.ts:10`
**Kind:** Interface
**Bases:** —
**Module:** [auditedChange](../modules/auditedChange.md)

## Description

One audited model change, as its confirmation names it: the operation, the exact catalog entry (and the
actor for a binding), and how many live assignments it touches.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `scope` | `AuditedScope` | Yes | — | — |
| `operation` | `AuditedOperation` | Yes | — | — |
| `modelName` | `string` | Yes | — | — |
| `modelKey` | `string` | Yes | — | — |
| `actorLabel` | `string` | No | — | — |
| `liveAssignments` | `number \| null` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AuditedChange (frontend/src/components/team/auditedChange.ts)"]
    n1["frontend/src/components/team/AgentModelAdministration.tsx"]
    n2["AuditedChangeDialog (frontend/src/components/team/AuditedChangeDialog.tsx)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/auditedChange.md"
    click n1 "../modules/AgentModelAdministration.md"
    click n2 "../modules/AuditedChangeDialog.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [auditedChange](../modules/auditedChange.md) | 0 | `actorLabel`, `liveAssignments`, `modelKey`, `modelName`, `operation`, `scope` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AgentModelAdministration` | import | [AgentModelAdministration](../modules/AgentModelAdministration.md) | — |
| `AuditedChangeDialog` | type_reference | [AuditedChangeDialog](../modules/AuditedChangeDialog.md) | — |
