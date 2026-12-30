# World

**Location:** `backend/tests/test_start_without_dates.py:125`
**Kind:** Class
**Bases:** —
**Module:** [test_start_without_dates](../modules/test_start_without_dates.md)

## Description

One plan, the task in question, and the task waiting for it.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(plan, factory, monkeypatch)` | — | — |
| `add` | *(async)* `(*tasks)` | — | — |
| `task` | `(**changes)` | — | — |
| `subject` | *(async)* `(waiter_project = None, **changes)` | — | ``New`` and the backlog task that waits for it. |
| `person` | `(here = 'editor', there = None)` | — | — |
| `agent` | `(*scopes, source = 'mcp', role = 'worker', ownership = None)` | — | — |
| `single` | *(async)* `(authority, task_id = None)` | — | — |
| `bulk` | *(async)* `(authority, *task_ids)` | — | — |
| `root` | *(async)* `(authority, language = 'en')` | — | — |
| `answers` | *(async)* `(authority, start, root)` | — | The single and the bulk start say ``start`` in both languages, and the root blocker says ``root``. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_start_without_dates](../modules/test_start_without_dates.md) | 10 | — |
