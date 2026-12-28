"""Pytest plugin: record which tests really opened a PostgreSQL database.

A ``postgresql`` marker and a configured server address say what a test is meant
to do, not what it did. ``run_backend_checks.py`` loads this plugin and counts a
test as run on PostgreSQL only when Psycopg opened a connection while it ran.
The record travels on the test report, so it also arrives from pytest-xdist
workers. A connection that only a child process opens is not seen.
"""

import functools

import pytest


OPENED = "postgresql_opened"

_item = None
_originals = []


def _record():
    if _item is not None and (OPENED, True) not in _item.user_properties:
        _item.user_properties.append((OPENED, True))


def _recording(connect):
    @functools.wraps(connect)
    def recording(*args, **kwargs):
        connection = connect(*args, **kwargs)
        _record()
        return connection

    return recording


def _recording_async(connect):
    @functools.wraps(connect)
    async def recording(*args, **kwargs):
        connection = await connect(*args, **kwargs)
        _record()
        return connection

    return recording


def _replace(owner, value):
    _originals.append((owner, vars(owner)["connect"]))
    owner.connect = value


def pytest_configure(config):
    try:
        import psycopg
    except ImportError:
        return
    # SQLAlchemy calls ``psycopg.connect`` and ``psycopg.AsyncConnection.connect``.
    _replace(psycopg, _recording(psycopg.connect))
    _replace(psycopg.Connection, classmethod(_recording(vars(psycopg.Connection)["connect"].__func__)))
    _replace(psycopg.AsyncConnection, classmethod(_recording_async(vars(psycopg.AsyncConnection)["connect"].__func__)))


def pytest_unconfigure(config):
    while _originals:
        owner, connect = _originals.pop()
        owner.connect = connect


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item):
    global _item
    _item = item
    try:
        yield
    finally:
        _item = None
