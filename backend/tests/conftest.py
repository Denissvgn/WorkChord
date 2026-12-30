"""Shared isolated SQLite and PostgreSQL lifecycle fixtures."""

from __future__ import annotations

from collections.abc import AsyncIterator, Awaitable, Callable, Iterator
from datetime import date
from itertools import count
import gc
import json
import os
os.environ.setdefault("WORKCHORD_AUTH_MODE", "trusted_local")
# The suites drive a mocked GitHub without a token, which a server allows only when it is told to.
# test_github_reads_configuration.py covers a server that is not.
os.environ.setdefault("GITHUB_ANONYMOUS_READS", "true")
from pathlib import Path
import shutil
import socket
import subprocess
import sys
from typing import Any

import pytest
import pytest_asyncio
from sqlalchemy import create_engine, event
from sqlalchemy.engine import make_url
from sqlalchemy.pool import NullPool
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.database import Base
from app.config import get_settings
from app.services.agent_routing_rollout import (
    AgentRoutingTopologyReadiness,
    reset_agent_routing_topology_readiness,
    set_agent_routing_topology_readiness,
)
from app.services.agent_skill_bundle_service import AgentSkillBundleService
from app import models  # noqa: F401 - register every mapper
from app.models.agent import AgentActor
from app.models.calendar import Calendar
from app.models.iteration import Iteration
from app.models.task import Task
from app.models.team_member import TeamMember, TeamMemberProfile
from tests.support import (
    FailureInjector,
    FrozenClock,
    LegacySQLiteFactory,
    MappedModelFactory,
    PostgresTestDatabase,
    PostgresTestDatabaseManager,
)
from tests.support.database import server_sqlite_connect_args
from tests.support.host_names import searched_journals, tmp_path  # noqa: F401 - fixtures for every test
from tests.support import lock_order
from tests.support.working_day import require_test_clock


# The mapped application keeps over half a million long-lived objects, and the
# default threshold rescans them so often that collection takes about a third of
# the test time. Collecting less often costs a few hundred megabytes per process.
gc.set_threshold(50_000, 10, 10)


lock_order.install()


@pytest.fixture(autouse=True)
def rows_locked_in_order() -> Iterator[None]:
    """Fail a test whose requests locked rows in an order that can deadlock on PostgreSQL."""

    lock_order.take_findings()
    yield
    findings = lock_order.take_findings()
    if findings:
        pytest.fail("Rows locked in the wrong order, see tests/support/lock_order.py:\n"
                    + "\n".join(map(str, findings)), pytrace=False)


@pytest.fixture(scope="session")
def agent_skill_artifact_root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Build the same integrity-indexed role release used in deployments."""
    root = Path(__file__).resolve().parents[2]
    output = tmp_path_factory.mktemp("agent-skills") / "release"
    subprocess.run(
        [sys.executable, str(root / "scripts/build_agent_skills.py"),
         "--skills-dir", str(root / "agent-skills"),
         "build", "--output-dir", str(output)],
        check=True, capture_output=True, text=True,
    )
    return output


@pytest.fixture
def deployed_agent_skill_release(
    agent_skill_artifact_root: Path, monkeypatch: pytest.MonkeyPatch,
) -> Iterator[Path]:
    monkeypatch.setenv("WORKCHORD_AGENT_SKILL_ARTIFACTS_DIR", str(agent_skill_artifact_root))
    monkeypatch.setenv("AGENT_SKILL_BUNDLES_PUBLIC", "false")
    monkeypatch.setenv("AGENT_SKILL_BUNDLE_TRUSTED_CHECKSUMS_SHA256", "")
    get_settings.cache_clear()
    AgentSkillBundleService.clear_cache()
    yield agent_skill_artifact_root
    AgentSkillBundleService.clear_cache()
    get_settings.cache_clear()


@pytest.fixture(autouse=True)
def no_unapproved_network(
    request: pytest.FixtureRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Fail unit tests that accidentally cross a network boundary."""

    if request.node.get_closest_marker("allow_network") is not None:
        return

    def blocked(*_args: Any, **_kwargs: Any) -> None:
        raise AssertionError(
            "Network access is disabled; mark an explicitly scoped test allow_network"
        )

    monkeypatch.setattr(socket.socket, "connect", blocked)
    monkeypatch.setattr(socket, "create_connection", blocked)


@pytest.fixture
def qualified_model_aware_routing_test_context(
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[None]:
    """Run legacy routing suites behind an explicit server-owned test topology."""

    monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "enforced")
    get_settings.cache_clear()
    token = set_agent_routing_topology_readiness(
        AgentRoutingTopologyReadiness.ready(
            topology_id="backend-test-topology",
            topology_revision=1,
        )
    )
    try:
        yield
    finally:
        reset_agent_routing_topology_readiness(token)
        get_settings.cache_clear()


@pytest.fixture
def mapped_model_factory() -> MappedModelFactory:
    return MappedModelFactory()


@pytest.fixture
def legacy_sqlite_factory() -> LegacySQLiteFactory:
    return LegacySQLiteFactory()


@pytest.fixture
def frozen_clock() -> FrozenClock:
    return FrozenClock()


@pytest.fixture
def failure_injector() -> FailureInjector:
    return FailureInjector()


@pytest.fixture
def configure_database(monkeypatch: pytest.MonkeyPatch):
    """Point shared database helpers at one test target and clear caches."""

    def configure(database_url: str, *, ssl_mode: str = "disable") -> str:
        monkeypatch.setenv("DATABASE_URL", database_url)
        monkeypatch.setenv("DEPLOYMENT_ENVIRONMENT", "test")
        monkeypatch.setenv("DATABASE_SSL_MODE", ssl_mode)
        get_settings.cache_clear()
        return database_url

    yield configure
    get_settings.cache_clear()


@pytest.fixture
def sqlite_database_url(tmp_path: Path) -> str:
    path = tmp_path / "workchord_test_unit.db"
    return f"sqlite+aiosqlite:///{path}"


@pytest.fixture(scope="session")
def sqlite_schema_template(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """One SQLite file per test process that holds the mapped schema, copied by each test."""

    path = tmp_path_factory.mktemp("sqlite-template") / "workchord_test_template.db"
    engine = create_engine(f"sqlite:///{path}", poolclass=NullPool)
    try:
        Base.metadata.create_all(engine)
    finally:
        engine.dispose()
    return path


@pytest_asyncio.fixture
async def sqlite_engine(sqlite_database_url: str, sqlite_schema_template: Path) -> AsyncIterator[AsyncEngine]:
    shutil.copyfile(sqlite_schema_template, make_url(sqlite_database_url).database)
    engine = create_async_engine(sqlite_database_url, connect_args=server_sqlite_connect_args(sqlite_database_url))

    @event.listens_for(engine.sync_engine, "connect")
    def enable_foreign_keys(dbapi_connection: Any, _connection_record: Any) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    try:
        yield engine
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def db_session_factory(
    sqlite_engine: AsyncEngine,
) -> AsyncIterator[async_sessionmaker[AsyncSession]]:
    """Yield a factory so concurrency tests can open independent transactions."""

    factory = async_sessionmaker(
        sqlite_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    yield factory


@pytest_asyncio.fixture
async def db_session(
    db_session_factory: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncSession]:
    async with db_session_factory() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def profile_factory(
    db_session: AsyncSession,
) -> AsyncIterator[Callable[..., Awaitable[TeamMemberProfile]]]:
    """Persist deterministic reusable routing profiles."""

    sequence = count(1)

    async def create_profile(**overrides: Any) -> TeamMemberProfile:
        marker = next(sequence)
        values: dict[str, Any] = {
            "seed_key": f"routing-test-profile-{marker}",
            "display_name": f"Routing Test Profile {marker}",
            "automation_enabled": True,
            "profile_kind": "agent",
            "assignment_modes": ["execution"],
        }
        values.update(overrides)
        profile = TeamMemberProfile(**values)
        db_session.add(profile)
        await db_session.flush()
        return profile

    yield create_profile


@pytest_asyncio.fixture
async def actor_factory(
    db_session: AsyncSession,
) -> AsyncIterator[Callable[..., Awaitable[AgentActor]]]:
    """Persist deterministic actors with optional profile bindings."""

    sequence = count(1)

    async def create_actor(
        *,
        profile: TeamMemberProfile | None = None,
        **overrides: Any,
    ) -> AgentActor:
        marker = next(sequence)
        values: dict[str, Any] = {
            "name": f"routing-test-actor-{marker}",
            "display_name": f"Routing Test Actor {marker}",
            "api_key_hash": f"routing-test-key-hash-{marker}",
            "scopes": json.dumps(["work:execute"], separators=(",", ":")),
            "enabled": True,
            "role": "worker",
        }
        if profile is not None:
            if "profile" in overrides or "profile_id" in overrides:
                raise TypeError(
                    "Pass either profile or a profile/profile_id override, not both"
                )
            values["profile"] = profile
        values.update(overrides)
        actor = AgentActor(**values)
        db_session.add(actor)
        await db_session.flush()
        return actor

    yield create_actor


@pytest_asyncio.fixture
async def team_member_factory(
    db_session: AsyncSession,
) -> AsyncIterator[Callable[..., Awaitable[TeamMember]]]:
    """Persist deterministic capacity owners with optional profile/iteration links."""

    sequence = count(1)

    async def create_team_member(
        *,
        profile: TeamMemberProfile | None = None,
        iteration: Iteration | None = None,
        **overrides: Any,
    ) -> TeamMember:
        marker = next(sequence)
        values: dict[str, Any] = {
            "name": f"Routing Test Member {marker}",
            "position": "Routing Test Capacity Owner",
        }
        if profile is not None:
            if "profile" in overrides or "profile_id" in overrides:
                raise TypeError(
                    "Pass either profile or a profile/profile_id override, not both"
                )
            values["profile"] = profile
        if iteration is not None:
            if "iteration" in overrides or "iteration_id" in overrides:
                raise TypeError(
                    "Pass either iteration or an iteration/iteration_id override, "
                    "not both"
                )
            values["iteration"] = iteration
        values.update(overrides)
        team_member = TeamMember(**values)
        db_session.add(team_member)
        await db_session.flush()
        return team_member

    yield create_team_member


@pytest_asyncio.fixture
async def task_factory(
    db_session: AsyncSession,
) -> AsyncIterator[Callable[..., Awaitable[Task]]]:
    """Persist deterministic tasks with an isolated valid calendar/iteration graph."""

    sequence = count(1)

    async def create_task(
        *,
        iteration: Iteration | None = None,
        assignee: TeamMember | None = None,
        **overrides: Any,
    ) -> Task:
        if {
            "iteration",
            "iteration_id",
            "assignee",
            "assignee_id",
        }.intersection(overrides):
            raise TypeError(
                "Pass iteration and assignee as explicit factory arguments"
            )

        marker = next(sequence)
        if (
            iteration is None
            and assignee is not None
            and assignee.iteration_id is not None
        ):
            iteration = await db_session.get(Iteration, assignee.iteration_id)
        if iteration is None:
            calendar = Calendar(
                name=f"Routing Test Calendar {marker}",
                year=2026,
            )
            iteration = Iteration(
                name=f"Routing Test Iteration {marker}",
                start_date=date(2026, 7, 1),
                end_date=date(2026, 7, 31),
                calendar=calendar,
            )
            db_session.add(iteration)
            await db_session.flush()

        if assignee is not None and assignee.iteration_id is None:
            assignee.iteration = iteration

        values: dict[str, Any] = {
            "title": f"Routing Test Task {marker}",
            "iteration": iteration,
        }
        if assignee is not None:
            values["assignee"] = assignee
        values.update(overrides)
        task = Task(**values)
        db_session.add(task)
        await db_session.flush()
        return task

    yield create_task


@pytest.fixture
def postgres_database() -> Iterator[PostgresTestDatabase]:
    admin_url = os.environ.get("POSTGRES_ADMIN_URL")
    if not admin_url:
        pytest.skip("POSTGRES_ADMIN_URL is required for PostgreSQL integration tests")
    manager = PostgresTestDatabaseManager(
        admin_url,
        deployment_environment=os.environ.get("DEPLOYMENT_ENVIRONMENT"),
    )
    try:
        with manager.database() as database:
            yield database
    finally:
        manager.cleanup()



@pytest.fixture(scope="session")
def postgres_schema_template() -> Iterator[tuple[PostgresTestDatabaseManager, str]]:
    """One database per test process holding the mapped schema, copied by each test.

    Under pytest-xdist every worker builds its own template, so workers never
    copy from a database another worker is reading.
    """

    admin_url = os.environ.get("POSTGRES_ADMIN_URL")
    if not admin_url:
        pytest.skip("POSTGRES_ADMIN_URL is required for PostgreSQL integration tests")
    manager = PostgresTestDatabaseManager(
        admin_url,
        deployment_environment=os.environ.get("DEPLOYMENT_ENVIRONMENT"),
    )
    try:
        template = manager.create()
        engine = create_engine(template.url, poolclass=NullPool)
        try:
            Base.metadata.create_all(engine)
        finally:
            engine.dispose()
        yield manager, template.name
    finally:
        manager.cleanup()


@pytest.fixture
def postgres_schema_database(
    postgres_schema_template: tuple[PostgresTestDatabaseManager, str],
) -> Iterator[PostgresTestDatabase]:
    """A fresh PostgreSQL database that already has the ``Base.metadata`` schema.

    It is copied from the process template, which is much faster than running
    ``Base.metadata.create_all`` for every test. Use ``postgres_database`` for an
    empty database, for example to run migrations.
    """

    manager, template = postgres_schema_template
    database = manager.create(template=template)
    try:
        yield database
    finally:
        manager.drop(database)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_teardown(item: pytest.Item) -> Iterator[None]:
    """After every test, require that it left the one test clock as it was.

    A hook and not a fixture: it runs when the fixtures, monkeypatch included, have undone what they changed.
    """
    try:
        return (yield)
    finally:
        require_test_clock("This test, or a fixture or module that it uses,")


def pytest_terminal_summary(terminalreporter: Any, exitstatus: int, config: pytest.Config) -> None:
    """Say how many PostgreSQL variants skipped when no PostgreSQL server was configured."""

    if os.environ.get("POSTGRES_ADMIN_URL"):
        return
    # Reports carry the item's keywords, markers included, also from
    # pytest-xdist workers, whose collection the controller never sees.
    skipped = {
        report.nodeid
        for report in terminalreporter.stats.get("skipped", [])
        if "postgresql" in getattr(report, "keywords", {})
    }
    terminalreporter.write_line(
        f"PostgreSQL variants skipped: {len(skipped)} (POSTGRES_ADMIN_URL is not set)"
    )
