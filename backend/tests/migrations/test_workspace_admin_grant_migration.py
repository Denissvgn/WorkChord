"""Workspace roles gain grant tracking; existing roles keep their holders and stay untracked."""

import importlib

import pytest
import sqlalchemy as sa
from alembic import command
from sqlalchemy import create_engine, inspect, select
from sqlalchemy.exc import IntegrityError

from app.services.upgrade_service import alembic_config

MIGRATION = importlib.import_module("app.migrations.versions.20261206_0048_workspace_admin_grants")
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
def test_existing_roles_survive_and_new_grants_name_their_granter(dialect, request, tmp_path, configure_database):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_workspace_admin_grants.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    principals = sa.table("principals", sa.column("id"), sa.column("kind"), sa.column("display_name"), sa.column("enabled"),
                          sa.column("created_at"))
    memberships = sa.table("workspace_memberships", sa.column("principal_id"), sa.column("role"), sa.column("created_at"))
    now = sa.func.current_timestamp()
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, PREVIOUS)
            owner, operator, member = (
                db.execute(principals.insert().values(kind="human", display_name=name, enabled=True, created_at=now)
                           .returning(principals.c.id)).scalar_one()
                for name in ("Owner", "Operator", "Member"))
            for principal_id, role in ((owner, "owner"), (operator, "operator")):
                db.execute(memberships.insert().values(principal_id=principal_id, role=role, created_at=now))
            db.commit()
            for _attempt in range(2):
                command.upgrade(config, CURRENT)
                tracked = sa.table("workspace_memberships", sa.column("principal_id"), sa.column("role"),
                                   sa.column("created_at"), sa.column("granted_by_principal_id"), sa.column("granted_at"))
                assert db.execute(select(tracked.c.principal_id, tracked.c.role, tracked.c.granted_by_principal_id,
                                         tracked.c.granted_at).order_by(tracked.c.principal_id)).all() == [
                    (owner, "owner", None, None), (operator, "operator", None, None)]
                foreign_keys = {fk["name"]: (fk["constrained_columns"], fk["referred_table"])
                                for fk in inspect(db).get_foreign_keys("workspace_memberships")}
                assert foreign_keys["fk_workspace_memberships_granted_by_principal_id"] == (
                    ["granted_by_principal_id"], "principals")
                db.execute(tracked.insert().values(principal_id=member, role="member", created_at=now,
                                                   granted_by_principal_id=owner, granted_at=now))
                db.commit()
                if dialect == "postgresql":
                    # The granter is retained: it cannot be deleted while a grant names it.
                    with pytest.raises(IntegrityError):
                        db.execute(principals.delete().where(principals.c.id == owner))
                    db.rollback()
                command.downgrade(config, PREVIOUS)
                columns = {column["name"] for column in inspect(db).get_columns("workspace_memberships")}
                assert {"granted_by_principal_id", "granted_at"}.isdisjoint(columns)
                assert db.execute(select(memberships.c.principal_id, memberships.c.role)
                                  .order_by(memberships.c.principal_id)).all() == [
                    (owner, "owner"), (operator, "operator"), (member, "member")]
                db.execute(memberships.delete().where(memberships.c.principal_id == member))
                db.commit()
    finally:
        engine.dispose()
