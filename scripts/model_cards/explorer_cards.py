#!/usr/bin/env python3
"""Convert the routing explorer's model cards into model-card import batches and load them.

Two commands:

  convert  Read the explorer document (its MODELS and ROUTING_DOMAINS data) and write
           the card batch as JSON. Prices stay exact decimal strings.
  import   Send a batch to POST /api/agent/model-cards/import. A dry run always runs
           first; the real import runs only with --apply and only when the dry run
           refuses nothing.

The explorer document is evidence only; the committed batch file is the reviewed
output of convert. Benchmark figures are copied from the document's text and are
not edited.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from collections.abc import Callable
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

DEFAULT_CARDS = Path(__file__).with_name("explorer_model_cards.json")
API_KEY_ENV = "WORKCHORD_AGENT_API_KEY"
IMPORT_PATH = "/api/agent/model-cards/import"
# The document carries no date for its benchmark figures. Each figure is stamped with
# the date the document was handed over, so the stamp is a handover date, not a source date.
DOCUMENT_AS_OF = "2026-12-06"

# Routing catalog keys that describe the Claude cards: every catalog entry of each model,
# in both harnesses and at every effort the catalog holds.
CLAUDE_CATALOG_KEYS = {
    "claude-fable-5-2": ["anthropic.claude-fable-5-2.xhigh"],
    "claude-opus-5-5": [
        "anthropic.claude-opus-5-5.high",
        "anthropic.claude-opus-5-5.medium",
        "pi.anthropic.claude-opus-5-5.high",
        "pi.anthropic.claude-opus-5-5.medium",
    ],
    "claude-sonnet-5-5": [
        "anthropic.claude-sonnet-5-5.high",
        "anthropic.claude-sonnet-5-5.low",
        "anthropic.claude-sonnet-5-5.medium",
        "pi.anthropic.claude-sonnet-5-5.high",
        "pi.anthropic.claude-sonnet-5-5.medium",
    ],
    "claude-haiku-5-5": [
        "anthropic.claude-haiku-5-5.low",
        "anthropic.claude-haiku-5-5.medium",
        "pi.anthropic.claude-haiku-5-5.low",
        "pi.anthropic.claude-haiku-5-5.medium",
    ],
}

# Gemini 4 Carbon and Argon: the promo ended 30 Nov 2026, so the current list price is stored.
# The promo history is kept as a highlight.
CURRENT_LIST_PRICES: dict[str, tuple[str, str]] = {
    "gemini-4-carbon": ("4.00", "20.00"),
    "gemini-4-argon": ("4.00", "20.00"),
}
PROMO_HIGHLIGHT = (
    "Pricing: the list price from 1 Dec 2026 is $4/$20. The promo of $2/$10 ran through 30 Nov 2026. "
    "The cached input rate is the promo figure; the document states no later cached rate."
)
UNDATED_HIGHLIGHT = (
    f"Source: the explorer document is undated; benchmark dates are the extraction date ({DOCUMENT_AS_OF})."
)

# Price cliffs stated in the document as a token threshold. The threshold is the input size
# above which the repriced rates apply. Cached rates are not stated for these cliffs.
PRICE_CLIFFS: dict[str, list[tuple[int, str, str]]] = {
    "gpt-6-2-astra": [(272_000, "16", "60")],
    "gpt-6-2-sol": [(272_000, "4", "15")],
    "gpt-6-1-terra": [(272_000, "2", "7.50")],
    "gpt-6-luna": [(272_000, "0.20", "0.75")],
    "claude-haiku-5-5": [(100_000, "0.50", "2.50")],
    "meta-muse-ember": [(200_000, "0.30", "1.50")],
    # The document says ">=200K"; it is stored as 200000, which reads as "above", so a request of
    # exactly 200,000 input tokens may differ from the document.
    "grok-4-7": [(200_000, "4", "12")],
}

# Api identifiers the document writes in a form that does not split cleanly on " / ".
API_MODEL_IDS: dict[str, list[str]] = {
    "glm-5-3": ["glm-5.3", "zai-org/GLM-5.3"],
    "glm-5-3-flash": ["glm-5.3-flash", "glm-5.3-flashx", "glm-5.3-flashx-legal"],
    "qwen3-8-flash-next": ["Qwen/Qwen3.8-Flash-Next", "qwen3.8-flash"],
    "qwen4-35b-a3b": ["Qwen/Qwen4-35B-A3B", "unsloth/Qwen4-35B-A3B-GGUF", "qwen4-35b-a3b"],
    "gemma-4-31b-12b": ["google/gemma-4-31b-it", "gemma-4-12b-it"],
    "gpt-oss-120b-20b": ["gpt-oss-120b", "gpt-oss-20b"],
}

# Benchmark text that lists several benchmarks in one comma-separated run. The item parser
# would attribute the first figure to the wrong name, so these fields are not carried over.
UNSPLIT_BENCHMARK_FIELDS: dict[str, tuple[str, ...]] = {
    "gemma-4-31b-12b": ("vendorBench",),
    "gpt-oss-120b-20b": ("vendorBench",),
}

# Items that state two figures for two benchmarks ("A / B: x% / y%"). Each figure becomes its own
# benchmark; text after the item (a comparison, say) is kept as a note.
PAIRED_BENCHMARKS: dict[str, list[tuple[str, list[tuple[str, str]]]]] = {
    "gemini-4-carbon": [
        ("FrontierMath T1–3 / T4: 90.5% / 95.1%", [("FrontierMath T1–3", "90.5%"), ("FrontierMath T4", "95.1%")]),
    ],
    "qwen4-35b-a3b": [
        (
            "AA-Omniscience Acc / Non-Hallucination: 18.93% / 79.56%",
            [("AA-Omniscience Acc", "18.93%"), ("AA-Omniscience Non-Hallucination", "79.56%")],
        ),
    ],
}

# Values that state an overall rank: "(#N)", "#N overall", or "(#N of M;" / "(#N of M)".
# A bucket or subscore rank ("#1 of 6 open-weights ...", "#1 Agentic ...") is not an overall rank.
_OVERALL_RANK_PATTERNS = (
    re.compile(r"\(#(\d+)\)"),
    re.compile(r"#(\d+) overall\b"),
    re.compile(r"\(#(\d+) of \d+[);]"),
)

# Modality statements the input-side parse cannot read. The two Gemma sizes state different
# inputs; the card lists their union.
MODALITY_OVERRIDES: dict[str, list[str]] = {
    "gemma-4-31b-12b": ["text", "image", "audio", "video"],
}

# Domain names in the document, mapped to the domain labels the card schema accepts.
DOMAIN_LABELS = {
    "Software Engineering (Complex PRs & Architecture)": "software engineering",
    "Web Development, Frontend & UI / 3D Design": "web and design",
    "Scientific Research, Math & Formal Proofs": "science and math",
    "Legal, Finance, Tax & Corporate Deliverables": "legal and finance",
    "Multi-App Automation, Browser & Computer Use": "computer use",
    "Defensive Cybersecurity & Vulnerability Auditing": "cybersecurity",
    "Ultra-Long-Context Analysis (256K–1M Tokens)": "long context",
    "Full Multimodality (Audio + Video + Image) & Voice": "multimodal and voice",
    "Classification, Extraction, RAG & High-Volume Routing": "classification and extraction",
}

# Which cards each routing-matrix cell names. Models the matrix mentions but the card
# list does not hold (GLM-5V-Turbo, Gemini 3.5 Flash-Lite, GPT-Live-1.1, and similar)
# are left out.
DOMAIN_ROLES: dict[str, dict[str, list[str]]] = {
    "software engineering": {
        "ceiling": ["claude-fable-5-2", "claude-opus-5-5"],
        "default": ["gemini-4-neon", "gpt-6-2-sol"],
        "subagent": ["gemini-4-hydrogen", "claude-haiku-5-5"],
        "open_weights": ["kimi-k3-1-pro", "qwen3-8-flash-next", "qwen4-35b-a3b"],
    },
    "web and design": {
        "ceiling": ["claude-opus-5-5", "claude-fable-5-2", "gpt-6-2-astra"],
        "default": ["qwen4-max", "claude-sonnet-5-5"],
        "subagent": ["claude-haiku-5-5"],
        "open_weights": ["glm-5-3-flash", "qwen3-8-flash-next", "qwen4-35b-a3b"],
    },
    "science and math": {
        "ceiling": ["gpt-6-2-astra", "claude-fable-5-2"],
        "default": ["gemini-4-neon", "gpt-6-2-sol"],
        "subagent": ["gemini-4-hydrogen"],
        "open_weights": ["kimi-k3-1-pro", "qwen3-8-flash-next", "gemma-4-31b-12b"],
    },
    "legal and finance": {
        "ceiling": ["gpt-6-2-astra", "claude-opus-5-5"],
        "default": ["gemini-4-neon", "claude-sonnet-5-5"],
        "subagent": ["qwen4-max", "glm-5-3-flash"],
        "open_weights": ["kimi-k3-1-pro", "glm-5-3-flash"],
    },
    "computer use": {
        "ceiling": ["gemini-4-neon", "claude-fable-5-2"],
        "default": ["gpt-6-1-terra", "gemini-4-hydrogen"],
        "subagent": ["claude-haiku-5-5", "meta-muse-ember"],
        "open_weights": ["kimi-k3-1-pro", "glm-5-3-flash", "qwen4-35b-a3b"],
    },
    "cybersecurity": {
        "ceiling": ["gemini-4-neon", "gemini-4-carbon", "claude-fable-5-2"],
        "default": ["gemini-4-carbon", "gemini-4-neon"],
        "subagent": ["glm-5-3"],
        "open_weights": ["glm-5-3", "mistral-large-4"],
    },
    "long context": {
        "ceiling": ["gemini-4-carbon", "gemini-4-neon"],
        "default": ["claude-sonnet-5-5", "gemini-4-hydrogen"],
        "subagent": ["qwen4-35b-a3b", "qwen3-8-flash-next", "glm-5-3-flash"],
        "open_weights": ["qwen4-35b-a3b", "deepseek-v4-1-flash"],
    },
    "multimodal and voice": {
        "ceiling": ["gemini-4-neon", "gemini-4-carbon", "gemini-4-argon"],
        "default": ["gemini-4-hydrogen"],
        "subagent": ["meta-muse-ember"],
        "open_weights": ["gemma-4-31b-12b"],
    },
    "classification and extraction": {
        "ceiling": ["claude-sonnet-5-5"],
        "default": ["meta-muse-ember", "gpt-6-luna"],
        "subagent": ["qwen4-35b-a3b"],
        "open_weights": ["qwen4-35b-a3b", "qwen3-8-flash-next", "gpt-oss-120b-20b"],
    },
}
ROLE_NAMES = {"ceiling": "ceiling", "defaultProd": "default", "subagent": "subagent", "openWeights": "open_weights"}

_MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], start=1)}

# Runs the document's own JavaScript in an empty context and prints the two data arrays as JSON.
_NODE_EVALUATE = (
    'const fs = require("fs"); const vm = require("vm");'
    'const src = fs.readFileSync(0, "utf8");'
    'const result = vm.runInNewContext(src + "\\n({ MODELS, ROUTING_DOMAINS })", {});'
    "process.stdout.write(JSON.stringify(result));"
)


class ConvertError(ValueError):
    """The explorer document is not in the shape this converter reads."""


def _read_document_data(html: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    models_match = re.search(r"const MODELS = (\[.*?\n\]);", html, re.S)
    domains_match = re.search(r"const ROUTING_DOMAINS = (\[.*?\n\]);", html, re.S)
    if models_match is None or domains_match is None:
        raise ConvertError("the document has no MODELS or ROUTING_DOMAINS array")
    # Price literals are read as strings so that 8.00 keeps its written form.
    models_js = re.sub(r"\b(priceIn|priceOut|cachedIn): ([0-9]+(?:\.[0-9]+)?)", r'\1: "\2"', models_match.group(1))
    source = f"const MODELS = {models_js};\nconst ROUTING_DOMAINS = {domains_match.group(1)};"
    completed = subprocess.run(
        ["node", "-e", _NODE_EVALUATE],
        input=source,
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(completed.stdout)
    return data["MODELS"], data["ROUTING_DOMAINS"]


def _decimal_text(value: str, label: str) -> str:
    try:
        Decimal(value)
    except InvalidOperation as exc:
        raise ConvertError(f"{label} is not a decimal: {value!r}") from exc
    return value


def _tokens_from(text: str, label: str) -> int:
    explicit = re.search(r"\d{1,3}(?:,\d{3})+", text)
    if explicit:
        return int(explicit.group(0).replace(",", ""))
    match = re.search(r"(\d+(?:\.\d+)?)\s*([KM])\b", text)
    if match is None:
        raise ConvertError(f"{label} has no token count: {text!r}")
    scale = 1_000 if match.group(2) == "K" else 1_000_000
    return int(Decimal(match.group(1)) * scale)


def _max_output(text: str) -> int:
    # "262K think + 131K out" states the output limit before the word "out".
    stated = re.search(r"(\d+(?:\.\d+)?)\s*([KM])\s+out\b", text)
    if stated:
        scale = 1_000 if stated.group(2) == "K" else 1_000_000
        return int(Decimal(stated.group(1)) * scale)
    return _tokens_from(text, "maxOut")


def _knowledge_cutoff(text: str) -> str | None:
    # A cutoff naming two models (or a bare year) cannot be stored as one date.
    if "/" in text:
        return None
    dated = re.search(r"([A-Za-z]{3})[a-z]*\s+(?:(\d{1,2}),\s*)?(\d{4})", text)
    if dated is None or dated.group(1).lower() not in _MONTHS:
        return None
    day = int(dated.group(2)) if dated.group(2) else 1
    return date(int(dated.group(3)), _MONTHS[dated.group(1).lower()], day).isoformat()


def _modalities(key: str, text: str) -> list[str]:
    if key in MODALITY_OVERRIDES:
        return MODALITY_OVERRIDES[key]
    inputs = text.split("->")[0]
    inputs = re.sub(r"\([^)]*\)", "", inputs)
    tags: list[str] = []
    for part in re.split(r"[,/]", inputs):
        tag = re.sub(r"^native\s+", "", part.strip().lower()).replace("text-only", "text")
        if tag and tag not in tags:
            tags.append(tag)
    return tags


def _split_items(text: str) -> list[str]:
    """Split on semicolons that are outside parentheses."""
    items: list[str] = []
    depth = 0
    current = ""
    for char in text:
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        if char == ";" and depth == 0:
            items.append(current.strip())
            current = ""
            continue
        current += char
    if current.strip():
        items.append(current.strip())
    return [item for item in items if item]


def _overall_rank(value: str) -> int | None:
    for pattern in _OVERALL_RANK_PATTERNS:
        match = pattern.search(value)
        if match:
            return int(match.group(1))
    return None


def _benchmarks(model: dict[str, Any], skipped: list[str], notes: list[str]) -> list[dict[str, Any]]:
    """Benchmarks from the document's text. Non-overall ranks and paired-figure remainders go to notes."""
    benchmarks: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    def add(item: str, source_kind: str) -> None:
        name, separator, value = item.partition(": ")
        number = re.search(r"\d[\d,]*(?:\.\d+)?", value)
        if not separator or number is None:
            skipped.append(f"{model['id']} {source_kind}: {item}")
            return
        name = name.strip()
        marker = (name.lower(), source_kind)
        if marker in seen:
            skipped.append(f"{model['id']} {source_kind} duplicate name: {item}")
            return
        seen.add(marker)
        if "%" in value[number.end():number.end() + 2]:
            unit = "percent"
        elif "Elo" in value:
            unit = "Elo"
        else:
            unit = "score"
        rank = _overall_rank(value)
        if len(re.findall(r"#\d+", value)) > (1 if rank is not None else 0):
            notes.append(f"{name}: {value}")
        benchmarks.append({
            "name": name,
            "score": float(number.group(0).replace(",", "")),
            "unit": unit,
            "rank": rank,
            "source_kind": source_kind,
            "as_of": DOCUMENT_AS_OF,
        })

    for field, source_kind in (("independentBench", "independent"), ("vendorBench", "vendor")):
        if field in UNSPLIT_BENCHMARK_FIELDS.get(model["id"], ()):
            skipped.append(f"{model['id']} {source_kind} (whole text, several benchmarks in one run): {model[field]}")
            continue
        for item in _split_items(model.get(field, "")):
            for prefix, pieces in PAIRED_BENCHMARKS.get(model["id"], []):
                if item.startswith(prefix):
                    remainder = item[len(prefix):].strip(" ()")
                    if remainder:
                        notes.append(f"{pieces[0][0]}: {remainder}")
                    for name, value in pieces:
                        add(f"{name}: {value}", source_kind)
                    break
            else:
                add(item, source_kind)
    return benchmarks


def _provider(model: dict[str, Any]) -> str:
    provider = model["provider"]
    if provider != "Peers":
        return provider
    # "Peers" is the document's grouping label; the tier names the company.
    tier = re.search(r"\(([^)]+)\)\s*$", model["tier"])
    if tier is None:
        raise ConvertError(f"{model['id']} is grouped as Peers without a provider in its tier")
    return tier.group(1)


def _card(model: dict[str, Any], skipped: list[str]) -> dict[str, Any]:
    notes: list[str] = []
    key = model["id"]
    weights = "open" if model["weights"] == "OPEN" else "closed"
    price_cliffs = [
        {"threshold_tokens": threshold, "input_per_million": _decimal_text(inp, key),
         "output_per_million": _decimal_text(out, key)}
        for threshold, inp, out in PRICE_CLIFFS.get(key, [])
    ]
    price_in, price_out = CURRENT_LIST_PRICES.get(key, (model["priceIn"], model["priceOut"]))
    pricing: dict[str, Any] = {
        "currency": "USD",
        "input_per_million": _decimal_text(price_in, key),
        "output_per_million": _decimal_text(price_out, key),
        "cached_input_per_million": _decimal_text(model["cachedIn"], key),
        "cliffs": price_cliffs,
    }
    speed: dict[str, Any] = {"output_tokens_per_second": float(model["speedTps"])}
    if "wallTimeMin" in model:
        speed["typical_task_seconds"] = float(Decimal(str(model["wallTimeMin"])) * 60)
    cutoff = _knowledge_cutoff(model.get("cutoff", ""))
    card: dict[str, Any] = {
        "key": key,
        "name": model["name"],
        "provider": _provider(model),
        "tier_label": model["tier"],
        "api_model_ids": API_MODEL_IDS.get(key) or [part.strip() for part in model["apiId"].split(" / ")],
        "weights": weights,
        "license": model["license"],
        "pricing": pricing,
        "context_window": _tokens_from(model["context"], f"{key} context"),
        "max_output_tokens": _max_output(model["maxOut"]),
        "knowledge_cutoff": cutoff,
        "modalities": _modalities(key, model["modalities"]),
        "speed": speed,
        "benchmarks": _benchmarks(model, skipped, notes),
        "domain_strengths": [],
        "highlights": [
            *model.get("highlights", []),
            f"Note: {model['cliffNote']}",
            *[f"Benchmark detail: {note}" for note in notes],
            *([PROMO_HIGHLIGHT] if key in CURRENT_LIST_PRICES else []),
            UNDATED_HIGHLIGHT,
        ],
        "verdict": model["verdict"],
    }
    if key in CLAUDE_CATALOG_KEYS:
        card["catalog_keys"] = CLAUDE_CATALOG_KEYS[key]
    return card


def convert_document(html: str) -> tuple[list[dict[str, Any]], list[str]]:
    """Return the card batch in document order, and the benchmark items that were not carried over."""
    models, domains = _read_document_data(html)
    skipped: list[str] = []
    cards = [_card(model, skipped) for model in models]
    by_key = {card["key"]: card for card in cards}

    for domain in domains:
        label = DOMAIN_LABELS.get(domain["domain"])
        if label is None:
            raise ConvertError(f"no domain label for {domain['domain']!r}")
        roles = DOMAIN_ROLES[label]
        for field, role in ROLE_NAMES.items():
            entry = domain[field]
            note = entry["metric"].rstrip(". ") + ". " + entry["note"]
            for card_key in roles[role]:
                if card_key not in by_key:
                    raise ConvertError(f"routing matrix names {card_key!r}, which is not a card")
                by_key[card_key]["domain_strengths"].append({"domain": label, "role": role, "note": note})

    for card in cards:
        seen_roles = [(item["domain"], item["role"]) for item in card["domain_strengths"]]
        if len(seen_roles) != len(set(seen_roles)):
            raise ConvertError(f"{card['key']} repeats a domain role")
    return cards, skipped


def write_batch(cards: list[dict[str, Any]], path: Path) -> None:
    path.write_text(json.dumps({"cards": cards}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_batch(path: Path) -> list[dict[str, Any]]:
    cards = json.loads(path.read_text(encoding="utf-8"))["cards"]
    if not isinstance(cards, list) or not cards:
        raise ConvertError(f"{path} holds no cards")
    return cards


Sender = Callable[[str, str, dict[str, str], dict[str, Any]], tuple[int, Any]]


def reason_headers(reason: str) -> dict[str, str]:
    """The headers that carry ``reason``: printable ASCII as it is, any other text encoded, with no character changed.

    The encoded form is the base64url of the UTF-8 bytes, without padding, with an empty X-Agent-Rationale beside it.
    Bytes of a command-line argument that are not UTF-8 are sent as they are, and the server refuses them.
    """
    if all(" " <= character <= "~" for character in reason):
        return {"X-Agent-Rationale": reason}
    encoded = base64.urlsafe_b64encode(reason.encode("utf-8", "surrogateescape")).rstrip(b"=").decode("ascii")
    return {"X-Agent-Rationale": "", "X-Agent-Rationale-Base64": encoded}


def import_request(cards: list[dict[str, Any]], *, dry_run: bool, rationale: str, correlation_id: str,
                   api_key: str) -> tuple[dict[str, str], dict[str, Any]]:
    digest = hashlib.sha256(json.dumps(cards, sort_keys=True).encode()).hexdigest()[:16]
    headers = {
        "X-Agent-API-Key": api_key,
        "Idempotency-Key": f"model-cards-import-{'dry' if dry_run else 'apply'}-{digest}",
        **reason_headers(rationale),
        "X-Correlation-ID": correlation_id,
    }
    return headers, {"dry_run": dry_run, "cards": cards}


def run_import(send: Sender, base_url: str, cards: list[dict[str, Any]], *, apply: bool, rationale: str,
               correlation_id: str, api_key: str) -> dict[str, Any]:
    """Dry run first. The real import runs only when apply is set and the dry run refuses nothing."""
    dry_headers, dry_body = import_request(cards, dry_run=True, rationale=rationale,
                                           correlation_id=correlation_id, api_key=api_key)
    status, dry_report = send("POST", base_url.rstrip("/") + IMPORT_PATH, dry_headers, dry_body)
    if status != 200:
        raise RuntimeError(f"dry run returned HTTP {status}: {dry_report}")
    if not apply or dry_report["refused"]:
        return {"dry_run": dry_report, "applied": None}
    real_headers, real_body = import_request(cards, dry_run=False, rationale=rationale,
                                             correlation_id=correlation_id, api_key=api_key)
    status, applied = send("POST", base_url.rstrip("/") + IMPORT_PATH, real_headers, real_body)
    if status != 200:
        raise RuntimeError(f"import returned HTTP {status}: {applied}")
    return {"dry_run": dry_report, "applied": applied}


def _urllib_sender(method: str, url: str, headers: dict[str, str], body: dict[str, Any]) -> tuple[int, Any]:
    request = urllib.request.Request(url, method=method, data=json.dumps(body).encode(),
                                     headers={**headers, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return response.status, json.loads(response.read() or b"null")
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read() or b"null")


def _summarize(report: dict[str, Any]) -> str:
    lines = [
        f"dry_run={report['dry_run']} created={len(report['created'])} updated={len(report['updated'])} "
        f"unchanged={len(report['unchanged'])} refused={len(report['refused'])}",
    ]
    for name in ("created", "updated", "unchanged"):
        if report[name]:
            lines.append(f"  {name}: {', '.join(report[name])}")
    for refusal in report["refused"]:
        lines.append(f"  refused index={refusal['index']} key={refusal.get('key')} code={refusal['code']}: "
                     f"{refusal['message']}")
        for error in refusal.get("errors", []):
            lines.append(f"    {error['field']}: {error['message']}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)

    convert = commands.add_parser("convert", help="write the card batch from the explorer document")
    convert.add_argument("--explorer", type=Path, required=True, help="path to the explorer HTML document")
    convert.add_argument("--out", type=Path, default=DEFAULT_CARDS, help="batch file to write")

    imports = commands.add_parser("import", help="dry run, then optionally apply, a card batch")
    imports.add_argument("--cards", type=Path, default=DEFAULT_CARDS, help="batch file to load")
    imports.add_argument("--base-url", required=True, help="API origin, for example http://127.0.0.1:8000")
    imports.add_argument("--apply", action="store_true", help="run the real import after a clean dry run")
    imports.add_argument("--rationale", default="Load the model cards from the routing explorer.")
    imports.add_argument("--correlation-id", default="model-cards-explorer-import")

    args = parser.parse_args(argv)
    if args.command == "convert":
        cards, skipped = convert_document(args.explorer.read_text(encoding="utf-8"))
        write_batch(cards, args.out)
        print(f"wrote {len(cards)} cards to {args.out}")
        for item in skipped:
            print(f"not carried over: {item}")
        return 0

    api_key = os.environ.get(API_KEY_ENV)
    if not api_key:
        print(f"set {API_KEY_ENV} to an agent key with the catalog:write scope", file=sys.stderr)
        return 2
    cards = load_batch(args.cards)
    result = run_import(_urllib_sender, args.base_url, cards, apply=args.apply, rationale=args.rationale,
                        correlation_id=args.correlation_id, api_key=api_key)
    print(_summarize(result["dry_run"]))
    if result["applied"] is not None:
        print("applied:")
        print(_summarize(result["applied"]))
    elif args.apply:
        print("not applied: the dry run refused cards", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
