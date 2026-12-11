"""SQLite side of the fresh schema and inspection migration matrix."""

from __future__ import annotations

import json
from pathlib import Path
import sqlite3

import pytest
from alembic import command
from sqlalchemy import create_engine, inspect, text

from app import models  # noqa: F401 - register mapped metadata
from app.database import Base
from app.services.upgrade_service import (
    UpgradeError,
    alembic_config,
    assert_database_current,
    bootstrap_database_schema,
    head_revision,
    inspect_database,
    run_alembic_upgrade,
)
from tests.support import schema_snapshot


def sqlite_url(path: Path) -> str:
    return f"sqlite+aiosqlite:///{path}"


def test_single_head_invariant() -> None:
    assert head_revision() == "20261211_0067"


@pytest.mark.sqlite
def test_team_name_upgrade_preserves_the_topology_revision(tmp_path, configure_database):
    path = tmp_path / "team-names.db"
    configure_database(sqlite_url(path))
    engine = create_engine(f"sqlite:///{path}")
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, "20261211_0066")
            db.execute(text(
                "INSERT INTO agent_team_topologies "
                "(topology_key, revision, manifest_digest, manifest_payload, state, blocker_codes, created_at, updated_at) "
                "VALUES ('prior-team', 7, :digest, '{}', 'configured', '[]', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)"
            ), {"digest": "a" * 64})
            db.commit()
            command.upgrade(config, "head")
            assert db.execute(text(
                "SELECT topology_key, revision, display_name, name_revision, manifest_digest FROM agent_team_topologies"
            )).one() == ("prior-team", 7, "prior-team", 1, "a" * 64)
    finally:
        engine.dispose()


@pytest.mark.sqlite
def test_review_revision_upgrade_preserves_history_and_fences_downgrade(tmp_path, configure_database):
    path = tmp_path / "review-revisions.db"
    configure_database(sqlite_url(path))
    engine = create_engine(f"sqlite:///{path}")
    previous = "20261128_0035"
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, previous)
            db.execute(text(
                "INSERT INTO task_review_records "
                "(original_task_id, task_version, brief_revision, artifact_revision, verdict, reason, evidence, created_at) "
                "VALUES (7, 9, 2, 3, 'accept', 'Checked', 'Archived delivery', CURRENT_TIMESTAMP)"
            ))
            db.commit()
            command.upgrade(config, "head")
            assert db.execute(text(
                "SELECT task_version, reviewed_task_version, evidence FROM task_review_records"
            )).one() == (9, None, "Archived delivery")
            command.downgrade(config, previous)
            assert "reviewed_task_version" not in {c["name"] for c in inspect(db).get_columns("task_review_records")}
            command.upgrade(config, "head")
            db.execute(text(
                "INSERT INTO task_review_records (original_task_id, task_version, reviewed_task_version, brief_revision, "
                "artifact_revision, verdict, reason, evidence, created_at) "
                "VALUES (8, 12, 11, 3, 4, 'reject', 'Needs rework', 'Recorded finding', CURRENT_TIMESTAMP)"
            ))
            db.commit()
            with pytest.raises(RuntimeError, match="discard recorded review revisions"):
                command.downgrade(config, previous)
            db.rollback()
            assert db.execute(text(
                "SELECT task_version, reviewed_task_version FROM task_review_records ORDER BY id"
            )).all() == [(9, None), (12, 11)]
    finally:
        engine.dispose()


@pytest.mark.sqlite
def test_merge_rule_upgrade_requires_an_explicit_scoped_opt_in(tmp_path, configure_database) -> None:
    path = tmp_path / "github_rules.db"
    configure_database(sqlite_url(path))
    engine = create_engine(f"sqlite:///{path}")
    legacy_url = "https://github.com/example/repo/pull/1"
    legacy_metadata = json.dumps({"github_type": "pull_request", "base_ref": "main", "merge_commit_sha": "a" * 40})
    try:
        with engine.connect() as db:
            command.upgrade(alembic_config(connection=db), "20261127_0033")
            db.execute(text(
                "INSERT INTO github_status_automation_rules "
                "(name, enabled, github_event_type, from_status, target_status, sort_order, created_at, updated_at) "
                "VALUES ('Open', true, 'github_pr_opened', 'planned', 'active', 10, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP), "
                "('Merge', true, 'github_pr_merged', 'active', 'resolved', 20, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)"
            ))
            db.execute(text(
                "INSERT INTO external_links (entity_type, entity_id, provider, url, status, metadata_json) "
                "VALUES ('task', 1, 'github', :url, 'merged', :metadata)"
            ), {"url": legacy_url, "metadata": legacy_metadata})
            db.commit()
        before, _, after = run_alembic_upgrade(backup=False, run_repairs=False)
        assert before.current_revision == "20261127_0033"
        assert after.current_revision == "20261211_0067"
        with engine.connect() as db:
            assert db.execute(text(
                "SELECT name, enabled, project_id, target_branch FROM github_status_automation_rules ORDER BY sort_order"
            )).all() == [("Open", True, None, None), ("Merge", False, None, None)]
            assert db.execute(text(
                "SELECT url, status, metadata_json, github_merge_observation FROM external_links"
            )).one() == (legacy_url, "merged", legacy_metadata, None)
    finally:
        engine.dispose()


@pytest.mark.sqlite
def test_schema_only_bootstrap_is_current_and_data_empty(
    tmp_path: Path,
    configure_database,
) -> None:
    path = tmp_path / "schema-only.db"
    configure_database(sqlite_url(path))

    before, backup, after = bootstrap_database_schema()

    assert before.state == "empty"
    assert backup is None
    assert after.state == "alembic_managed"
    assert after.is_current
    engine = create_engine(f"sqlite:///{path}")
    try:
        snapshot = schema_snapshot(engine)
        assert set(snapshot) == set(Base.metadata.tables)
        with engine.connect() as connection:
            for table_name in sorted(snapshot):
                quoted = connection.dialect.identifier_preparer.quote(table_name)
                assert connection.execute(
                    text(f"SELECT count(*) FROM {quoted}")
                ).scalar_one() == 0
    finally:
        engine.dispose()


@pytest.mark.sqlite
def test_live_schema_column_contract_matches_model_metadata(
    tmp_path: Path,
    configure_database,
) -> None:
    path = tmp_path / "metadata.db"
    configure_database(sqlite_url(path))
    bootstrap_database_schema()
    engine = create_engine(f"sqlite:///{path}")
    try:
        inspector = inspect(engine)
        for table_name, model_table in Base.metadata.tables.items():
            live_columns = {
                column["name"]: column
                for column in inspector.get_columns(table_name)
            }
            assert set(live_columns) == {column.name for column in model_table.columns}
            for model_column in model_table.columns:
                assert live_columns[model_column.name]["nullable"] == model_column.nullable
    finally:
        engine.dispose()


@pytest.mark.sqlite
def test_unknown_nonempty_schema_is_refused(
    tmp_path: Path,
    configure_database,
) -> None:
    path = tmp_path / "unknown.db"
    with sqlite3.connect(path) as connection:
        connection.execute("CREATE TABLE foreign_application_data (id INTEGER)")
    configure_database(sqlite_url(path))

    with pytest.raises(UpgradeError, match="not recognized"):
        run_alembic_upgrade(backup=False, run_repairs=False)


@pytest.mark.sqlite
def test_unknown_alembic_revision_is_refused(
    tmp_path: Path,
    configure_database,
) -> None:
    path = tmp_path / "unknown-revision.db"
    with sqlite3.connect(path) as connection:
        connection.execute(
            "CREATE TABLE alembic_version (version_num VARCHAR(32) NOT NULL)"
        )
        connection.execute(
            "INSERT INTO alembic_version (version_num) VALUES ('not_a_revision')"
        )
    configure_database(sqlite_url(path))

    with pytest.raises(UpgradeError, match="unknown Alembic revision"):
        run_alembic_upgrade(backup=False, run_repairs=False)


@pytest.mark.sqlite
def test_startup_assertion_refuses_stale_schema_without_mutation(
    tmp_path: Path,
    configure_database,
) -> None:
    path = tmp_path / "stale.db"
    configure_database(sqlite_url(path))
    bootstrap_database_schema()
    with sqlite3.connect(path) as connection:
        connection.execute("UPDATE alembic_version SET version_num = 'unreleased_revision'")

    with pytest.raises(UpgradeError, match="Database schema is not ready"):
        assert_database_current()

    assert inspect_database().current_revision == "unreleased_revision"


def test_alembic_config_preserves_percent_encoded_values(configure_database) -> None:
    database_url = "sqlite+aiosqlite:////tmp/workchord%25encoded.db"
    configure_database(database_url)
    assert alembic_config().get_main_option("sqlalchemy.url") == (
        "sqlite:////tmp/workchord%25encoded.db"
    )


@pytest.mark.sqlite
def test_iteration_closure_preserves_existing_reservations_and_fences_downgrade(tmp_path, configure_database):
    from alembic import command

    path = tmp_path / "iterations.db"
    configure_database(sqlite_url(path))
    engine = create_engine(f"sqlite:///{path}")
    previous, current = "20261202_0046", "20261202_0036"
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, previous)
            db.execute(text("INSERT INTO calendars (id, name, year, holidays, weekend_days, short_days) "
                            "VALUES (1, 'Work week', 2027, '[]', '[5,6]', '[]')"))
            db.execute(text("INSERT INTO iterations (name, start_date, end_date, calendar_id) "
                            "VALUES ('Delivery', '2027-01-04', '2027-01-15', 1)"))
            db.commit()
            command.upgrade(config, current)
            assert db.execute(text("SELECT closed_on, released_hours, end_date FROM iterations")).one() == (
                None, None, "2027-01-15")
            command.downgrade(config, previous)
            assert "closed_on" not in {column["name"] for column in inspect(db).get_columns("iterations")}
            command.upgrade(config, current)
            db.execute(text("UPDATE iterations SET closed_on='2027-01-05', released_hours=72"))
            db.commit()
            with pytest.raises(RuntimeError, match="restore released reservations"):
                command.downgrade(config, previous)
            assert db.scalar(text("SELECT released_hours FROM iterations")) == 72
    finally:
        engine.dispose()
