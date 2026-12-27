# test_agent_team_refusal_codes Module

**Path:** `backend/tests/test_agent_team_refusal_codes.py`

## Description

Every code a Team page request can be refused with is listed, so none ships without words on the page.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `ast` | `ast` |
| `importlib` | `importlib` |
| `json` | `json` |
| `pathlib` | `Path` |
| `re` | `re` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_quota_reasons` | `(tree: ast.AST) -> set[str]` | — | The reasons a coverage decision gives: every code assigned to `reason` or passed as the reason of a Coverage. |
| `_raised_codes` | `() -> set[str]` | — | — |
| `test_every_refusal_of_a_team_request_is_listed_for_the_page_to_word` | `() -> None` | — | — |
