"""Hold a short admin elevation on a session and confirm a trusted-local admin.

A session records until when it may make sensitive admin writes and, for a
trusted-local session, when its operator confirmed admin access with a code
minted on the server machine. A sign-in attempt names its purpose so a fresh
re-authentication can elevate the session that started it. The codes table
stores only hashes. Existing rows keep every new column empty, and existing
sign-in attempts are sign-ins.
"""

from alembic import op
import sqlalchemy as sa


revision = "20261206_0050"
down_revision = "20261206_0049"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("user_sessions") as batch:
        batch.add_column(sa.Column("elevated_until", sa.DateTime(timezone=True), nullable=True))
        batch.add_column(sa.Column("local_admin_confirmed_at", sa.DateTime(timezone=True), nullable=True))
    with op.batch_alter_table("oidc_login_attempts") as batch:
        batch.add_column(sa.Column("purpose", sa.String(length=16), nullable=False, server_default="login"))
        batch.add_column(sa.Column("session_id", sa.Integer(), nullable=True))
        batch.create_check_constraint("ck_oidc_login_attempts_purpose", "purpose IN ('login', 'elevate')")
        batch.create_foreign_key("fk_oidc_login_attempts_session_id", "user_sessions",
                                 ["session_id"], ["id"], ondelete="CASCADE")
    op.create_table(
        "local_admin_codes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code_hash", sa.String(length=64), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("code_hash", name="uq_local_admin_codes_code_hash"),
    )
    op.create_index("ix_local_admin_codes_expires_at", "local_admin_codes", ["expires_at"])


def downgrade():
    op.drop_index("ix_local_admin_codes_expires_at", table_name="local_admin_codes")
    op.drop_table("local_admin_codes")
    with op.batch_alter_table("oidc_login_attempts") as batch:
        batch.drop_constraint("fk_oidc_login_attempts_session_id", type_="foreignkey")
        batch.drop_constraint("ck_oidc_login_attempts_purpose", type_="check")
        batch.drop_column("session_id")
        batch.drop_column("purpose")
    with op.batch_alter_table("user_sessions") as batch:
        batch.drop_column("local_admin_confirmed_at")
        batch.drop_column("elevated_until")
