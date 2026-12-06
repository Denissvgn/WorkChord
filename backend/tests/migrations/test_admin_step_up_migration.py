"""Sessions gain elevation columns, sign-in attempts a purpose, and local admin codes a table; all reversible."""

import importlib

import pytest
import sqlalchemy as sa
from alembic import command
from sqlalchemy import create_engine, inspect, select
from sqlalchemy.exc import IntegrityError

from app.services.upgrade_service import alembic_config

MIGRATION = importlib.import_module("app.migrations.versions.20261206_0050_admin_step_up")
PREVIOUS, CURRENT = MIGRATION.down_revision, MIGRATION.revision


@pytest.mark.parametrize(
    "dialect",
    [
        pytest.param("sqlite", marks=pytest.mark.sqlite),
        pytest.param(
            "postgresql", marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network]
        ),
    ],
)
def test_existing_sessions_and_sign_ins_keep_their_meaning_and_downgrade_cleanly(dialect, request, tmp_path, configure_database):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_admin_step_up.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    now = sa.func.current_timestamp()
    sessions = sa.table("user_sessions", sa.column("id"), sa.column("public_id"), sa.column("ip_address"),
                        sa.column("access"), sa.column("created_at"), sa.column("last_seen_at"))
    attempts = sa.table("oidc_login_attempts", sa.column("state_hash"), sa.column("browser_hash"), sa.column("nonce"),
                        sa.column("verifier"), sa.column("return_path"), sa.column("expires_at"))
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, PREVIOUS)
            session_id = db.execute(sessions.insert().values(public_id="abc123", ip_address="192.0.2.1", access="full",
                                                             created_at=now, last_seen_at=now)
                                    .returning(sessions.c.id)).scalar_one()
            db.execute(attempts.insert().values(state_hash="s" * 64, browser_hash="b" * 64, nonce="n", verifier="v",
                                                return_path="/", expires_at=now))
            db.commit()
            for _attempt in range(2):
                command.upgrade(config, CURRENT)
                elevated = sa.table("user_sessions", sa.column("id"), sa.column("elevated_until"), sa.column("local_admin_confirmed_at"))
                assert db.execute(select(elevated.c.id, elevated.c.elevated_until, elevated.c.local_admin_confirmed_at)).all() == [
                    (session_id, None, None)]
                purposed = sa.table("oidc_login_attempts", sa.column("state_hash"), sa.column("browser_hash"), sa.column("nonce"),
                                    sa.column("verifier"), sa.column("return_path"), sa.column("expires_at"),
                                    sa.column("purpose"), sa.column("session_id"))
                assert db.execute(select(purposed.c.purpose, purposed.c.session_id)).all() == [("login", None)]
                db.execute(purposed.insert().values(state_hash="e" * 64, browser_hash="b" * 64, nonce="n", verifier="v",
                                                    return_path="/", expires_at=now, purpose="elevate", session_id=session_id))
                db.commit()
                with pytest.raises(IntegrityError):
                    db.execute(purposed.insert().values(state_hash="x" * 64, browser_hash="b" * 64, nonce="n", verifier="v",
                                                        return_path="/", expires_at=now, purpose="anything"))
                db.rollback()
                codes = sa.table("local_admin_codes", sa.column("code_hash"), sa.column("expires_at"), sa.column("created_at"))
                db.execute(codes.insert().values(code_hash="c" * 64, expires_at=now, created_at=now))
                db.commit()
                with pytest.raises(IntegrityError):
                    db.execute(codes.insert().values(code_hash="c" * 64, expires_at=now, created_at=now))
                db.rollback()
                foreign_keys = {fk["name"]: (fk["constrained_columns"], fk["referred_table"])
                                for fk in inspect(db).get_foreign_keys("oidc_login_attempts")}
                assert foreign_keys["fk_oidc_login_attempts_session_id"] == (["session_id"], "user_sessions")
                command.downgrade(config, PREVIOUS)
                assert "local_admin_codes" not in inspect(db).get_table_names()
                assert {"elevated_until", "local_admin_confirmed_at"}.isdisjoint(
                    column["name"] for column in inspect(db).get_columns("user_sessions"))
                assert {"purpose", "session_id"}.isdisjoint(
                    column["name"] for column in inspect(db).get_columns("oidc_login_attempts"))
                assert db.execute(select(attempts.c.state_hash).order_by(attempts.c.state_hash)).scalars().all() == ["e" * 64, "s" * 64]
                db.execute(attempts.delete().where(attempts.c.state_hash == "e" * 64))
                db.commit()
    finally:
        engine.dispose()
