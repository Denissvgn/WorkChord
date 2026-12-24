# Section

**Location:** `scripts/ci/check_markdown_links.py:79`
**Kind:** Class
**Bases:** `NamedTuple`
**Module:** [check_markdown_links](../modules/check_markdown_links.md)

## Description

A link whose section cannot be found.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `source` | `str` | *required* | — |
| `line` | `int` | *required* | — |
| `target` | `str` | *required* | — |
| `destination` | `str` | *required* | — |
| `fragment` | `str` | *required* | — |
| `error` | `str` | `''` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `key` | `() -> tuple[str, str, str, bool]` | — | — |
| `message` | `() -> str` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Section (scripts/ci/check_markdown_links.py)"]
    n1["NamedTuple"]
    n2["_local_sections (scripts/ci/check_markdown_links.py)"]
    n3["_tree_sections (scripts/ci/check_markdown_links.py)"]
    n4["broken_sections (scripts/ci/check_markdown_links.py)"]
    n5["range_sections (scripts/ci/check_markdown_links.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/check_markdown_links.md"
    click n2 "../modules/check_markdown_links.md"
    click n3 "../modules/check_markdown_links.md"
    click n4 "../modules/check_markdown_links.md"
    click n5 "../modules/check_markdown_links.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [check_markdown_links](../modules/check_markdown_links.md) | 2 | `destination`, `error`, `fragment`, `line`, `source`, `target` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `NamedTuple` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_local_sections` | type_reference | [check_markdown_links](../modules/check_markdown_links.md) | — |
| `_tree_sections` | type_reference | [check_markdown_links](../modules/check_markdown_links.md) | — |
| `broken_sections` | call | [check_markdown_links](../modules/check_markdown_links.md) | 2 |
| `broken_sections` | type_reference | [check_markdown_links](../modules/check_markdown_links.md) | — |
| `range_sections` | type_reference | [check_markdown_links](../modules/check_markdown_links.md) | — |
