"""Profiles gain an empty tombstone reference; the downgrade keeps every profile and refuses to lose a merge."""

import importlib

import pytest
import sqlalchemy as sa
from alembic import command
from sqlalchemy import create_engine, inspect, select

from app.services.upgrade_service import alembic_config

MIGRATION = importlib.import_module("app.migrations.versions.20261208_0058_profile_merge_tombstones")
PREVIOUS, CURRENT = MIGRATION.down_revision, MIGRATION.revision
COLUMNS = {"merged_into_profile_id", "merged_at"}


@pytest.mark.parametrize(
    "dialect",
    [
        pytest.param("sqlite", marks=pytest.mark.sqlite),
        pytest.param(
            "postgresql", marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network]
        ),
    ],
)
def test_tombstone_columns_start_empty_and_downgrade_only_without_merges(dialect, request, tmp_path, configure_database):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_profile_merge.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    profiles = sa.table("team_member_profiles", sa.column("id"), sa.column("profile_token"), sa.column("display_name"),
                        sa.column("automation_enabled"), sa.column("profile_kind"), sa.column("assignment_modes"),
                        sa.column("created_at"), sa.column("updated_at"))
    merged = sa.table("team_member_profiles", sa.column("id"), sa.column("merged_into_profile_id"),
                      sa.column("merged_at"))
    now = sa.func.current_timestamp()
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, PREVIOUS)
            ids = [db.execute(profiles.insert().values(
                profile_token=f"00000000-0000-0000-0000-00000000000{index}", display_name=f"Agent {index}",
                automation_enabled=True, profile_kind="agent", assignment_modes="[]", created_at=now, updated_at=now,
            ).returning(profiles.c.id)).scalar_one() for index in (1, 2)]
            db.commit()
            for _attempt in range(2):
                command.upgrade(config, CURRENT)
                assert db.execute(select(merged.c.id, merged.c.merged_into_profile_id, merged.c.merged_at)
                                  .order_by(merged.c.id)).all() == [(ids[0], None, None), (ids[1], None, None)]
                if dialect == "sqlite":
                    foreign = [(row[2], row[6]) for row in db.exec_driver_sql(
                        "PRAGMA foreign_key_list(team_member_profiles)") if row[3] == "merged_into_profile_id"]
                else:
                    foreign = [(key["referred_table"], key["options"].get("ondelete"))
                               for key in inspect(db).get_foreign_keys("team_member_profiles")
                               if key["constrained_columns"] == ["merged_into_profile_id"]]
                assert foreign in ([("team_member_profiles", "NO ACTION")], [("team_member_profiles", None)])
                db.execute(merged.update().where(merged.c.id == ids[1]).values(merged_into_profile_id=ids[0], merged_at=now))
                db.commit()
                with pytest.raises(RuntimeError, match="Merged profiles exist"):
                    command.downgrade(config, PREVIOUS)
                db.rollback()
                db.execute(merged.update().values(merged_into_profile_id=None, merged_at=None))
                db.commit()
                command.downgrade(config, PREVIOUS)
                columns = {column["name"] for column in inspect(db).get_columns("team_member_profiles")}
                assert COLUMNS.isdisjoint(columns)
                assert db.execute(select(profiles.c.id).order_by(profiles.c.id)).scalars().all() == ids
            if dialect == "sqlite":
                # The id sequence survived the rebuild: a new profile never reuses an id.
                assert db.execute(sa.text("SELECT seq FROM sqlite_sequence WHERE name='team_member_profiles'")).scalar() == ids[-1]
    finally:
        engine.dispose()
