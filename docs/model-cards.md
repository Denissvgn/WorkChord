# Model cards API

A model card is reference material for choosing a model: what it is good at, what it costs and how fast it is. Cards are separate from the routing model catalog (`/api/agent/model-catalog`). A card names the routing catalog entries it describes by catalog key, and a card never changes a routing decision.

All routes are under `/api`.

## Authority

| Action | Routes | Needs |
| --- | --- | --- |
| Read | `GET /agent/model-cards`, `GET /agent/model-cards/{key}` | An agent key with `planning:read`, `team:read`, `tasks:read` or `catalog:write`, or the admin key. Cards hold no secrets. |
| Write | `POST /agent/model-cards`, `PATCH /agent/model-cards/{key}`, `POST /agent/model-cards/{key}/retire`, `POST /agent/model-cards/import` | The admin key, an agent with the `admin` scope, or an agent with the `catalog:write` scope. |

Every write carries the headers the other catalog commands use: `Idempotency-Key`, `X-Agent-Rationale` and `X-Correlation-ID`. A reason that is not printable ASCII is sent as [Send a reason in any language](agent-team-setup.md#send-a-reason-in-any-language) says. Each change is audited as an `agent.model_card_changed` event. A repeated command from a stored agent actor replays its receipt.

## Rules

- `key` is the card's stable lowercase name and never changes. A duplicate key is refused with 409 (`model_card_exists`).
- A new card has revision 1. `PATCH` and retire require `expected_revision`; a stale one is refused with 409 (`model_card_revision_conflict`, naming `current_revision`).
- A body that is not valid is refused with 422. The response lists each offending field in `detail[].loc`.
- `catalog_keys` must name existing routing catalog entries; an unknown key is refused with 422 naming `catalog_keys`. At most one active card may describe a catalog entry; another active holder is refused with 409 (`model_card_catalog_key_in_use`). Retiring a card releases its entries.
- Prices are exact decimals per million tokens, up to 12 decimal places, and are returned as strings.
- Retiring keeps the card readable with `state: "retired"`. A retired card cannot be updated.
- Use **Team → Model cards → Import model cards** to preview a JSON batch, review each result and apply accepted changes. The **Manage model cards** shortcut in Models opens the same tab. For new keys, send `"create_only": true` on both preview and apply. For replacements, send the observed `expected_revision` instead. A concurrent change then requires a fresh review.
- Choose **Retire card** beside an active card, enter the reason and confirm. Use the **Card status** filter to view retired cards.
- Retirement removes a card from active comparisons. Future cost estimates may lose a price until another active card supplies it. Existing bindings, assignments and booked charges remain intact.
- A card linked to catalog entries is named in the `model_cards` list of `GET /agent/model-catalog` and `GET /agent/model-catalog/{key}`.

## Routes

### List: `GET /agent/model-cards`

Active cards ordered by key. Every filter given must match.

| Query | Meaning |
| --- | --- |
| `provider` | Provider name, case-insensitive. |
| `domain` | A domain the card states a strength for. |
| `modality` | A modality the card lists. |
| `max_input_price`, `max_output_price` | Price ceiling per million tokens; cards without a price are left out. |
| `catalog_key` | The routing catalog key the card describes. |
| `include_retired` | Also list retired cards. |

### Read: `GET /agent/model-cards/{key}`

One card, retired or not. 404 when the key is unknown.

### Add: `POST /agent/model-cards`

Returns 201 with a receipt whose `result` is the card at revision 1.

### Change: `PATCH /agent/model-cards/{key}`

Send `expected_revision` and the fields to replace. A list is replaced whole; `null` clears an optional field (`pricing`, `speed`, `verdict` and similar). A change that leaves the card as it is is refused with 409 (`model_card_no_change`).

### Retire: `POST /agent/model-cards/{key}/retire`

Body `{"expected_revision": 3}`.

### Import: `POST /agent/model-cards/import`

Body `{"dry_run": true, "cards": [ ... ]}` with 1 to 100 cards, each shaped like a new card. A card whose key is new is created; a card whose key exists replaces it. An item may carry `expected_revision` to be refused when the stored card has moved on. Each card is checked alone, so a refused card does not stop the others. The report lists `created`, `updated`, `unchanged` (content already matches; the revision stays) and `refused` (with `index`, `key`, `code`, `message` and per-field `errors`). A dry run returns the same report and writes nothing; a real import applies the created and updated cards and records one audit event. An import stores no replay receipt; repeating a batch is safe because cards whose content already matches come back as `unchanged` and keep their revision. A change that breaks a rule between fields (for example `max_output_tokens` above `context_window`, or open weights without a `license`) is refused with 422 naming the field.

## Card fields

| Field | Notes |
| --- | --- |
| `key`, `name`, `provider`, `tier_label` | Identity. `provider` and `name` are required. |
| `api_model_ids` | Identifiers used to call the model. |
| `weights`, `license` | `open` or `closed`; a licence is required for open weights. |
| `pricing` | `currency`, `input_per_million`, `output_per_million`, `cached_input_per_million`, `effective_date`, `effective_until` and `cliffs`. `effective_until` is the last day the prices apply, such as the end of a promotion; it must not fall before `effective_date`. A card holds one price; record a new price by replacing it. |
| `pricing.cliffs[]` | `threshold_tokens` and the repriced `input_per_million`, `output_per_million`, `cached_input_per_million` above it. |
| `context_window`, `max_output_tokens`, `knowledge_cutoff` | Limits and date. |
| `modalities` | Lowercase tags such as `text`, `image`. |
| `speed` | `output_tokens_per_second` and `typical_task_seconds`. |
| `benchmarks[]` | `name`, `score`, `unit`, `rank`, `source_kind` (`independent` or `vendor`), `as_of`. `as_of` may be null when the source states no date; the card then shows the score as undated. A card lists one score per name, source kind and date, and one undated score per name and source kind. |
| `domain_strengths[]` | `domain`, `title`, `role` (`ceiling`, `default`, `subagent`, `open_weights`) and `note`. `title` is an optional readable name shown in place of the domain key; filters still match the key. |
| `highlights`, `verdict` | Short notes. |
| `sources[]`, `verified_on` | Where the facts came from and when they were checked. |
| `catalog_keys` | Routing catalog keys the card describes. |
| `state`, `revision` | Returned only: `active` or `retired`, and the current revision. |

## Example

```http
POST /api/agent/model-cards
X-Agent-API-Key: <key>
Idempotency-Key: card-example-large-1
X-Agent-Rationale: Add the current frontier model to the reference.
X-Correlation-ID: cards-2026-12-06
Content-Type: application/json
```

```json
{
  "key": "example-large",
  "name": "Example Large",
  "provider": "Example",
  "tier_label": "Frontier",
  "api_model_ids": ["example-large-2026-11"],
  "weights": "closed",
  "pricing": {
    "currency": "USD",
    "input_per_million": "5",
    "output_per_million": "25",
    "cached_input_per_million": "0.5",
    "effective_date": "2026-11-01",
    "cliffs": [
      {"threshold_tokens": 200000, "input_per_million": "10", "output_per_million": "37.5"}
    ]
  },
  "context_window": 1000000,
  "max_output_tokens": 128000,
  "knowledge_cutoff": "2026-06-01",
  "modalities": ["text", "image"],
  "speed": {"output_tokens_per_second": 70, "typical_task_seconds": 95},
  "benchmarks": [
    {
      "name": "Agentic coding suite",
      "score": 81.5,
      "unit": "percent",
      "rank": 2,
      "source_kind": "independent",
      "as_of": "2026-11-20"
    }
  ],
  "domain_strengths": [
    {"domain": "coding", "role": "ceiling", "note": "Best on long refactors."},
    {"domain": "review", "role": "default"}
  ],
  "highlights": ["Strong long-horizon planning"],
  "verdict": "Use for the hardest tasks.",
  "sources": [{"title": "Vendor model page", "url": "https://example.com/models/large"}],
  "verified_on": "2026-12-01",
  "catalog_keys": ["example.large.high"]
}
```

The response is 201 with a receipt:

```json
{
  "operation": "model_card.create",
  "actor_id": 7,
  "target_type": "model_card",
  "target_id": 1,
  "idempotency_key": "card-example-large-1",
  "rationale": "Add the current frontier model to the reference.",
  "correlation_id": "cards-2026-12-06",
  "authoritative_revision": 1,
  "audit_event_ids": [412],
  "result": {"id": 1, "key": "example-large", "state": "active", "revision": 1, "catalog_keys": ["example.large.high"], "...": "the card as written above"}
}
```

## Researching a new card

[Researching a new model card](model-card-research-prompt.md) holds a prompt that has a research agent return a card batch ready for import, and the steps to load it.
