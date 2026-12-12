"""Store reviewed local approvals and the quota source at execution time."""

import sqlalchemy as sa
from alembic import op

revision = "20261212_0069"
down_revision = "20261212_0068"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("agent_actors", sa.Column("quota_free_local", sa.Boolean(), server_default=sa.false(), nullable=False))
    op.add_column("agent_actors", sa.Column("quota_revision", sa.Integer(), server_default="0", nullable=False))
    op.add_column("agent_runs", sa.Column("quota_mode", sa.String(12), nullable=True))
    # A charge is evidence. Today's actor account, model metadata and missing prices are not.
    op.execute("""
        UPDATE agent_runs SET quota_mode = (
            SELECT min(a.kind) FROM supplier_run_charges c JOIN supplier_accounts a ON a.id = c.account_id
            WHERE c.run_id = agent_runs.id
            HAVING count(DISTINCT c.account_id) = 1
        ) WHERE EXISTS (SELECT 1 FROM supplier_run_charges c WHERE c.run_id = agent_runs.id)
    """)


def downgrade() -> None:
    db = op.get_bind()
    if (db.scalar(sa.text("SELECT 1 FROM agent_runs WHERE quota_mode = 'free_local' LIMIT 1"))
            or db.scalar(sa.text("SELECT 1 FROM agent_actors WHERE quota_free_local LIMIT 1"))):
        raise RuntimeError("Downgrade would discard local usage or approvals. Restore a reviewed backup instead.")
    op.drop_column("agent_runs", "quota_mode")
    op.drop_column("agent_actors", "quota_revision")
    op.drop_column("agent_actors", "quota_free_local")
