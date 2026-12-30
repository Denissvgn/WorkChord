# Hold

**Location:** `backend/app/cli/iteration_ci_jobs.py:13`
**Kind:** Class
**Bases:** `RuntimeError`
**Module:** [iteration_ci_jobs](../modules/iteration_ci_jobs.md)

## Description

The operation needs a corrected input or coordinator reconciliation.

The message is for the person at this host. A journal that another host
may continue keeps ``journal_text`` instead. The two differ when the
message names a path of this host or repeats a text from outside.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(message: str, *, journal_text: str \| None = None)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Hold (backend/app/cli/iteration_ci_jobs.py)"]
    n1["RuntimeError"]
    n2["_ask_question (backend/app/cli/iteration_advisory.py)"]
    n3["_coordinator (backend/app/cli/iteration_advisory.py)"]
    n4["_outside (backend/app/cli/iteration_advisory.py)"]
    n5["_proceed_without (backend/app/cli/iteration_advisory.py)"]
    n6["_read_part (backend/app/cli/iteration_advisory.py)"]
    n7["_completed_run (backend/app/cli/iteration_ci.py)"]
    n8["_member (backend/app/cli/iteration_ci.py)"]
    n9["_verify_file (backend/app/cli/iteration_ci.py)"]
    n10["_verify_native_result (backend/app/cli/iteration_ci.py)"]
    n11["_workflow_checks (backend/app/cli/iteration_ci.py)"]
    n12["committed_source_digest (backend/app/cli/iteration_ci.py)"]
    n13["load_json (backend/app/cli/iteration_ci.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/iteration_ci_jobs.md"
    click n2 "../modules/iteration_advisory.md"
    click n3 "../modules/iteration_advisory.md"
    click n4 "../modules/iteration_advisory.md"
    click n5 "../modules/iteration_advisory.md"
    click n6 "../modules/iteration_advisory.md"
    click n7 "../modules/iteration_ci.md"
    click n8 "../modules/iteration_ci.md"
    click n9 "../modules/iteration_ci.md"
    click n10 "../modules/iteration_ci.md"
    click n11 "../modules/iteration_ci.md"
    click n12 "../modules/iteration_ci.md"
    click n13 "../modules/iteration_ci.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_ci_jobs](../modules/iteration_ci_jobs.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `RuntimeError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_ask_question` | call | [iteration_advisory](../modules/iteration_advisory.md) | 1 |
| `_coordinator` | call | [iteration_advisory](../modules/iteration_advisory.md) | 1 |
| `_outside` | call | [iteration_advisory](../modules/iteration_advisory.md) | 1 |
| `_proceed_without` | call | [iteration_advisory](../modules/iteration_advisory.md) | 1 |
| `_read_part` | call | [iteration_advisory](../modules/iteration_advisory.md) | 1 |
| `_completed_run` | call | [iteration_ci](../modules/iteration_ci.md) | 2 |
| `_member` | call | [iteration_ci](../modules/iteration_ci.md) | 1 |
| `_verify_file` | call | [iteration_ci](../modules/iteration_ci.md) | 1 |
| `_verify_native_result` | call | [iteration_ci](../modules/iteration_ci.md) | 5 |
| `_workflow_checks` | call | [iteration_ci](../modules/iteration_ci.md) | 8 |
| `committed_source_digest` | call | [iteration_ci](../modules/iteration_ci.md) | 4 |
| `load_json` | call | [iteration_ci](../modules/iteration_ci.md) | 2 |

> References: showing 12 of 224 logical references; 212 omitted by the 12-row generated summary limit.
