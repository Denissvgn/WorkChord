"""Record who granted a workspace role and when.

A principal is a workspace admin while its workspace role is ``owner`` or
``operator``. Rows that existed before this revision keep both columns empty:
the role was granted before grants were tracked.
"""

from alembic import op
import sqlalchemy as sa


revision = "20261206_0048"
down_revision = "20261202_0043"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("workspace_memberships") as batch:
        batch.add_column(sa.Column("granted_by_principal_id", sa.Integer(), nullable=True))
        batch.add_column(sa.Column("granted_at", sa.DateTime(timezone=True), nullable=True))
        batch.create_foreign_key("fk_workspace_memberships_granted_by_principal_id", "principals",
                                 ["granted_by_principal_id"], ["id"], ondelete="RESTRICT")


def downgrade():
    with op.batch_alter_table("workspace_memberships") as batch:
        batch.drop_constraint("fk_workspace_memberships_granted_by_principal_id", type_="foreignkey")
        batch.drop_column("granted_at")
        batch.drop_column("granted_by_principal_id")
