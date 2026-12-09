"""Let a model card price state its last day.

Additive only: one nullable date column and a check that it does not fall before the
price's start date. Existing cards keep an open-ended price. Undated benchmarks and
domain titles live in the cards' JSON lists and need no column.
"""

import json

from alembic import op
import sqlalchemy as sa


revision = "20261210_0061"
down_revision = "20261209_0060"
branch_labels = None
depends_on = None

WINDOW_CHECK = (
    "price_effective_until IS NULL OR price_effective_date IS NULL"
    " OR price_effective_until >= price_effective_date"
)


def upgrade() -> None:
    if op.get_bind().dialect.name == "sqlite":
        # Adding the column in place keeps the table definition, including AUTOINCREMENT.
        op.execute(
            "ALTER TABLE model_cards ADD COLUMN price_effective_until DATE "
            f"CONSTRAINT ck_model_cards_price_window CHECK ({WINDOW_CHECK})"
        )
        return
    op.add_column("model_cards", sa.Column("price_effective_until", sa.Date(), nullable=True))
    op.create_check_constraint("ck_model_cards_price_window", "model_cards", WINDOW_CHECK)


def _items(value):
    if isinstance(value, str):
        value = json.loads(value)
    return value or []


def downgrade() -> None:
    # An older server refuses to read a price end, an undated benchmark or a domain title,
    # and dropping them would lose what the cards say.
    connection = op.get_bind()
    cards = sa.table(
        "model_cards",
        sa.column("price_effective_until"),
        sa.column("benchmarks"),
        sa.column("domain_strengths"),
    )
    for until, benchmarks, strengths in connection.execute(
        sa.select(cards.c.price_effective_until, cards.c.benchmarks, cards.c.domain_strengths)
    ):
        if (
            until is not None
            or any(item.get("as_of") is None for item in _items(benchmarks))
            or any(item.get("title") is not None for item in _items(strengths))
        ):
            raise RuntimeError(
                "Model cards state a price end, an undated benchmark or a domain title;"
                " export them before downgrading."
            )
    if connection.dialect.name == "sqlite":
        # SQLite drops a column only without a constraint that names it, so the table is rebuilt.
        with op.batch_alter_table("model_cards", recreate="always", table_kwargs={"sqlite_autoincrement": True}) as batch:
            batch.drop_constraint("ck_model_cards_price_window", type_="check")
            batch.drop_column("price_effective_until")
        return
    op.drop_constraint("ck_model_cards_price_window", "model_cards", type_="check")
    op.drop_column("model_cards", "price_effective_until")
