# Document

**Location:** `scripts/ci/check_markdown_links.py:99`
**Kind:** Class
**Bases:** `NamedTuple`
**Module:** [check_markdown_links](../modules/check_markdown_links.md)

## Description

_Auto-generated from `Document` in `scripts/ci/check_markdown_links.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `links` | `list[tuple[int, str]]` | *required* | — |
| `anchors` | `set[str]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Document (scripts/ci/check_markdown_links.py)"]
    n1["NamedTuple"]
    n2["parse_markdown (scripts/ci/check_markdown_links.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/check_markdown_links.md"
    click n2 "../modules/check_markdown_links.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [check_markdown_links](../modules/check_markdown_links.md) | 0 | `anchors`, `links` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `NamedTuple` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `parse_markdown` | call | [check_markdown_links](../modules/check_markdown_links.md) | 1 |
| `parse_markdown` | type_reference | [check_markdown_links](../modules/check_markdown_links.md) | — |
