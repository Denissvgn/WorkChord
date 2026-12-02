"""Record deployments of a release and the digest of their acceptance receipts."""

from alembic import op
import sqlalchemy as sa


revision = "20261202_0041"
down_revision = "20261202_0046"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "release_deployments",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "release_id",
            sa.Integer(),
            sa.ForeignKey("releases.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("deployment_key", sa.String(64), nullable=False),
        sa.Column("environment", sa.String(100), nullable=False),
        sa.Column("source_revision", sa.String(64), nullable=False),
        sa.Column("deployed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("downtime_seconds", sa.Integer(), nullable=True),
        sa.Column("recovery_point_reference", sa.String(200), nullable=True),
        sa.Column("acceptance_decision", sa.String(20), nullable=False),
        sa.Column("receipt_digest", sa.String(64), nullable=True),
        sa.Column("recorded_via", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("release_id", "deployment_key", name="uq_release_deployments_key"),
        sa.CheckConstraint(
            "acceptance_decision IN ('accepted', 'blocked', 'not_run')",
            name="ck_release_deployments_decision",
        ),
        sa.CheckConstraint(
            "(acceptance_decision = 'not_run' AND receipt_digest IS NULL)"
            " OR (acceptance_decision <> 'not_run' AND receipt_digest IS NOT NULL)",
            name="ck_release_deployments_receipt",
        ),
        sa.CheckConstraint(
            "downtime_seconds IS NULL OR downtime_seconds >= 0",
            name="ck_release_deployments_downtime",
        ),
    )
    op.create_index("ix_release_deployments_project_id", "release_deployments", ["project_id"])
    op.create_index(
        "ix_release_deployments_release_time",
        "release_deployments",
        ["release_id", "deployed_at", "id"],
    )


def downgrade() -> None:
    bind = op.get_bind()
    count = bind.execute(sa.text("SELECT COUNT(*) FROM release_deployments")).scalar_one()
    if count:
        raise RuntimeError(
            f"{count} recorded release deployments would be lost; export them before downgrading."
        )
    op.drop_index("ix_release_deployments_release_time", table_name="release_deployments")
    op.drop_index("ix_release_deployments_project_id", table_name="release_deployments")
    op.drop_table("release_deployments")
