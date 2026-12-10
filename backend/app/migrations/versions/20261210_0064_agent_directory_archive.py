"""Record which disabled agent revision was archived from the directory."""

from alembic import op
import sqlalchemy as sa

revision = "20261210_0064"
down_revision = "20261210_0063"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("agent_actors", sa.Column("directory_archived_revision", sa.Integer(), nullable=True))


def downgrade() -> None:
    if op.get_bind().execute(sa.text(
        "SELECT 1 FROM agent_actors WHERE directory_archived_revision IS NOT NULL LIMIT 1"
    )).first():
        raise RuntimeError("Preserve the agent directory archive state before downgrading.")
    op.drop_column("agent_actors", "directory_archived_revision")
