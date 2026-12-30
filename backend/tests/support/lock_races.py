"""Let two real requests meet at a chosen row lock.

The order never comes from speed. The first request stops inside its open transaction, right after the statement
that locked a row, until the second one waits for a lock in PostgreSQL or has answered. On SQLite, which has one
writer, it stops after its first write until the second request attempts one. Every case runs on its own copy of
one prepared database, so the results of a race can be compared with those of the two requests one after the
other.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from contextvars import ContextVar
from pathlib import Path
import re
import shutil
from typing import Any

import psycopg
from sqlalchemy import event, text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.util import await_only

from tests.support.database import server_sqlite_connect_args

Send = Callable[[], Awaitable[Any]]
# A request that never gets as far as expected ends the test after this many seconds. No result depends on it.
LIMIT = 30
WHO: ContextVar[str | None] = ContextVar("racing_request", default=None)
WATCHED = ("planning_state", "projects", "iterations", "tasks", "agent_actors", "agent_runs", "supplier_accounts")
LOCKING_READ = re.compile(r"^SELECT .* FOR (?:NO KEY UPDATE|UPDATE|KEY SHARE|SHARE)", re.S)
COUNTED = ("execution_usage_records", "task_comments", "time_entries", "task_subscriptions", "task_events",
           "agent_run_events", "agent_harness_sessions", "agent_idempotency_records", "command_audit",
           "outbound_webhook_events")


def _lock_kind(statement: str) -> str | None:
    """What a statement locks, as its text shows: a watched table, whole tables, or the rows that an insert names."""
    statement = statement.lstrip()
    if LOCKING_READ.match(statement):
        return next((name for name in WATCHED if re.search(rf"\bFROM {name}\b", statement)), None)
    match = re.match(r"(UPDATE|DELETE FROM|INSERT INTO|LOCK TABLE) (\w+)", statement)
    if match is None:
        return None
    return match[2] if match[2] in WATCHED else match[1] if match[1] in {"INSERT INTO", "LOCK TABLE"} else None


class Races:
    """Copies of one prepared database, and the ways to send requests to them."""

    def __init__(self, factory, copy: Callable[[], Any], drop: Callable[[Any], None], read_saved):
        self.factory, self._copy, self._drop, self._read_saved = factory, copy, drop, read_saved

    @asynccontextmanager
    async def database(self) -> AsyncIterator[Any]:
        """One case: every session of the application works on a fresh copy."""
        origin = self.factory.kw["bind"]
        database, url = self._copy()
        options = {"connect_args": server_sqlite_connect_args(url)} if url.startswith("sqlite") else {}
        engine = create_async_engine(url, **options)
        if options:
            event.listen(engine.sync_engine, "connect", lambda connection, _: connection.execute("PRAGMA foreign_keys=ON"))
        self.factory.configure(bind=engine)
        try:
            yield engine
        finally:
            self.factory.configure(bind=origin)
            await engine.dispose()
            self._drop(database)

    async def saved(self) -> dict[str, Any]:
        """What the requests left: the task, and how many rows of each kind."""
        async with self.factory() as session:
            found = await self._read_saved(session)
            for table in COUNTED:
                found[table] = await session.scalar(text(f"SELECT count(*) FROM {table}"))
            return found

    async def one_after_the_other(self, first: Send, second: Send) -> tuple[Any, Any, dict[str, Any]]:
        async with self.database():
            return await answer(first), await answer(second), await self.saved()

    async def holds(self, send: Send) -> list[int]:
        """The statements of a request, by number, after which it holds a lock of another kind."""
        found: dict[str, int] = {}
        count = 0

        def after(_connection, _cursor, statement, _parameters, _context, _many):
            nonlocal count
            if WHO.get() != "alone":
                return
            count += 1
            kind = _lock_kind(statement)
            if kind is not None:
                found.setdefault(kind, count)

        async with self.database() as engine:
            event.listen(engine.sync_engine, "after_cursor_execute", after)
            WHO.set("alone")
            await answer(send)
            WHO.set(None)
        return list(found.values())

    async def race(self, first: Send, second: Send, hold: int) -> tuple[Any, Any, dict[str, Any]]:
        """Send ``first``, stop it after its statement number ``hold``, send ``second``, and let both finish."""
        async with self.database() as engine:
            one_writer = engine.dialect.name == "sqlite"
            held, asks = asyncio.Event(), asyncio.Event()
            count = 0

            def before(_connection, _cursor, statement, _parameters, _context, _many):
                if one_writer and WHO.get() == "second" and not statement.lstrip().startswith(("SELECT", "PRAGMA")):
                    asks.set()

            def after(_connection, _cursor, _statement, _parameters, _context, _many):
                nonlocal count
                if WHO.get() != "first":
                    return
                count += 1
                if count == hold:
                    held.set()
                    await_only(asyncio.wait_for(until_it_waits(), LIMIT))

            async def until_it_waits():
                while not (asks.is_set() or other.done() or not one_writer and waiting(engine.url)):
                    await asyncio.sleep(0.005)

            async def go(who: str, send: Send):
                WHO.set(who)
                if who == "second":
                    await asyncio.wait_for(held.wait(), LIMIT)
                return await answer(send)

            event.listen(engine.sync_engine, "before_cursor_execute", before)
            event.listen(engine.sync_engine, "after_cursor_execute", after)
            other = asyncio.create_task(go("second", second))
            one = asyncio.create_task(go("first", first))
            answers = await asyncio.gather(one, other)
            return (*answers, await self.saved())


async def answer(send: Send) -> Any:
    """The status of an answer, with its reason when it is a refusal, or the error that ended the request."""
    try:
        response = await send()
    except Exception as exc:  # noqa: BLE001 - an unhandled error is a result here
        return f"{type(exc).__name__}: {exc}"[:300]
    if response.status_code < 400:
        return response.status_code
    detail = response.json().get("detail")
    return response.status_code, detail.get("code") if isinstance(detail, dict) else str(detail)


def _connect(url: Any, **options: Any) -> psycopg.Connection:
    return psycopg.connect(host=url.host, port=url.port, user=url.username, password=url.password, dbname=url.database, **options)


def waiting(url: Any) -> list[str]:
    """The statements of this database that wait for a lock now."""
    with _connect(url, autocommit=True) as connection:
        return [row[0] for row in connection.execute(
            "SELECT query FROM pg_stat_activity WHERE datname = current_database() AND wait_event_type = 'Lock'")]


async def until_waiting(url: Any, number: int = 1) -> list[str]:
    async def poll():
        while len(found := waiting(url)) < number:
            await asyncio.sleep(0.005)
        return found
    return await asyncio.wait_for(poll(), LIMIT)


async def stop_after_a_given_back_round(engine: Any, send: Send, meanwhile: Send, second: Send | None = None,
                                        hold: int | None = None) -> tuple[list[Any], list[str]]:
    """Stop ``send`` once it gave back the rows of a round, let ``meanwhile`` happen, and go on.

    With ``second`` it stops again after its lock number ``hold`` from there on, counted by kind as in
    ``Races.holds``, until the second request waits for a lock or has answered. Returns the answers and the kinds.
    """
    given_back, go_on, held = asyncio.Event(), asyncio.Event(), asyncio.Event()
    kinds: list[str] = []

    async def until_it_waits():
        while not (other.done() or waiting(engine.url)):
            await asyncio.sleep(0.005)

    def after(_connection, _cursor, statement, _parameters, _context, _many):
        if WHO.get() != "stopped":
            return
        if not given_back.is_set():
            if statement.startswith("ROLLBACK TO SAVEPOINT"):
                given_back.set()
                await_only(asyncio.wait_for(go_on.wait(), LIMIT))
            return
        kind = _lock_kind(statement)
        if kind is not None and kind not in kinds:
            kinds.append(kind)
            if second is not None and len(kinds) == hold:
                held.set()
                await_only(asyncio.wait_for(until_it_waits(), LIMIT))

    async def stopped():
        WHO.set("stopped")
        return await answer(send)

    async def meet():
        await asyncio.wait_for(held.wait(), LIMIT)
        return await answer(second)

    event.listen(engine.sync_engine, "after_cursor_execute", after)
    first = asyncio.create_task(stopped())
    await asyncio.wait_for(given_back.wait(), LIMIT)
    assert await answer(meanwhile) == 200
    other = asyncio.create_task(meet()) if second is not None else None
    go_on.set()
    answers = [await first]
    if other is not None:
        answers.append(await other)
    return answers, kinds


class RawTransaction:
    """Another command, reduced to the rows that it locks one after the other."""

    def __init__(self, url: Any):
        self.connection = _connect(url)
        self.connection.execute("SET search_path TO workchord")
        self.connection.commit()

    async def execute(self, statement: str) -> None:
        await asyncio.wait_for(asyncio.to_thread(self.connection.execute, statement), LIMIT)

    def commit(self) -> None:
        self.connection.commit()

    def close(self) -> None:
        self.connection.close()


@asynccontextmanager
async def prepared(request, factory, read_saved) -> AsyncIterator[Races]:
    """Copies of the database that ``factory`` works on now. Its other sessions must be closed."""
    origin = factory.kw["bind"]
    await origin.dispose()
    if origin.dialect.name == "postgresql":
        manager, _ = request.getfixturevalue("postgres_schema_template")

        def copy():
            database = manager.create(template=origin.url.database)
            return database, database.url
        yield Races(factory, copy, manager.drop, read_saved)
        return
    source, number = Path(make_url(str(origin.url)).database), 0

    def copy_file():
        nonlocal number
        number += 1
        path = source.with_name(f"workchord_test_case_{number}.db")
        shutil.copyfile(source, path)
        return path, f"sqlite+aiosqlite:///{path}"
    yield Races(factory, copy_file, Path.unlink, read_saved)
