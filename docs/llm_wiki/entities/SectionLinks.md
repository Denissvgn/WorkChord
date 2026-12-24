# SectionLinks

**Location:** `scripts/ci/tests/test_check_markdown_links.py:116`
**Kind:** Class
**Bases:** `unittest.TestCase`
**Module:** [test_check_markdown_links](../modules/test_check_markdown_links.md)

## Description

_Auto-generated from `SectionLinks` in `scripts/ci/tests/test_check_markdown_links.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `setUp` | `()` | — | — |
| `tearDown` | `()` | — | — |
| `_write` | `(relative: str, text: str) -> str` | — | — |
| `_missing` | `(*paths)` | — | — |
| `test_every_heading_rule_accepts_good_fragments_and_rejects_bad_ones` | `()` | — | — |
| `test_broken_section_names_source_line_destination_and_fragment` | `()` | — | — |
| `test_links_in_code_and_comments_are_not_section_links` | `()` | — | — |
| `test_only_local_markdown_destinations_have_sections` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SectionLinks (scripts/ci/tests/test_check_markdown_links.py)"]
    n1["unittest.TestCase"]
    n0 --> n1
    click n0 "../modules/test_check_markdown_links.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_check_markdown_links](../modules/test_check_markdown_links.md) | 8 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `unittest.TestCase` | — |
