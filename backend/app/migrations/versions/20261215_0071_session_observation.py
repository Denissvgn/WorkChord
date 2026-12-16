"""Order session limit reports per actor, independently of shared account usage."""
from alembic import op
import sqlalchemy as sa

revision = "20261215_0071"
down_revision = "20261212_0070"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("agent_actors", sa.Column("session_limit_observed_at", sa.DateTime(timezone=True), nullable=True))
    # Do not let a delayed pre-upgrade report clear a live hold.
    actors = sa.table("agent_actors", sa.column("session_limited_until"), sa.column("session_limit_observed_at"))
    op.execute(actors.update().where(actors.c.session_limited_until.is_not(None))
               .values(session_limit_observed_at=sa.func.now()))


def downgrade() -> None:
    op.drop_column("agent_actors", "session_limit_observed_at")
