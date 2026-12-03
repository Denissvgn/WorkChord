# RecordRefused

**Location:** `scripts/server/record_release_deployment.py:45`
**Kind:** Class
**Bases:** `Exception`
**Module:** [record_release_deployment](../modules/record_release_deployment.md)

## Description

The deployment cannot be recorded safely; nothing was sent.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RecordRefused (scripts/server/record_release_deployment.py)"]
    n1["Exception"]
    n2["build_payload (scripts/server/record_release_deployment.py)"]
    n3["deployed_time (scripts/server/record_release_deployment.py)"]
    n4["main (scripts/server/record_release_deployment.py)"]
    n5["post (scripts/server/record_release_deployment.py)"]
    n6["preflight (scripts/server/record_release_deployment.py)"]
    n7["recovery_point (scripts/server/record_release_deployment.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/record_release_deployment.md"
    click n2 "../modules/record_release_deployment.md"
    click n3 "../modules/record_release_deployment.md"
    click n4 "../modules/record_release_deployment.md"
    click n5 "../modules/record_release_deployment.md"
    click n6 "../modules/record_release_deployment.md"
    click n7 "../modules/record_release_deployment.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [record_release_deployment](../modules/record_release_deployment.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Exception` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `build_payload` | call | [record_release_deployment](../modules/record_release_deployment.md) | 6 |
| `deployed_time` | call | [record_release_deployment](../modules/record_release_deployment.md) | 2 |
| `main` | call | [record_release_deployment](../modules/record_release_deployment.md) | 1 |
| `post` | call | [record_release_deployment](../modules/record_release_deployment.md) | 2 |
| `preflight` | call | [record_release_deployment](../modules/record_release_deployment.md) | 5 |
| `recovery_point` | call | [record_release_deployment](../modules/record_release_deployment.md) | 1 |
