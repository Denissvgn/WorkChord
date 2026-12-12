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
    database_paths = [tmp_path / "private-database-one.db", tmp_path / "private-database-two.db"]
    configure_database(f"sqlite+aiosqlite:///{database_paths[0]}")
    synthetic_secret = "synthetic-webhook-secret-for-log-check"
    monkeypatch.setenv("GITHUB_WEBHOOK_SECRET", synthetic_secret)

    # A fresh process exercises Alembic's console setup without pytest's root handlers.
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            """
import os
import sys

from app.config import get_settings
from app.database_runtime import logger
from app.services.upgrade_service import run_alembic_upgrade

logger.warning("Application log before upgrade")
for index, path in enumerate(sys.argv[1:], start=1):
    os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{path}"
    get_settings.cache_clear()
    _, _, after = run_alembic_upgrade(backup=False, run_repairs=False)
    assert after.is_current
    logger.warning("Application log after upgrade %d", index)
""",
            *map(str, database_paths),
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr
    assert result.stderr.count("Application log before upgrade") == 1
    assert result.stderr.count("Application log after upgrade 1") == 1
    assert result.stderr.count("Application log after upgrade 2") == 1
    assert result.stderr.count("[alembic.runtime.migration] Context impl SQLiteImpl.") == 2
    output = result.stdout + result.stderr
    assert all(path.name not in output for path in database_paths)
    assert synthetic_secret not in output
