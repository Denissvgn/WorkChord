"""Preserve an exact planning choice independently of dispatch."""
from alembic import op
import sqlalchemy as sa

from app.migrations.team_links import alter_links

revision = "20261212_0070"
down_revision = "20261212_0069"
branch_labels = None
depends_on = None

LINKS = (("planned_actor_id", "agent_actors"), ("planned_binding_id", "agent_model_bindings"))


def upgrade() -> None:
    with alter_links("tasks") as batch:
        for field, target in LINKS:
            batch.add_column(sa.Column(field, sa.Integer, nullable=True))
            batch.create_foreign_key(f"fk_tasks_{field}", target, [field], ["id"], ondelete="RESTRICT")
        batch.add_column(sa.Column("planned_binding_revision", sa.Integer(), nullable=True))
        batch.add_column(sa.Column("planned_team_revision", sa.String(255), nullable=True))


def downgrade() -> None:
    if op.get_bind().scalar(sa.text(
            "SELECT 1 FROM tasks WHERE planned_actor_id IS NOT NULL OR planned_binding_id IS NOT NULL LIMIT 1")):
        raise RuntimeError("Downgrade would discard planned model choices. Restore a reviewed backup instead.")
    with alter_links("tasks") as batch:
        batch.drop_column("planned_team_revision")
        batch.drop_column("planned_binding_revision")
        for field, _ in reversed(LINKS):
            batch.drop_constraint(f"fk_tasks_{field}", type_="foreignkey")
            batch.drop_column(field)
