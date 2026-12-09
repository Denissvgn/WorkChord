# MalformedCommandReason

**Location:** `backend/app/utils/command_reason.py:23`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [command_reason](../modules/command_reason.md)

## Description

An encoded reason that is not valid percent-encoded UTF-8, or that does not decode to one line of printable text.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["MalformedCommandReason (backend/app/utils/command_reason.py)"]
    n1["ValueError"]
    n2["backend/app/http_authority.py"]
    n3["_printable (backend/app/utils/command_reason.py)"]
    n4["decode_command_reason (backend/app/utils/command_reason.py)"]
    n5["backend/tests/test_command_reason_header.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/command_reason.md"
    click n2 "../modules/http_authority.md"
    click n3 "../modules/command_reason.md"
    click n4 "../modules/command_reason.md"
    click n5 "../modules/test_command_reason_header.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [command_reason](../modules/command_reason.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `http_authority` | import | [http_authority](../modules/http_authority.md) | — |
| `_printable` | call | [command_reason](../modules/command_reason.md) | 1 |
| `decode_command_reason` | call | [command_reason](../modules/command_reason.md) | 2 |
| `test_command_reason_header` | import | [test_command_reason_header](../modules/test_command_reason_header.md) | — |
