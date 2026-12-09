# CommittedBranch

**Location:** `scripts/ci/tests/test_check_markdown_links.py:55`
**Kind:** Class
**Bases:** `unittest.TestCase`
**Module:** [test_check_markdown_links](../modules/test_check_markdown_links.md)

## Description

The link check diffs a committed branch against its base, from a real git repository.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `setUp` | `()` | — | — |
| `tearDown` | `()` | — | — |
| `_git` | `(*args)` | — | — |
| `_commit` | `(relative, text, message)` | — | — |
| `_run` | `(argv)` | — | — |
| `test_base_option_checks_markdown_committed_on_branch` | `()` | — | — |
| `test_unknown_flag_exits_with_usage_error` | `()` | — | — |
| `test_unresolvable_base_exits_nonzero` | `()` | — | — |
| `test_missing_base_without_environment_exits_nonzero` | `()` | — | — |
| `test_missing_positional_path_exits_nonzero` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CommittedBranch (scripts/ci/tests/test_check_markdown_links.py)"]
    n1["unittest.TestCase"]
    n0 --> n1
    click n0 "../modules/test_check_markdown_links.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_check_markdown_links](../modules/test_check_markdown_links.md) | 10 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `unittest.TestCase` | — |
