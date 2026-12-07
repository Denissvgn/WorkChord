# test_model_card_explorer_converter Module

**Path:** `backend/tests/test_model_card_explorer_converter.py`

## Description

The routing explorer's model-card converter: the committed batch and the rules it applies.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.schemas.model_card` | `ModelCardImportItem` |
| `importlib.util` | `importlib.util` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `shutil` | `shutil` |
| `types` | `ModuleType` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/schemas/model_card.py"]
    n1["backend/tests/test_model_card_explorer_converter.py"]
    n1 --> n0
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/test_model_card_explorer_converter.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [schemas_model_card](../modules/schemas_model_card.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_converter` | `() -> ModuleType` | — | — |
| `_cards_by_key` | `() -> dict[str, dict]` | — | — |
| `test_committed_batch_validates_against_the_import_schema` | `() -> None` | — | — |
| `test_only_an_overall_rank_becomes_the_rank` | `(value: str, expected: int \| None) -> None` | `@pytest.mark.parametrize(('value', 'expected'), [('64.6–65 (#1 overall; 62 at xhigh)', 1), ('93.3 (#1 of 216)', 1), ('60.8/100 (#52 of 215; Multimodal 65.2, Agentic 64.1)', 52), ('18.5 (#4)', 4), ('84.9 (#1 Agentic 82.9, #1 Design 85.1, Research 94.5)', None), ('25 (#1 of 6 open-weights in 40B–150B bucket; beats Qwen3.8-27B [20.1])', None), ('1,538 Elo', None)])` | — |
| `test_paired_figures_become_separate_benchmarks` | `() -> None` | — | — |
| `test_subscore_and_bucket_ranks_are_not_stored_as_ranks` | `() -> None` | — | — |
| `test_long_context_subagent_lists_qwen3_flash_next` | `() -> None` | — | — |
| `test_batch_regenerates_byte_identically` | `(tmp_path: Path) -> None` | — | — |
