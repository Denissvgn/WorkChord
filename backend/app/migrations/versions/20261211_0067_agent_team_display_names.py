"""Store workspace display names for agent teams."""

import sqlalchemy as sa
from alembic import op

revision = "20261211_0067"
down_revision = "20261211_0066"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("agent_team_topologies", sa.Column("display_name", sa.String(255), nullable=True))
    op.add_column(
        "agent_team_topologies",
        sa.Column("name_revision", sa.Integer(), server_default="1", nullable=False),
    )
    op.execute("UPDATE agent_team_topologies SET display_name = topology_key")


def downgrade() -> None:
    op.drop_column("agent_team_topologies", "name_revision")
    op.drop_column("agent_team_topologies", "display_name")
