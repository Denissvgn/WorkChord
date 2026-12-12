"""Contracts for model cards: what a model is good at, what it costs and how fast it is.

A card is reference material for people choosing a model. It is separate from the
routing catalog and never changes a routing decision; it names the catalog entries
it describes by their catalog key.
"""

from __future__ import annotations

import re
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Any, Literal, Self
from urllib.parse import urlsplit

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    PlainSerializer,
    field_validator,
    model_validator,
    ValidationInfo,
)

from app.schemas.agent_routing import PositiveRevision, RoutingKey, _normalize_tags

ModelCardState = Literal["active", "retired"]
ModelWeights = Literal["open", "closed"]
BenchmarkSource = Literal["independent", "vendor"]
DomainRole = Literal["ceiling", "default", "subagent", "open_weights"]
MAX_IMPORT_CARDS = 100
MAX_CARD_ITEMS = 50

_Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
# Prices are exact decimals, never floats, so later cost estimates do not round.
_CardPrice = Annotated[
    Decimal,
    Field(ge=0, max_digits=24, decimal_places=12, allow_inf_nan=False),
    PlainSerializer(lambda value: format(value.normalize(), "f"), return_type=str, when_used="json"),
]
_Domain = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        to_lower=True,
        min_length=1,
        max_length=80,
        pattern=r"^[a-z0-9](?:[a-z0-9 ._/&-]*[a-z0-9])?$",
    ),
]


class _CardModel(BaseModel):
    model_config = ConfigDict(extra="forbid", from_attributes=True, allow_inf_nan=False)


class ModelPriceCliff(_CardModel):
    """Rates that apply once a request passes a token threshold."""

    threshold_tokens: int = Field(..., ge=1, description="Input tokens above which the rates below apply.")
    input_per_million: _CardPrice
    output_per_million: _CardPrice
    cached_input_per_million: _CardPrice | None = None


class ModelPricing(_CardModel):
    """Prices per million tokens in one currency."""

    currency: str = Field(default="USD", pattern=r"^[A-Z]{3}$")
    input_per_million: _CardPrice
    output_per_million: _CardPrice
    cached_input_per_million: _CardPrice | None = None
    effective_date: date | None = None
    effective_until: date | None = Field(
        default=None,
        description="Last day these prices apply, such as the end of a promotion; null when no end is known.",
    )
    cliffs: list[ModelPriceCliff] = Field(default_factory=list, max_length=10)

    @field_validator("cliffs")
    @classmethod
    def order_cliffs(cls, value: list[ModelPriceCliff]) -> list[ModelPriceCliff]:
        thresholds = [cliff.threshold_tokens for cliff in value]
        if len(thresholds) != len(set(thresholds)):
            raise ValueError("cliffs must not repeat a threshold")
        return sorted(value, key=lambda cliff: cliff.threshold_tokens)

    @model_validator(mode="after")
    def check_window(self) -> Self:
        if (
            self.effective_date is not None
            and self.effective_until is not None
            and self.effective_until < self.effective_date
        ):
            raise ValueError("effective_until must not be before effective_date")
        return self


class ModelSpeed(_CardModel):
    """How fast the model answers and how long a typical task takes."""

    output_tokens_per_second: float | None = Field(default=None, gt=0, le=1_000_000)
    typical_task_seconds: float | None = Field(default=None, gt=0, le=86_400 * 7)

    @model_validator(mode="after")
    def require_a_figure(self) -> Self:
        if self.output_tokens_per_second is None and self.typical_task_seconds is None:
            raise ValueError("speed must state output_tokens_per_second or typical_task_seconds")
        return self


class ModelBenchmark(_CardModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    score: float
    unit: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40)]
    rank: int | None = Field(default=None, ge=1)
    source_kind: BenchmarkSource
    as_of: date | None = Field(default=None, description="When the score was measured; null when the source states no date.")


class ModelDomainStrength(_CardModel):
    domain: _Domain
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)] | None = Field(
        default=None, description="A readable name for the domain; the domain key stays the filter value."
    )
    role: DomainRole
    note: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1_000)] | None = None


class ModelSource(_CardModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]
    url: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2_000)]

    @field_validator("url")
    @classmethod
    def require_web_url(cls, value: str) -> str:
        parts = urlsplit(value)
        if parts.scheme not in {"http", "https"} or not parts.netloc or re.search(r"\s", value):
            raise ValueError("url must be an http or https address")
        return value


def _unique(values: list[Any], label: str) -> list[Any]:
    seen: set[Any] = set()
    for value in values:
        marker = value if isinstance(value, (str, tuple)) else repr(value)
        if marker in seen:
            raise ValueError(f"{label} must not repeat an entry")
        seen.add(marker)
    return values


class _CardFields(_CardModel):
    """Validators shared by the create and update bodies."""

    @field_validator("modalities", check_fields=False)
    @classmethod
    def normalize_modalities(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        return _normalize_tags(value, label="modalities")

    @field_validator("api_model_ids", check_fields=False)
    @classmethod
    def validate_model_ids(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        cleaned = [item.strip() for item in value]
        if any(not item or len(item) > 255 for item in cleaned):
            raise ValueError("api_model_ids entries must be 1 to 255 characters")
        return _unique(cleaned, "api_model_ids")

    @field_validator("benchmarks", check_fields=False)
    @classmethod
    def validate_benchmarks(cls, value: list[ModelBenchmark] | None) -> list[ModelBenchmark] | None:
        if value is None:
            return None
        # An undated benchmark counts as its own date, so one undated score per name and source.
        _unique(
            [
                (item.name.lower(), item.source_kind, item.as_of.isoformat() if item.as_of else None)
                for item in value
            ],
            "benchmarks",
        )
        return value

    @field_validator("domain_strengths", check_fields=False)
    @classmethod
    def validate_strengths(cls, value: list[ModelDomainStrength] | None) -> list[ModelDomainStrength] | None:
        if value is None:
            return None
        _unique([(item.domain, item.role) for item in value], "domain_strengths")
        return value

    @field_validator("highlights", check_fields=False)
    @classmethod
    def validate_highlights(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        cleaned = [item.strip() for item in value]
        if any(not item or len(item) > 500 for item in cleaned):
            raise ValueError("highlights entries must be 1 to 500 characters")
        return cleaned

    @field_validator("catalog_keys", check_fields=False)
    @classmethod
    def validate_catalog_keys(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        return sorted(_unique(list(value), "catalog_keys"))

    @field_validator("name", "provider", "tier_label", "license", "verdict", check_fields=False)
    @classmethod
    def strip_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        if not normalized:
            raise ValueError("must not be blank")
        return normalized


class ModelCardCreate(_CardFields):
    """A new card. The key is the card's stable name and never changes."""

    key: RoutingKey
    name: str = Field(..., max_length=255)
    provider: str = Field(..., max_length=120)
    tier_label: str | None = Field(default=None, max_length=120)
    api_model_ids: list[str] = Field(default_factory=list, max_length=20)
    weights: ModelWeights = "closed"
    license: str | None = Field(default=None, max_length=255)
    pricing: ModelPricing | None = None
    context_window: int | None = Field(default=None, ge=1)
    max_output_tokens: int | None = Field(default=None, ge=1)
    knowledge_cutoff: date | None = None
    modalities: list[str] = Field(default_factory=list)
    speed: ModelSpeed | None = None
    benchmarks: list[ModelBenchmark] = Field(default_factory=list, max_length=MAX_CARD_ITEMS)
    domain_strengths: list[ModelDomainStrength] = Field(default_factory=list, max_length=MAX_CARD_ITEMS)
    highlights: list[str] = Field(default_factory=list, max_length=20)
    verdict: str | None = Field(default=None, max_length=4_000)
    sources: list[ModelSource] = Field(default_factory=list, max_length=30)
    verified_on: date | None = None
    catalog_keys: list[RoutingKey] = Field(
        default_factory=list,
        max_length=20,
        description="Routing catalog keys this card describes; each must exist.",
    )

    @model_validator(mode="after")
    def check_limits(self) -> Self:
        if (
            self.context_window is not None
            and self.max_output_tokens is not None
            and self.max_output_tokens > self.context_window
        ):
            raise ValueError("max_output_tokens must not exceed context_window")
        if self.weights == "open" and self.license is None:
            raise ValueError("license is required when weights are open")
        return self


_NOT_NULL_ON_UPDATE = frozenset(
    {
        "name",
        "provider",
        "api_model_ids",
        "weights",
        "modalities",
        "benchmarks",
        "domain_strengths",
        "highlights",
        "sources",
        "catalog_keys",
    }
)


class ModelCardUpdate(_CardFields):
    """Replace the named fields of a card. A list is replaced whole; null clears an optional field."""

    expected_revision: PositiveRevision
    name: str | None = Field(default=None, max_length=255)
    provider: str | None = Field(default=None, max_length=120)
    tier_label: str | None = Field(default=None, max_length=120)
    api_model_ids: list[str] | None = Field(default=None, max_length=20)
    weights: ModelWeights | None = None
    license: str | None = Field(default=None, max_length=255)
    pricing: ModelPricing | None = None
    context_window: int | None = Field(default=None, ge=1)
    max_output_tokens: int | None = Field(default=None, ge=1)
    knowledge_cutoff: date | None = None
    modalities: list[str] | None = None
    speed: ModelSpeed | None = None
    benchmarks: list[ModelBenchmark] | None = Field(default=None, max_length=MAX_CARD_ITEMS)
    domain_strengths: list[ModelDomainStrength] | None = Field(default=None, max_length=MAX_CARD_ITEMS)
    highlights: list[str] | None = Field(default=None, max_length=20)
    verdict: str | None = Field(default=None, max_length=4_000)
    sources: list[ModelSource] | None = Field(default=None, max_length=30)
    verified_on: date | None = None
    catalog_keys: list[RoutingKey] | None = Field(default=None, max_length=20)

    @model_validator(mode="after")
    def require_a_change(self) -> Self:
        stated = self.model_fields_set - {"expected_revision"}
        if not stated:
            raise ValueError("At least one card field must be updated")
        nulled = sorted(name for name in stated & _NOT_NULL_ON_UPDATE if getattr(self, name) is None)
        if nulled:
            raise ValueError("These card fields cannot be null: " + ", ".join(nulled))
        return self


class ModelCardRetire(_CardModel):
    expected_revision: PositiveRevision


class ModelCardImportItem(ModelCardCreate):
    """One card of a batch: created when new, replaced when the key exists."""

    create_only: bool = Field(
        default=False,
        strict=True,
        description="Refuse the item if any card already uses this key.",
    )
    expected_revision: PositiveRevision | None = Field(
        default=None,
        description="When the key exists, the revision the batch was prepared against.",
    )

    @field_validator("expected_revision")
    @classmethod
    def require_one_precondition(cls, value: int | None, info: ValidationInfo) -> int | None:
        if value is not None and info.data.get("create_only"):
            raise ValueError("expected_revision cannot be combined with create_only")
        return value


class ModelCardImportRequest(_CardModel):
    dry_run: bool = Field(default=False, description="Report what would change without writing.")
    # Keep raw JSON objects for per-item validation, and publish the item model for clients.
    cards: list[Annotated[dict[str, Any] | ModelCardImportItem, Field(union_mode="left_to_right")]] = Field(
        ..., min_length=1, max_length=MAX_IMPORT_CARDS
    )


class ModelCardFieldError(_CardModel):
    field: str
    message: str


class ModelCardImportRefusal(_CardModel):
    index: int
    key: str | None = None
    code: str
    message: str
    errors: list[ModelCardFieldError] = Field(default_factory=list)


class ModelCardImportReport(_CardModel):
    dry_run: bool
    created: list[str] = Field(default_factory=list)
    updated: list[str] = Field(default_factory=list)
    unchanged: list[str] = Field(default_factory=list)
    refused: list[ModelCardImportRefusal] = Field(default_factory=list)
    audit_event_ids: list[int] = Field(default_factory=list)


class ModelCardResponse(_CardModel):
    id: int
    key: str
    name: str
    provider: str
    tier_label: str | None = None
    api_model_ids: list[str] = Field(default_factory=list)
    weights: ModelWeights
    license: str | None = None
    pricing: ModelPricing | None = None
    context_window: int | None = None
    max_output_tokens: int | None = None
    knowledge_cutoff: date | None = None
    modalities: list[str] = Field(default_factory=list)
    speed: ModelSpeed | None = None
    benchmarks: list[ModelBenchmark] = Field(default_factory=list)
    domain_strengths: list[ModelDomainStrength] = Field(default_factory=list)
    highlights: list[str] = Field(default_factory=list)
    verdict: str | None = None
    sources: list[ModelSource] = Field(default_factory=list)
    verified_on: date | None = None
    catalog_keys: list[str] = Field(default_factory=list)
    state: ModelCardState
    revision: PositiveRevision
    created_at: datetime
    updated_at: datetime
    retired_at: datetime | None = None
