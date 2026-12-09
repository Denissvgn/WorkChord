# Researching a new model card

This page holds a prompt for a research agent. The agent researches one model and returns a card batch that `POST /api/agent/model-cards/import` accepts. The field rules follow `ModelCardImportItem` in `backend/app/schemas/model_card.py`; see [model cards](model-cards.md) for the API. When the schema changes, update this prompt with it.

## How to use it

1. Copy the prompt below and replace `<MODEL NAME>` with the model to research. To research several models in one batch, name each one and ask for one card per model (at most 100 cards).
2. Save only the JSON code block from the agent's answer as a batch file, for example `scripts/model_cards/<key>.json`. The notes after the block are for you, not for the import.
3. Fill in `catalog_keys` with the routing catalog keys the card describes (`GET /api/agent/model-catalog` lists them), or leave the list empty. Each key must already exist, and only one active card may describe a catalog entry.
4. Run the import without `--apply` to get the dry-run report:

   ```bash
   WORKCHORD_AGENT_API_KEY=<key with catalog:write> .venv/bin/python scripts/model_cards/explorer_cards.py import --cards scripts/model_cards/<key>.json --base-url <server origin> --rationale "Add the <MODEL NAME> model card."
   ```

5. Fix anything listed under `refused`, then run the same command with `--apply`. The script runs a dry run first and imports only when nothing is refused.

A card whose key already exists is replaced whole. Add `"expected_revision": <n>` to the card so the import refuses it if the stored card has changed since you read it.

## Prompt

````text
You are a research agent. Build one model card for <MODEL NAME> that a server will import. Your answer must start with a single JSON code block shaped like {"cards": [ <card> ]}; the only other text allowed is the list described under Output, after the block. Every fact needs a public source. Never guess: if you can't verify an optional field, leave it out. Don't fill it with an estimate.

## Fields (unknown fields are rejected; prices are non-negative decimal STRINGS with at most 12 decimal places; dates are YYYY-MM-DD)

Required:
- key: stable lowercase id made from the model id, with hyphens as separators. Allowed characters are lowercase letters, digits, dots, hyphens and underscores; it must start and end with a letter or digit; max 120 characters. Examples: "claude-opus-5-5", "gpt-6-2-astra", "qwen4-35b-a3b".
- name: the vendor's display name (max 255).
- provider: the company, e.g. "Anthropic", "OpenAI", "Google", "Alibaba" (max 120).

Optional, but fill each one you can verify:
- tier_label: a short positioning label, e.g. "Frontier", "Fast / Cheap", "Flagship / Coding Leader" (max 120).
- api_model_ids: the exact strings used to call the model's API, no duplicates, at most 20.
- weights: "open" or "closed". If "open", license is REQUIRED.
- license: e.g. "Apache-2.0", "Proprietary API" (max 255).
- pricing: list price per 1M tokens:
    {"currency":"USD","input_per_million":"3.00","output_per_million":"15.00",
     "cached_input_per_million":"0.30","effective_date":"YYYY-MM-DD","effective_until":"YYYY-MM-DD",
     "cliffs":[{"threshold_tokens":200000,"input_per_million":"6","output_per_million":"22.5","cached_input_per_million":"0.6"}]}
  input_per_million and output_per_million are required whenever pricing is present. currency is a three-letter code.
  effective_date: the date the price took effect. effective_until: the last day it applies, only when an end is announced (for example a promotion). It must not be before effective_date.
  A card holds one price. Use the price that applies today. If a promotion is running, store it with effective_until and put the list price after it in a highlight. Put batch or regional prices in a highlight.
  cliffs are long-context repricing tiers. threshold_tokens is the INPUT size above which the new rates apply. Don't repeat a threshold. At most 10.
- context_window: integer number of tokens.
- max_output_tokens: integer. It must be <= context_window.
- knowledge_cutoff: date. If the vendor gives only a month, use the 1st of that month and say so in a highlight.
- modalities: lowercase input types. Use the values we already use: text, image, audio, video, pdf, files, office, odf.
- speed: {"output_tokens_per_second": number, "typical_task_seconds": number}. Give at least one. Prefer independent measurements (e.g. Artificial Analysis).
- benchmarks: at most 50, each
    {"name":"SWE-bench Pro","score":61.2,"unit":"percent","rank":3,"source_kind":"independent","as_of":"YYYY-MM-DD"}
  unit is "percent", "score", "Elo" or similar.
  rank is the model's leaderboard position (1 = best). Use null if no ranking is published.
  source_kind: "independent" for third-party leaderboards (Artificial Analysis, LMArena, Vals, Epoch, Scale, ARC Prize…), "vendor" for figures from the vendor's own announcement.
  as_of: the date the figure was published or last updated. Use null only when the source states no date; never put today's date in its place.
  The same (name, source_kind, as_of) may appear only once, and only one undated score per name and source_kind. Names are compared ignoring case. Keep the leaderboard's exact benchmark name and version (e.g. "Terminal-Bench 4.0", "GPQA Diamond").
- domain_strengths: at most 50, each {"domain":"...","title":"...","role":"...","note":"one or two sentences, with the evidence"}.
  domain: use these existing domains where they fit: software engineering, computer use, science and math, long context, multimodal and voice, web and design, legal and finance, cybersecurity, classification and extraction.
  title: optional readable name for the domain (max 120); leave it out unless it adds something the domain key doesn't say.
  role: "ceiling" (the best available for this domain), "default" (the sensible everyday pick), "subagent" (cheap and fast for delegated work), "open_weights" (the best open option).
  Each (domain, role) pair may appear only once. Only claim a role that the benchmarks you list support.
- highlights: at most 20 short factual notes, each <= 500 characters (release date, promotion or batch pricing, notable limits, caveats about the data).
- verdict: 1–3 sentences on when to choose this model over the others (max 4000).
- sources: at most 30, each {"title":"...","url":"https://..."}. Include the vendor model page, the pricing page, the API docs, and every leaderboard you took a figure from.
- verified_on: today's date (YYYY-MM-DD).
- catalog_keys: leave this as []. The operator fills it in, because each key must already exist on the server.

## Rules
- Look for the latest official model id, prices and limits on the vendor's own pages. Then add independent leaderboards for benchmarks and speed.
- Copy numbers exactly. Don't round, convert or average them.
- If two sources disagree, use the more recent primary source and note the conflict in a highlight.
- Check the JSON yourself before you answer: it parses, has no extra fields, prices are strings, and max_output_tokens <= context_window.

## Output
1. The JSON code block {"cards":[...]}.
2. After the block, outside it, a short list of fields you left empty, and why.
````
