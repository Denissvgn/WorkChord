"""The local check runner counts a PostgreSQL test by the connections it opens."""

import sys
from pathlib import Path
from types import SimpleNamespace

import psycopg
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool

# CI puts only backend/ on the path, and the order of collection must not decide what imports.
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.ci.session_plugins import postgresql_usage as usage  # noqa: E402


@pytest.mark.postgresql
@pytest.mark.allow_network
async def test_every_way_of_connecting_that_tests_use_is_recorded(postgres_database, monkeypatch):
    url = postgres_database.url
    libpq_url = make_url(url).set(drivername="postgresql").render_as_string(hide_password=False)

    def direct():
        psycopg.connect(libpq_url).close()

    def direct_class():
        psycopg.Connection.connect(libpq_url).close()

    def sync_engine():
        engine = create_engine(url, poolclass=NullPool)
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        engine.dispose()

    async def async_engine():
        engine = create_async_engine(url, poolclass=NullPool)
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
        await engine.dispose()

    item = SimpleNamespace(user_properties=[])
    usage.pytest_configure(None)
    try:
        monkeypatch.setattr(usage, "_item", item)
        for connect in (direct, direct_class, sync_engine, async_engine):
            item.user_properties.clear()
            result = connect()
            if result is not None:
                await result
            assert item.user_properties == [(usage.OPENED, True)], connect.__name__
    finally:
        usage.pytest_unconfigure(None)
