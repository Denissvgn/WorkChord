"""Map GitHub repositories to projects so a published GitHub release can ship a release."""

from alembic import op
import sqlalchemy as sa


revision = "20261202_0045"
down_revision = "20261202_0040"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "project_github_repositories",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "project_id", sa.Integer(),
            sa.ForeignKey("projects.id", name="fk_project_github_repositories_project", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("repo_full_name", sa.String(255), nullable=False),
        sa.Column("repo_key", sa.String(255), nullable=False, unique=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_project_github_repositories_project_id", "project_github_repositories", ["project_id"])


def downgrade() -> None:
    op.drop_index("ix_project_github_repositories_project_id", table_name="project_github_repositories")
    op.drop_table("project_github_repositories")
