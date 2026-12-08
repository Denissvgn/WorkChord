"""Remember the privileged extra scopes an operator confirmed keeping for each team member.

Additive only: one column with an empty-list default. Every existing member starts with no
confirmation, so the next plan asks about privileged extras its actor holds.
"""

from alembic import op
import sqlalchemy as sa


revision = "20261208_0057"
down_revision = "20261206_0056"
branch_labels = None
depends_on = None

TABLE = "agent_team_topology_members"


def upgrade() -> None:
    op.add_column(
        TABLE,
        sa.Column("confirmed_privileged_scopes", sa.Text(), nullable=False, server_default="[]"),
    )


def downgrade() -> None:
    # An older server has no confirmations: it rewrites every member's scopes from the preset.
    op.drop_column(TABLE, "confirmed_privileged_scopes")
