# GitClassification

**Location:** `scripts/ci/tests/test_classify_change_scope.py:54`
**Kind:** Class
**Bases:** `unittest.TestCase`
**Module:** [test_classify_change_scope](../modules/test_classify_change_scope.md)

## Description

_Auto-generated from `GitClassification` in `scripts/ci/tests/test_classify_change_scope.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `setUp` | `()` | — | — |
| `tearDown` | `()` | — | — |
| `_commit` | `(relative: str, text: str) -> str` | — | — |
| `_classify` | `(event: str, base: str, head: str, predecessor_ok = lambda _sha: True) -> bool` | — | — |
| `test_docs_change_is_docs_only_for_pull_requests_and_pushes` | `()` | — | — |
| `test_code_change_runs_everything` | `()` | — | — |
| `test_unknown_event_or_base_runs_everything` | `()` | — | — |
| `test_docs_push_needs_a_full_predecessor_but_pull_requests_do_not` | `()` | — | — |
| `test_code_push_runs_everything_without_asking_for_evidence` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitClassification (scripts/ci/tests/test_classify_change_scope.py)"]
    n1["unittest.TestCase"]
    n0 --> n1
    click n0 "../modules/test_classify_change_scope.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_classify_change_scope](../modules/test_classify_change_scope.md) | 9 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `unittest.TestCase` | — |
