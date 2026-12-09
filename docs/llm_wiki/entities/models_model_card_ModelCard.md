# ModelCard

**Location:** `backend/app/models/model_card.py:35`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_model_card](../modules/models_model_card.md)

## Description

One reference card for a model, separate from routing catalog entries.

A card describes a model for people choosing one; it never changes a
routing decision. It names the routing catalog entries it describes through
``catalog_links``. Retiring a card keeps it readable.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `key` | `Mapped[str]` | `mapped_column(String(120), nullable=False)` | — |
| `name` | `Mapped[str]` | `mapped_column(String(255), nullable=False)` | — |
| `provider` | `Mapped[str]` | `mapped_column(String(120), nullable=False)` | — |
| `tier_label` | `Mapped[Optional[str]]` | `mapped_column(String(120))` | — |
| `api_model_ids` | `Mapped[list[Any]]` | `mapped_column(JSON, default=list, nullable=False)` | — |
| `weights` | `Mapped[str]` | `mapped_column(String(20), default='closed', nullable=False)` | — |
| `license` | `Mapped[Optional[str]]` | `mapped_column(String(255))` | — |
| `price_currency` | `Mapped[Optional[str]]` | `mapped_column(String(3))` | — |
| `price_input_per_million` | `Mapped[Optional[Decimal]]` | `mapped_column(Numeric(24, 12))` | — |
| `price_output_per_million` | `Mapped[Optional[Decimal]]` | `mapped_column(Numeric(24, 12))` | — |
| `price_cached_input_per_million` | `Mapped[Optional[Decimal]]` | `mapped_column(Numeric(24, 12))` | — |
| `price_effective_date` | `Mapped[Optional[date]]` | `mapped_column(Date)` | — |
| `price_effective_until` | `Mapped[Optional[date]]` | `mapped_column(Date)` | — |
| `price_cliffs` | `Mapped[list[Any]]` | `mapped_column(JSON, default=list, nullable=False)` | — |
| `context_window` | `Mapped[Optional[int]]` | `mapped_column(Integer)` | — |
| `max_output_tokens` | `Mapped[Optional[int]]` | `mapped_column(Integer)` | — |
| `knowledge_cutoff` | `Mapped[Optional[date]]` | `mapped_column(Date)` | — |
| `modalities` | `Mapped[list[Any]]` | `mapped_column(JSON, default=list, nullable=False)` | — |
| `output_tokens_per_second` | `Mapped[Optional[float]]` | `mapped_column(Float)` | — |
| `typical_task_seconds` | `Mapped[Optional[float]]` | `mapped_column(Float)` | — |
| `benchmarks` | `Mapped[list[Any]]` | `mapped_column(JSON, default=list, nullable=False)` | — |
| `domain_strengths` | `Mapped[list[Any]]` | `mapped_column(JSON, default=list, nullable=False)` | — |
| `highlights` | `Mapped[list[Any]]` | `mapped_column(JSON, default=list, nullable=False)` | — |
| `verdict` | `Mapped[Optional[str]]` | `mapped_column(Text)` | — |
| `sources` | `Mapped[list[Any]]` | `mapped_column(JSON, default=list, nullable=False)` | — |
| `verified_on` | `Mapped[Optional[date]]` | `mapped_column(Date)` | — |
| `state` | `Mapped[str]` | `mapped_column(String(20), default='active', nullable=False)` | — |
| `revision` | `Mapped[int]` | `mapped_column(Integer, default=1, nullable=False)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `updated_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)` | — |
| `retired_at` | `Mapped[Optional[datetime]]` | `mapped_column(UTCDateTime())` | — |
| `catalog_links` | `Mapped[list['ModelCardCatalogLink']]` | `relationship('ModelCardCatalogLink', back_populates='card', cascade='all, delete-orphan', order_by='ModelCardCatalogLink.id')` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCard (backend/app/models/model_card.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/services/agent_model_catalog_service.py"]
    n4["ModelCardService._apply_fields (backend/app/services/model_card_service.py)"]
    n5["ModelCardService._apply_links (backend/app/services/model_card_service.py)"]
    n6["ModelCardService._card (backend/app/services/model_card_service.py)"]
    n7["ModelCardService._comparable (backend/app/services/model_card_service.py)"]
    n8["ModelCardService._content (backend/app/services/model_card_service.py)"]
    n9["ModelCardService._field_errors (backend/app/services/model_card_service.py)"]
    n10["ModelCardService._response (backend/app/services/model_card_service.py)"]
    n11["ModelCardService._result (backend/app/services/model_card_service.py)"]
    n12["ModelCardService._retired (backend/app/services/model_card_service.py)"]
    n13["ModelCardService._stale (backend/app/services/model_card_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/models_model_card.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/agent_model_catalog_service.md"
    click n4 "../modules/model_card_service.md"
    click n5 "../modules/model_card_service.md"
    click n6 "../modules/model_card_service.md"
    click n7 "../modules/model_card_service.md"
    click n8 "../modules/model_card_service.md"
    click n9 "../modules/model_card_service.md"
    click n10 "../modules/model_card_service.md"
    click n11 "../modules/model_card_service.md"
    click n12 "../modules/model_card_service.md"
    click n13 "../modules/model_card_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_model_card](../modules/models_model_card.md) | 0 | `api_model_ids`, `benchmarks`, `catalog_links`, `context_window`, `created_at`, `domain_strengths`, `highlights`, `id`, `key`, `knowledge_cutoff`, `license`, `max_output_tokens` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `agent_model_catalog_service` | import | [agent_model_catalog_service](../modules/agent_model_catalog_service.md) | — |
| `ModelCardService._apply_fields` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `ModelCardService._apply_links` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `ModelCardService._card` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `ModelCardService._comparable` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `ModelCardService._content` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `ModelCardService._field_errors` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `ModelCardService._response` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `ModelCardService._result` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `ModelCardService._retired` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `ModelCardService._stale` | type_reference | [model_card_service](../modules/model_card_service.md) | — |

> References: showing 12 of 23 logical references; 11 omitted by the 12-row generated summary limit.
