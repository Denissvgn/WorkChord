"""The routing explorer's model-card converter: the committed batch and the rules it applies."""

from __future__ import annotations

import importlib.util
import json
import shutil
from pathlib import Path
from types import ModuleType

import pytest

from app.schemas.model_card import ModelCardImportItem

REPO = Path(__file__).resolve().parents[2]
CONVERTER = REPO / "scripts" / "model_cards" / "explorer_cards.py"
BATCH = REPO / "scripts" / "model_cards" / "explorer_model_cards.json"
EXPLORER = REPO / "docs" / "plans" / "2026_major_llm_capabilities_routing_explorer.html"


def _converter() -> ModuleType:
    spec = importlib.util.spec_from_file_location("explorer_cards", CONVERTER)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _cards_by_key() -> dict[str, dict]:
    cards = json.loads(BATCH.read_text(encoding="utf-8"))["cards"]
    return {card["key"]: card for card in cards}


def test_committed_batch_validates_against_the_import_schema() -> None:
    cards = json.loads(BATCH.read_text(encoding="utf-8"))["cards"]
    assert len(cards) == 26
    for card in cards:
        ModelCardImportItem.model_validate(card)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("64.6–65 (#1 overall; 62 at xhigh)", 1),
        ("93.3 (#1 of 216)", 1),
        ("60.8/100 (#52 of 215; Multimodal 65.2, Agentic 64.1)", 52),
        ("18.5 (#4)", 4),
        ("84.9 (#1 Agentic 82.9, #1 Design 85.1, Research 94.5)", None),
        ("25 (#1 of 6 open-weights in 40B–150B bucket; beats Qwen3.8-27B [20.1])", None),
        ("1,538 Elo", None),
    ],
)
def test_only_an_overall_rank_becomes_the_rank(value: str, expected: int | None) -> None:
    assert _converter()._overall_rank(value) == expected


def test_paired_figures_become_separate_benchmarks() -> None:
    cards = _cards_by_key()
    carbon = {item["name"]: item["score"] for item in cards["gemini-4-carbon"]["benchmarks"]}
    assert carbon["FrontierMath T1–3"] == 90.5
    assert carbon["FrontierMath T4"] == 95.1
    assert "FrontierMath T1–3 / T4" not in carbon
    qwen = {item["name"]: item["score"] for item in cards["qwen4-35b-a3b"]["benchmarks"]}
    assert qwen["AA-Omniscience Acc"] == 18.93
    assert qwen["AA-Omniscience Non-Hallucination"] == 79.56


def test_subscore_and_bucket_ranks_are_not_stored_as_ranks() -> None:
    cards = _cards_by_key()
    fable = {item["name"]: item["rank"] for item in cards["claude-fable-5-2"]["benchmarks"]}
    assert fable["LiveBench 2.0 (xhigh)"] is None
    qwen = {item["name"]: item["rank"] for item in cards["qwen4-35b-a3b"]["benchmarks"]}
    assert qwen["AA Intelligence Index v5.0.2 (Dec 4, xhigh)"] is None


def test_long_context_subagent_lists_qwen3_flash_next() -> None:
    card = _cards_by_key()["qwen3-8-flash-next"]
    assert {"domain": "long context", "role": "subagent"} in [
        {"domain": item["domain"], "role": item["role"]} for item in card["domain_strengths"]
    ]


def test_batch_regenerates_byte_identically(tmp_path: Path) -> None:
    if not EXPLORER.exists() or shutil.which("node") is None:
        pytest.skip("needs the git-ignored explorer document and Node")
    converter = _converter()
    cards, _skipped = converter.convert_document(EXPLORER.read_text(encoding="utf-8"))
    out = tmp_path / "batch.json"
    converter.write_batch(cards, out)
    assert out.read_bytes() == BATCH.read_bytes()
