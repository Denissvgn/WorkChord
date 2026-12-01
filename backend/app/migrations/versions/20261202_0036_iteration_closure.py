"""Record when an iteration released its remaining allocation."""

from alembic import op
import sqlalchemy as sa

revision = "20261202_0036"
down_revision = "20261128_0035"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("iterations", sa.Column("closed_on", sa.Date(), nullable=True))
    op.add_column("iterations", sa.Column("released_hours", sa.Float(), nullable=True))


def downgrade() -> None:
    iterations = sa.table("iterations", sa.column("closed_on"))
    if op.get_bind().scalar(sa.select(iterations.c.closed_on).where(iterations.c.closed_on.is_not(None)).limit(1)):
        raise RuntimeError("Closed iterations exist. Downgrading would restore released reservations.")
    op.drop_column("iterations", "released_hours")
    op.drop_column("iterations", "closed_on")
