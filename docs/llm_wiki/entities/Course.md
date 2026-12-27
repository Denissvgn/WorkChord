# Course

**Location:** `backend/tests/test_subscription_course.py:87`
**Kind:** Class
**Bases:** —
**Module:** [test_subscription_course](../modules/test_subscription_course.md)

## Description

WorkChord with one actor on one account, and a host that runs the commands at a chosen time.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(folder, harness, monkeypatch, capsys)` | — | — |
| `answer` | `(request)` | — | — |
| `pass_reset` | `()` | — | The week ended and nobody has read it since, as WorkChord shows it then. |
| `capture` | `(used, resets, *, actor = 7, account = 8, harness = None, profile = None)` | — | — |
| `check` | `(*options)` | — | The command's exit code and its reason to hold, after the check of what it asked for. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Course (backend/tests/test_subscription_course.py)"]
    n1["course (backend/tests/test_subscription_course.py)"]
    n1 --> n0
    click n0 "../modules/test_subscription_course.md"
    click n1 "../modules/test_subscription_course.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_subscription_course](../modules/test_subscription_course.md) | 5 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `course` | call | [test_subscription_course](../modules/test_subscription_course.md) | 1 |
