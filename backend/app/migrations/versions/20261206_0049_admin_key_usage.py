"""Record when the static admin key was last used and by what kind of client.

Both columns stay empty until the key is next used. The key value and the
full User-Agent are never stored: only the time and one of ``cli``,
``script``, ``browser`` or ``other``.
"""

from alembic import op
import sqlalchemy as sa


revision = "20261206_0049"
down_revision = "20261206_0048"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("workspace_authority_state") as batch:
        batch.add_column(sa.Column("admin_key_last_used_at", sa.DateTime(timezone=True), nullable=True))
        batch.add_column(sa.Column("admin_key_last_client", sa.String(length=16), nullable=True))


def downgrade():
    with op.batch_alter_table("workspace_authority_state") as batch:
        batch.drop_column("admin_key_last_client")
        batch.drop_column("admin_key_last_used_at")
