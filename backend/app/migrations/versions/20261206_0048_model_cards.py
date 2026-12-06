"""Keep model cards and the routing catalog entries they describe."""

from alembic import op
import sqlalchemy as sa


revision = "20261206_0048"
down_revision = "20261202_0043"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "model_cards",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("key", sa.String(120), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("provider", sa.String(120), nullable=False),
        sa.Column("tier_label", sa.String(120), nullable=True),
        sa.Column("api_model_ids", sa.JSON(), nullable=False),
        sa.Column("weights", sa.String(20), nullable=False),
        sa.Column("license", sa.String(255), nullable=True),
        sa.Column("price_currency", sa.String(3), nullable=True),
        sa.Column("price_input_per_million", sa.Numeric(24, 12), nullable=True),
        sa.Column("price_output_per_million", sa.Numeric(24, 12), nullable=True),
        sa.Column("price_cached_input_per_million", sa.Numeric(24, 12), nullable=True),
        sa.Column("price_effective_date", sa.Date(), nullable=True),
        sa.Column("price_cliffs", sa.JSON(), nullable=False),
        sa.Column("context_window", sa.Integer(), nullable=True),
        sa.Column("max_output_tokens", sa.Integer(), nullable=True),
        sa.Column("knowledge_cutoff", sa.Date(), nullable=True),
        sa.Column("modalities", sa.JSON(), nullable=False),
        sa.Column("output_tokens_per_second", sa.Float(), nullable=True),
        sa.Column("typical_task_seconds", sa.Float(), nullable=True),
        sa.Column("benchmarks", sa.JSON(), nullable=False),
        sa.Column("domain_strengths", sa.JSON(), nullable=False),
        sa.Column("highlights", sa.JSON(), nullable=False),
        sa.Column("verdict", sa.Text(), nullable=True),
        sa.Column("sources", sa.JSON(), nullable=False),
        sa.Column("verified_on", sa.Date(), nullable=True),
        sa.Column("state", sa.String(20), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("retired_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("key", name="uq_model_cards_key"),
        sa.CheckConstraint("state IN ('active', 'retired')", name="ck_model_cards_state"),
        sa.CheckConstraint("revision >= 1", name="ck_model_cards_revision"),
        sa.CheckConstraint("length(trim(key)) > 0", name="ck_model_cards_key_not_blank"),
        sa.CheckConstraint("key = lower(trim(key))", name="ck_model_cards_key_canonical"),
        sa.CheckConstraint("length(trim(name)) > 0", name="ck_model_cards_name_not_blank"),
        sa.CheckConstraint("length(trim(provider)) > 0", name="ck_model_cards_provider_not_blank"),
        sa.CheckConstraint("weights IN ('open', 'closed')", name="ck_model_cards_weights"),
        sqlite_autoincrement=True,
    )
    op.create_index("ix_model_cards_provider", "model_cards", ["provider"])
    op.create_index("ix_model_cards_state", "model_cards", ["state"])
    op.create_table(
        "model_card_catalog_links",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("card_id", sa.Integer(), sa.ForeignKey("model_cards.id", ondelete="CASCADE"), nullable=False),
        sa.Column(
            "catalog_entry_id",
            sa.Integer(),
            sa.ForeignKey("agent_model_catalog_entries.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.UniqueConstraint("card_id", "catalog_entry_id", name="uq_model_card_catalog_links_pair"),
        sqlite_autoincrement=True,
    )
    op.create_index("ix_model_card_catalog_links_entry", "model_card_catalog_links", ["catalog_entry_id"])
    op.create_index(
        "uq_model_card_catalog_links_active_entry",
        "model_card_catalog_links",
        ["catalog_entry_id"],
        unique=True,
        sqlite_where=sa.text("active"),
        postgresql_where=sa.text("active"),
    )


def downgrade() -> None:
    # An older server has nowhere to keep cards, and dropping the tables would lose them.
    connection = op.get_bind()
    cards = sa.table("model_cards", sa.column("id"))
    if connection.scalar(sa.select(sa.literal(1)).select_from(cards).limit(1)):
        raise RuntimeError("Model cards exist; export them before downgrading.")
    op.drop_index("uq_model_card_catalog_links_active_entry", table_name="model_card_catalog_links")
    op.drop_index("ix_model_card_catalog_links_entry", table_name="model_card_catalog_links")
    op.drop_table("model_card_catalog_links")
    op.drop_index("ix_model_cards_state", table_name="model_cards")
    op.drop_index("ix_model_cards_provider", table_name="model_cards")
    op.drop_table("model_cards")
