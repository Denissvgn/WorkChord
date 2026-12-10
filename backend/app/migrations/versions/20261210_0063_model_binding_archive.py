"""Retain historical references when a binding leaves the Models directory."""

import sqlalchemy as sa
from alembic import op

revision = "20261210_0063"
down_revision = "20261210_0062"
branch_labels = None
depends_on = None

TABLE = "agent_model_bindings"
CHECK = "ck_model_binding_archive_disabled"
RULE = "archived_at IS NULL OR NOT enabled"


def upgrade() -> None:
    if op.get_bind().dialect.name == "sqlite":
        op.execute(f"ALTER TABLE {TABLE} ADD COLUMN archived_at DATETIME CONSTRAINT {CHECK} CHECK ({RULE})")
    else:
        op.add_column(TABLE, sa.Column("archived_at", sa.DateTime(timezone=True), nullable=True))
        op.create_check_constraint(CHECK, TABLE, RULE)


def downgrade() -> None:
    if op.get_bind().execute(sa.text(f"SELECT 1 FROM {TABLE} WHERE archived_at IS NOT NULL LIMIT 1")).first():
        raise RuntimeError("Archived model bindings exist. Preserve their archive state before downgrading.")
    if op.get_bind().dialect.name != "sqlite":
        op.drop_constraint(CHECK, TABLE, type_="check")
    op.drop_column(TABLE, "archived_at")
