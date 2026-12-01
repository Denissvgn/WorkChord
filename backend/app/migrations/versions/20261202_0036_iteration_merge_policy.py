"""Persist the optional iteration prerequisite delivery policy."""

from alembic import op
import sqlalchemy as sa

revision = "20261202_0036"
down_revision = "20261128_0035"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("iterations", sa.Column("require_merged_prerequisites", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("iterations", sa.Column("prerequisite_repository", sa.String(255), nullable=True))
    op.add_column("iterations", sa.Column("prerequisite_branch", sa.String(255), nullable=True))


def downgrade() -> None:
    op.drop_column("iterations", "prerequisite_branch")
    op.drop_column("iterations", "prerequisite_repository")
    op.drop_column("iterations", "require_merged_prerequisites")
