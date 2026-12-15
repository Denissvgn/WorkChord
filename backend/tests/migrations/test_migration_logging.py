"""Logging contracts for in-process Alembic upgrades."""

import logging
import subprocess
import sys

import pytest

from app.database_runtime import logger as application_logger
from app.services.upgrade_service import run_alembic_upgrade


@pytest.mark.sqlite
def test_upgrade_preserves_configured_logging(tmp_path, configure_database, caplog):
    configure_database(f"sqlite+aiosqlite:///{tmp_path / 'configured.db'}")
    caplog.set_level(logging.INFO, logger=application_logger.name)
    caplog.set_level(logging.INFO, logger="alembic")
    root = logging.getLogger()
    handlers = tuple(root.handlers)

    application_logger.info("Application log before upgrade")
    _, _, after = run_alembic_upgrade(backup=False, run_repairs=False)
    application_logger.info("Application log after upgrade")

    assert after.is_current
    assert [
        record.getMessage() for record in caplog.records if record.name == application_logger.name
    ] == ["Application log before upgrade", "Application log after upgrade"]
    assert sum(
        record.name == "alembic.runtime.migration" and record.getMessage() == "Context impl SQLiteImpl."
        for record in caplog.records
    ) == 1
    assert tuple(root.handlers) == handlers


@pytest.mark.sqlite
def test_repeated_upgrades_keep_console_logging_safe(tmp_path, configure_database, monkeypatch):
    database_paths = [tmp_path / f"private-database-{index}.db" for index in range(3)]
    application_log = tmp_path / "application.log"
    configure_database(f"sqlite+aiosqlite:///{database_paths[0]}")
    synthetic_secret = "synthetic-webhook-secret-for-log-check"
    monkeypatch.setenv("GITHUB_WEBHOOK_SECRET", synthetic_secret)

    result = subprocess.run(
        [
            sys.executable,
            "-c",
            """
import logging
import os
import sys
from unittest.mock import patch

from alembic.runtime.migration import MigrationContext

from app.config import get_settings
from app.database_runtime import logger
from app.services.upgrade_service import run_alembic_upgrade

log_path, first_database, second_database, failing_database = sys.argv[1:]
root = logging.getLogger()
assert not root.handlers
migration_logger = logging.getLogger("alembic.runtime.migration")
migration_handlers = tuple(migration_logger.handlers)
migration_level = migration_logger.level

file_handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")
logger.addHandler(file_handler)
logger.setLevel(logging.INFO)
logger.propagate = False
original_stream = file_handler.stream


def upgrade(path):
    os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{path}"
    get_settings.cache_clear()
    return run_alembic_upgrade(backup=False, run_repairs=False)


def assert_logging_preserved():
    assert file_handler.stream is original_stream
    assert not original_stream.closed
    assert tuple(logger.handlers) == (file_handler,)
    assert not root.handlers
    assert tuple(migration_logger.handlers) == migration_handlers
    assert migration_logger.level == migration_level


try:
    logger.info("Application log before upgrade")
    for index, path in enumerate((first_database, second_database), start=1):
        _, _, after = upgrade(path)
        assert after.is_current
        assert_logging_preserved()
        logger.info("Application log after upgrade %d", index)

    failure = RuntimeError("Injected migration failure")
    with patch.object(MigrationContext, "run_migrations", side_effect=failure):
        try:
            upgrade(failing_database)
        except RuntimeError as error:
            assert error is failure
        else:
            raise AssertionError("Expected the migration to fail")
    assert_logging_preserved()
    logger.info("Application log after failed upgrade")
finally:
    logger.removeHandler(file_handler)
    file_handler.close()
""",
            str(application_log),
            *map(str, database_paths),
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr
    application_output = application_log.read_text(encoding="utf-8")
    assert application_output.splitlines() == [
        "Application log before upgrade",
        "Application log after upgrade 1",
        "Application log after upgrade 2",
        "Application log after failed upgrade",
    ]
    assert result.stderr.count("[alembic.runtime.migration] Context impl SQLiteImpl.") == 3
    output = result.stdout + result.stderr + application_output
    assert all(path.name not in output for path in database_paths)
    assert synthetic_secret not in output
