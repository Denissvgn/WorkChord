# not_found Module

**Path:** `backend/app/utils/not_found.py`

## Description

A typed "this record is missing or not visible" error shared by services and transports.

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/utils/not_found.py"]
    n0 --> n1
    click n1 "../modules/not_found.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (25) |

> All 25 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [NotFoundError](../entities/NotFoundError.md) | 4 | `LookupError`, `ValueError` | A record that was asked for is missing or the caller cannot see it. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `is_plain_lookup_error` | `(exc: BaseException) -> bool` | — | A lookup failure that is not a typed not-found error. |
