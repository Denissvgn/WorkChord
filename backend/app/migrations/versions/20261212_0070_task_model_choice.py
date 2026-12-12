"""Preserve an exact planning choice independently of dispatch."""
from alembic import op
import sqlalchemy as sa

revision = "20261212_0070"
down_revision = "20261212_0069"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Inline nullable references avoid a SQLite table rebuild with live task children.
    op.execute("ALTER TABLE tasks ADD COLUMN planned_actor_id INTEGER REFERENCES agent_actors(id) ON DELETE RESTRICT")
    op.execute("ALTER TABLE tasks ADD COLUMN planned_binding_id INTEGER REFERENCES agent_model_bindings(id) ON DELETE RESTRICT")
    op.add_column("tasks", sa.Column("planned_binding_revision", sa.Integer(), nullable=True))
    op.add_column("tasks", sa.Column("planned_team_revision", sa.String(255), nullable=True))


def downgrade() -> None:
    if op.get_bind().scalar(sa.text(
            "SELECT 1 FROM tasks WHERE planned_actor_id IS NOT NULL OR planned_binding_id IS NOT NULL LIMIT 1")):
        raise RuntimeError("Downgrade would discard planned model choices. Restore a reviewed backup instead.")
    for name in ("planned_team_revision", "planned_binding_revision", "planned_binding_id", "planned_actor_id"):
        op.drop_column("tasks", name)
