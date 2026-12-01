"""Require a project and target branch for GitHub merge automation."""

from alembic import op
import sqlalchemy as sa


revision = "20261128_0035"
down_revision = "20261127_0033"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("github_status_automation_rules") as batch:
        batch.add_column(sa.Column("project_id", sa.Integer(), nullable=True))
        batch.add_column(sa.Column("target_branch", sa.String(255), nullable=True))
        batch.create_foreign_key(
            "fk_github_status_rules_project", "projects", ["project_id"], ["id"], ondelete="CASCADE",
        )
    op.execute(
        "UPDATE github_status_automation_rules SET enabled = false "
        "WHERE github_event_type = 'github_pr_merged'"
    )
    op.add_column("external_links", sa.Column("github_merge_observation", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("external_links", "github_merge_observation")
    op.execute(
        "UPDATE github_status_automation_rules SET enabled = false "
        "WHERE github_event_type = 'github_pr_merged'"
    )
    with op.batch_alter_table("github_status_automation_rules") as batch:
        batch.drop_constraint("fk_github_status_rules_project", type_="foreignkey")
        batch.drop_column("target_branch")
        batch.drop_column("project_id")
