# WorkerLogFormatter

**Location:** `backend/app/cli/worker.py:23`
**Kind:** Class
**Bases:** `logging.Formatter`
**Module:** [worker](../modules/worker.md)

## Description

_Auto-generated from `WorkerLogFormatter` in `backend/app/cli/worker.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `format` | `(record: logging.LogRecord) -> str` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WorkerLogFormatter (backend/app/cli/worker.py)"]
    n1["logging.Formatter"]
    n2["main (backend/app/cli/worker.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/worker.md"
    click n2 "../modules/worker.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [worker](../modules/worker.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `logging.Formatter` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `main` | call | [worker](../modules/worker.md) | 1 |
