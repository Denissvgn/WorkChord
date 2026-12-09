"""Model cards: what a model is good at, what it costs and how fast it is."""

from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional

from sqlalchemy import (
    JSON,
    Boolean,
    Numeric,
    text,
    CheckConstraint,
    Date,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.agent import AgentModelCatalogEntry
from app.utils.time import UTCDateTime, utc_now

MODEL_CARD_STATES = ("active", "retired")
PRICE_WINDOW_CHECK = (
    "price_effective_until IS NULL OR price_effective_date IS NULL"
    " OR price_effective_until >= price_effective_date"
)


class ModelCard(Base):
    """One reference card for a model, separate from routing catalog entries.

    A card describes a model for people choosing one; it never changes a
    routing decision. It names the routing catalog entries it describes through
    ``catalog_links``. Retiring a card keeps it readable.
    """

    __tablename__ = "model_cards"
    __table_args__ = (
        UniqueConstraint("key", name="uq_model_cards_key"),
        CheckConstraint("state IN ('active', 'retired')", name="ck_model_cards_state"),
        CheckConstraint("revision >= 1", name="ck_model_cards_revision"),
        CheckConstraint("length(trim(key)) > 0", name="ck_model_cards_key_not_blank"),
        CheckConstraint("key = lower(trim(key))", name="ck_model_cards_key_canonical"),
        CheckConstraint("length(trim(name)) > 0", name="ck_model_cards_name_not_blank"),
        CheckConstraint("length(trim(provider)) > 0", name="ck_model_cards_provider_not_blank"),
        CheckConstraint("weights IN ('open', 'closed')", name="ck_model_cards_weights"),
        CheckConstraint(PRICE_WINDOW_CHECK, name="ck_model_cards_price_window"),
        Index("ix_model_cards_provider", "provider"),
        Index("ix_model_cards_state", "state"),
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    key: Mapped[str] = mapped_column(String(120), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    provider: Mapped[str] = mapped_column(String(120), nullable=False)
    tier_label: Mapped[Optional[str]] = mapped_column(String(120))
    api_model_ids: Mapped[list[Any]] = mapped_column(JSON, default=list, nullable=False)
    weights: Mapped[str] = mapped_column(String(20), default="closed", nullable=False)
    license: Mapped[Optional[str]] = mapped_column(String(255))
    price_currency: Mapped[Optional[str]] = mapped_column(String(3))
    price_input_per_million: Mapped[Optional[Decimal]] = mapped_column(Numeric(24, 12))
    price_output_per_million: Mapped[Optional[Decimal]] = mapped_column(Numeric(24, 12))
    price_cached_input_per_million: Mapped[Optional[Decimal]] = mapped_column(Numeric(24, 12))
    price_effective_date: Mapped[Optional[date]] = mapped_column(Date)
    price_effective_until: Mapped[Optional[date]] = mapped_column(Date)
    price_cliffs: Mapped[list[Any]] = mapped_column(JSON, default=list, nullable=False)
    context_window: Mapped[Optional[int]] = mapped_column(Integer)
    max_output_tokens: Mapped[Optional[int]] = mapped_column(Integer)
    knowledge_cutoff: Mapped[Optional[date]] = mapped_column(Date)
    modalities: Mapped[list[Any]] = mapped_column(JSON, default=list, nullable=False)
    output_tokens_per_second: Mapped[Optional[float]] = mapped_column(Float)
    typical_task_seconds: Mapped[Optional[float]] = mapped_column(Float)
    benchmarks: Mapped[list[Any]] = mapped_column(JSON, default=list, nullable=False)
    domain_strengths: Mapped[list[Any]] = mapped_column(JSON, default=list, nullable=False)
    highlights: Mapped[list[Any]] = mapped_column(JSON, default=list, nullable=False)
    verdict: Mapped[Optional[str]] = mapped_column(Text)
    sources: Mapped[list[Any]] = mapped_column(JSON, default=list, nullable=False)
    verified_on: Mapped[Optional[date]] = mapped_column(Date)
    state: Mapped[str] = mapped_column(String(20), default="active", nullable=False)
    revision: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False
    )
    retired_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime())

    catalog_links: Mapped[list["ModelCardCatalogLink"]] = relationship(
        "ModelCardCatalogLink",
        back_populates="card",
        cascade="all, delete-orphan",
        order_by="ModelCardCatalogLink.id",
    )


class ModelCardCatalogLink(Base):
    """Names one routing catalog entry that a model card describes."""

    __tablename__ = "model_card_catalog_links"
    __table_args__ = (
        UniqueConstraint("card_id", "catalog_entry_id", name="uq_model_card_catalog_links_pair"),
        Index("ix_model_card_catalog_links_entry", "catalog_entry_id"),
        # One active card per routing catalog entry; a retired card releases its links.
        Index(
            "uq_model_card_catalog_links_active_entry",
            "catalog_entry_id",
            unique=True,
            sqlite_where=text("active"),
            postgresql_where=text("active"),
        ),
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    card_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("model_cards.id", ondelete="CASCADE"), nullable=False
    )
    catalog_entry_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("agent_model_catalog_entries.id", ondelete="RESTRICT"), nullable=False
    )

    active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("true"), nullable=False)

    card: Mapped[ModelCard] = relationship(ModelCard, back_populates="catalog_links")
    catalog_entry: Mapped[AgentModelCatalogEntry] = relationship(AgentModelCatalogEntry)
