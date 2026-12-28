# explorer_cards Module

**Path:** `scripts/model_cards/explorer_cards.py`

## Description

Convert the routing explorer's model cards into model-card import batches and load them.

Two commands:

  convert  Read the explorer document (its MODELS and ROUTING_DOMAINS data) and write
           the card batch as JSON. Prices stay exact decimal strings.
  import   Send a batch to POST /api/agent/model-cards/import. A dry run always runs
           first; the real import runs only with --apply and only when the dry run
           refuses nothing.

The explorer document is evidence only; the committed batch file is the reviewed
output of convert. Benchmark figures are copied from the document's text and are
not edited.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `argparse` | `argparse` |
| `base64` | `base64` |
| `collections.abc` | `Callable` |
| `datetime` | `date` |
| `decimal` | `Decimal`, `InvalidOperation` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `typing` | `Any` |
| `urllib.error` | `urllib.error` |
| `urllib.request` | `urllib.request` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ConvertError](../entities/ConvertError.md) | 226 | `ValueError` | The explorer document is not in the shape this converter reads. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_read_document_data` | `(html: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]` | — | — |
| `_decimal_text` | `(value: str, label: str) -> str` | — | — |
| `_tokens_from` | `(text: str, label: str) -> int` | — | — |
| `_max_output` | `(text: str) -> int` | — | — |
| `_knowledge_cutoff` | `(text: str) -> str \| None` | — | — |
| `_modalities` | `(key: str, text: str) -> list[str]` | — | — |
| `_split_items` | `(text: str) -> list[str]` | — | Split on semicolons that are outside parentheses. |
| `_overall_rank` | `(value: str) -> int \| None` | — | — |
| `_benchmarks` | `(model: dict[str, Any], skipped: list[str], notes: list[str]) -> list[dict[str, Any]]` | — | Benchmarks from the document's text. Non-overall ranks and paired-figure remainders go to notes. |
| `_provider` | `(model: dict[str, Any]) -> str` | — | — |
| `_card` | `(model: dict[str, Any], skipped: list[str]) -> dict[str, Any]` | — | — |
| `convert_document` | `(html: str) -> tuple[list[dict[str, Any]], list[str]]` | — | Return the card batch in document order, and the benchmark items that were not carried over. |
| `write_batch` | `(cards: list[dict[str, Any]], path: Path) -> None` | — | — |
| `load_batch` | `(path: Path) -> list[dict[str, Any]]` | — | — |
| `reason_headers` | `(reason: str) -> dict[str, str]` | — | The headers that carry ``reason``: printable ASCII as it is, any other text encoded, with no character changed. |
| `import_request` | `(cards: list[dict[str, Any]], *, dry_run: bool, rationale: str, correlation_id: str, api_key: str) -> tuple[dict[str, str], dict[str, Any]]` | — | — |
| `run_import` | `(send: Sender, base_url: str, cards: list[dict[str, Any]], *, apply: bool, rationale: str, correlation_id: str, api_key: str) -> dict[str, Any]` | — | Dry run first. The real import runs only when apply is set and the dry run refuses nothing. |
| `_urllib_sender` | `(method: str, url: str, headers: dict[str, str], body: dict[str, Any]) -> tuple[int, Any]` | — | — |
| `_summarize` | `(report: dict[str, Any]) -> str` | — | — |
| `main` | `(argv: list[str] \| None = None) -> int` | — | — |
