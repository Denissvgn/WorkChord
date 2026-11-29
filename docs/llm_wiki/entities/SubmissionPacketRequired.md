# SubmissionPacketRequired

**Location:** `backend/app/cli/iteration_supervisor.py:50`
**Kind:** Class
**Bases:** `Hold`
**Module:** [iteration_supervisor](../modules/iteration_supervisor.md)

## Description

A worker can retry with the original protected packet.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SubmissionPacketRequired (backend/app/cli/iteration_supervisor.py)"]
    n1["Hold"]
    n2["_recover_submission (backend/app/cli/iteration_supervisor.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/iteration_supervisor.md"
    click n2 "../modules/iteration_supervisor.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_supervisor](../modules/iteration_supervisor.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Hold` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_recover_submission` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 2 |
