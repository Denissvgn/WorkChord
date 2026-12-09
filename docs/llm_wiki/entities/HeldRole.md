# HeldRole

**Location:** `frontend/src/components/team/directoryModel.ts:256`
**Kind:** Interface
**Bases:** —
**Module:** [directoryModel](../modules/directoryModel.md)

## Description

One role held on a row, with every actor that holds it; a PM is grouped by whether it is the current PM.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `role` | `DirectoryRole` | Yes | — | — |
| `controller` | `ControllerState \| null` | Yes | — | — |
| `entries` | `DirectoryActor[]` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["HeldRole (frontend/src/components/team/directoryModel.ts)"]
    n1["heldRoles (frontend/src/components/team/directoryModel.ts)"]
    n1 --> n0
    click n0 "../modules/directoryModel.md"
    click n1 "../modules/directoryModel.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [directoryModel](../modules/directoryModel.md) | 0 | `controller`, `entries`, `role` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `heldRoles` | type_reference | [directoryModel](../modules/directoryModel.md) | — |
