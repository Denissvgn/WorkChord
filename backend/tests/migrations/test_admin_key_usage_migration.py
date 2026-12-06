"""The workspace state gains the last use of the static admin key; existing state is kept."""

import importlib

import pytest
import sqlalchemy as sa
from alembic import command
from sqlalchemy import create_engine, inspect, select

from app.services.upgrade_service import alembic_config

MIGRATION = importlib.import_module("app.migrations.versions.20261206_0050_admin_key_usage")
PREVIOUS, CURRENT = MIGRATION.down_revision, MIGRATION.revision
COLUMNS = {"admin_key_last_used_at", "admin_key_last_client"}


@pytest.mark.parametrize(
    "dialect",
    [
        pytest.param("sqlite", marks=pytest.mark.sqlite),
        pytest.param(
            "postgresql", marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network]
        ),
    ],
)
def test_key_usage_columns_start_empty_and_downgrade_cleanly(dialect, request, tmp_path, configure_database):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_admin_key_usage.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    principals = sa.table("principals", sa.column("id"), sa.column("kind"), sa.column("display_name"), sa.column("enabled"),
                          sa.column("created_at"))
    state = sa.table("workspace_authority_state", sa.column("id"), sa.column("bootstrap_principal_id"),
                     sa.column("operator_principal_id"))
    tracked = sa.table("workspace_authority_state", sa.column("id"), sa.column("operator_principal_id"),
                       sa.column("admin_key_last_used_at"), sa.column("admin_key_last_client"))
    now = sa.func.current_timestamp()
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, PREVIOUS)
            system = db.execute(principals.insert().values(kind="system", display_name="Operator API", enabled=True, created_at=now)
                                .returning(principals.c.id)).scalar_one()
            if db.execute(select(state.c.id)).first() is None:
                db.execute(state.insert().values(id=1, operator_principal_id=system))
            else:
                db.execute(state.update().where(state.c.id == 1).values(operator_principal_id=system))
            db.commit()
            for _attempt in range(2):
                command.upgrade(config, CURRENT)
                assert db.execute(select(tracked.c.operator_principal_id, tracked.c.admin_key_last_used_at,
                                         tracked.c.admin_key_last_client)).all() == [(system, None, None)]
                db.execute(tracked.update().where(tracked.c.id == 1).values(admin_key_last_used_at=now, admin_key_last_client="cli"))
                db.commit()
                command.downgrade(config, PREVIOUS)
                columns = {column["name"] for column in inspect(db).get_columns("workspace_authority_state")}
                assert COLUMNS.isdisjoint(columns)
                assert db.execute(select(state.c.operator_principal_id)).all() == [(system,)]
    finally:
        engine.dispose()
