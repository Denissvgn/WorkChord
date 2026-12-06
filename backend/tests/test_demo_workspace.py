"""The demo workspace: a seed with every admin state, and a published credential that only a demo server honours."""

import importlib.util
from pathlib import Path

import httpx
import pytest
import pytest_asyncio
from fastapi import Depends, FastAPI
from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.cli import demo_workspace
from app.cli.demo_workspace import TEAM, database_state, refuse_unless_empty, seed_demo_workspace
from app.config import Settings, get_settings
from app.database import Base
from app.demo_mode import (
    DEMO_ADMIN_API_KEY,
    DEMO_MARKER_KEY,
    DemoWorkspaceRefusal,
    assert_demo_database,
    has_demo_marker,
)
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry
from app.models.project import Project
from app.models.system_settings import SystemSetting
from app.models.task import Task
from app.models.team_member import TeamMemberProfile
from app.security import ADMIN_API_KEY_HEADER, admin_api_key_is_valid, require_admin_api_key
from app.services.agent_team_setup_service import AgentTeamSetupService

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.usefixtures("deployed_agent_skill_release")


@pytest_asyncio.fixture(params=[
    pytest.param("sqlite", marks=pytest.mark.sqlite),
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.allow_network]),
])
async def demo_session(request, sqlite_engine, monkeypatch):
    monkeypatch.setenv("WORKCHORD_DEMO_MODE", "true")
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", DEMO_ADMIN_API_KEY)
    get_settings.cache_clear()
    engine = sqlite_engine
    if request.param == "postgresql":
        database = request.getfixturevalue("postgres_database")
        engine = create_async_engine(database.url)
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
    async with async_sessionmaker(engine, expire_on_commit=False)() as db:
        yield db
    get_settings.cache_clear()
    if request.param == "postgresql":
        await engine.dispose()


def connection_label(member) -> str:
    """The reading a person gets of a member, from the same fields the team page uses."""
    identity = member.runtime_identity
    if member.credential_delivery_state in {"uncertain", "pending"}:
        return "unconfirmed"
    if identity.refused_instance_id:
        return "refused"
    if member.acknowledgement_state != "current" or not member.package_acknowledged:
        return "waiting"
    if identity.state == "changed":
        return "changed"
    if member.connection_state == "unobserved":
        return "acknowledged"
    return "stale" if member.connection_state == "stale" else "connected"


async def test_the_seed_holds_each_connection_state_and_the_admin_surfaces(demo_session):
    await seed_demo_workspace(demo_session)
    assert await has_demo_marker(demo_session)
    assert await database_state(demo_session) == "demo"

    status = await AgentTeamSetupService(demo_session).status(
        demo_workspace._operator(), topology_key=demo_workspace.TOPOLOGY_KEY
    )
    seen = {member.actor_key: connection_label(member) for member in status.members}
    assert seen == {key: state for key, *_, state in TEAM}
    assert {"waiting", "acknowledged", "stale", "refused", "changed", "unconfirmed"} <= set(seen.values())

    async def count(model, *where):
        return await demo_session.scalar(select(func.count()).select_from(model).where(*where))

    assert await count(Project) >= 2
    assert await count(Task) >= 6
    catalog = (await demo_session.execute(select(AgentModelCatalogEntry))).scalars().all()
    assert any(not entry.enabled for entry in catalog) and sum(entry.enabled for entry in catalog) >= 4
    assert await count(AgentModelBinding) >= len(TEAM)
    assert await count(TeamMemberProfile, TeamMemberProfile.profile_kind == "hybrid") == 1
    assert await count(AgentActor) == len(TEAM)


async def test_the_seed_stores_no_credential(demo_session):
    await seed_demo_workspace(demo_session)
    hashes = (await demo_session.execute(select(AgentActor.api_key_hash))).scalars().all()
    assert hashes and all(len(value) >= 64 for value in hashes)
    marker = await demo_session.scalar(select(SystemSetting).where(SystemSetting.key == DEMO_MARKER_KEY))
    assert marker.is_secret is False and DEMO_ADMIN_API_KEY not in str(marker.value_json)


async def test_the_seed_refuses_a_database_that_holds_data(demo_session):
    demo_session.add(Project(name="Real work"))
    await demo_session.commit()
    assert await database_state(demo_session) == "foreign"
    with pytest.raises(DemoWorkspaceRefusal, match="not a demo workspace"):
        await seed_demo_workspace(demo_session)
    assert not await has_demo_marker(demo_session)
    assert await demo_session.scalar(select(func.count()).select_from(Project)) == 1


async def test_the_seed_refuses_a_database_with_only_settings(demo_session):
    demo_session.add(SystemSetting(key="smtp_host", category="mail", value_json="mail.example.test"))
    await demo_session.commit()
    with pytest.raises(DemoWorkspaceRefusal, match="not a demo workspace"):
        await refuse_unless_empty(demo_session)


async def test_the_seed_refuses_to_run_twice(demo_session):
    await seed_demo_workspace(demo_session)
    projects = await demo_session.scalar(select(func.count()).select_from(Project))
    with pytest.raises(DemoWorkspaceRefusal, match="already a seeded demo"):
        await seed_demo_workspace(demo_session)
    assert await demo_session.scalar(select(func.count()).select_from(Project)) == projects


async def test_a_demo_mode_server_needs_the_marker(demo_session):
    with pytest.raises(DemoWorkspaceRefusal, match="no demo marker"):
        await assert_demo_database(demo_session)
    await seed_demo_workspace(demo_session)
    await assert_demo_database(demo_session)


def test_settings_refuse_the_published_key_outside_demo_mode(monkeypatch):
    for name in ("WORKCHORD_DEMO_MODE", "WORKCHORD_ADMIN_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(ValidationError, match="published demo key"):
        Settings(_env_file=None, workchord_admin_api_key=DEMO_ADMIN_API_KEY)
    assert Settings(_env_file=None, workchord_admin_api_key=DEMO_ADMIN_API_KEY, workchord_demo_mode=True)
    assert Settings(_env_file=None, workchord_admin_api_key="a-private-key").workchord_demo_mode is False
    with pytest.raises(ValidationError, match="production"):
        Settings(_env_file=None, workchord_demo_mode=True, deployment_environment="production")


def test_the_key_check_rejects_the_demo_credential_when_demo_mode_is_off(monkeypatch):
    def configure(**values):
        settings = Settings.model_construct(**values)
        monkeypatch.setattr("app.security.get_settings", lambda: settings)

    configure(workchord_admin_api_key=DEMO_ADMIN_API_KEY, workchord_demo_mode=False)
    assert admin_api_key_is_valid(DEMO_ADMIN_API_KEY) is False
    configure(workchord_admin_api_key=DEMO_ADMIN_API_KEY, workchord_demo_mode=True)
    assert admin_api_key_is_valid(DEMO_ADMIN_API_KEY) is True
    assert admin_api_key_is_valid("another-value") is False
    configure(workchord_admin_api_key="a-private-key", workchord_demo_mode=False)
    assert admin_api_key_is_valid("a-private-key") is True
    assert admin_api_key_is_valid(DEMO_ADMIN_API_KEY) is False


async def test_an_admin_route_serves_the_demo_credential_only_in_demo_mode(monkeypatch):
    app = FastAPI()

    @app.get("/admin-only", dependencies=[Depends(require_admin_api_key)])
    async def admin_only():
        return {"ok": True}

    async def call() -> int:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://testserver") as client:
            return (await client.get("/admin-only", headers={ADMIN_API_KEY_HEADER: DEMO_ADMIN_API_KEY})).status_code

    for demo_mode, expected in ((True, 200), (False, 401)):
        settings = Settings.model_construct(workchord_admin_api_key=DEMO_ADMIN_API_KEY, workchord_demo_mode=demo_mode)
        monkeypatch.setattr("app.security.get_settings", lambda settings=settings: settings)
        assert await call() == expected


def test_the_start_command_fixes_the_settings_that_choose_data_and_keys(monkeypatch, tmp_path):
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", "a-private-key")
    monkeypatch.setenv("DATABASE_URL", "postgresql://real-host/real")
    monkeypatch.setenv("SETTINGS_ENCRYPTION_KEY", "a-private-encryption-key")
    monkeypatch.setenv("UNRELATED_SETTING", "kept")
    spec = importlib.util.spec_from_file_location("start_demo_workspace", ROOT / "scripts/demo/start_demo_workspace.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    environment = module.demo_environment(tmp_path, 8001, 5173, tmp_path / "skills")
    assert environment["WORKCHORD_ADMIN_API_KEY"] == DEMO_ADMIN_API_KEY
    assert environment["WORKCHORD_DEMO_MODE"] == "true"
    assert environment["DATABASE_URL"] == f"sqlite+aiosqlite:///{tmp_path / 'workchord-demo.db'}"
    assert "SETTINGS_ENCRYPTION_KEY" not in environment
    assert environment["UNRELATED_SETTING"] == "kept"


def test_the_start_command_prints_a_mint_command_for_its_own_database(tmp_path):
    spec = importlib.util.spec_from_file_location("start_demo_workspace", ROOT / "scripts/demo/start_demo_workspace.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    environment = module.demo_environment(tmp_path, 8001, 5173, tmp_path / "skills")
    command = module.mint_admin_code_command(tmp_path, environment)
    assert command.startswith(f"cd {tmp_path / 'run'} && ")
    assert f"DATABASE_URL=sqlite+aiosqlite:///{tmp_path / 'workchord-demo.db'}" in command
    assert "WORKCHORD_AUTH_MODE=trusted_local" in command and "WORKCHORD_DEMO_MODE=true" in command
    assert command.endswith("-m app.cli.local_admin_code")


def test_a_backend_env_file_does_not_reach_the_demo_server(tmp_path):
    import os
    import subprocess

    backend_env = ROOT / "backend" / ".env"
    if backend_env.exists():
        pytest.skip("a developer .env exists; not overwriting it")
    spec = importlib.util.spec_from_file_location("start_demo_workspace", ROOT / "scripts/demo/start_demo_workspace.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    environment = module.demo_environment(tmp_path, 8001, 5173, tmp_path / "skills")
    backend_env.write_text("SMTP_HOST=leaked.example.test\n")
    try:
        code = "from app.config import get_settings; print(get_settings().smtp_host)"
        for cwd, expected in ((ROOT / "backend", "leaked.example.test"), (module.run_directory(tmp_path), "")):
            result = subprocess.run([os.sys.executable, "-c", code], cwd=cwd, env=environment,
                                    capture_output=True, text=True, check=True)
            assert result.stdout.strip() == expected
    finally:
        backend_env.unlink()


async def test_init_db_requires_the_marker_in_demo_mode(demo_session, monkeypatch):
    from app import database

    class Factory:
        def __call__(self):
            return self

        async def __aenter__(self):
            return demo_session

        async def __aexit__(self, *exc):
            return False

    monkeypatch.setattr("app.services.upgrade_service.assert_database_current", lambda: None)
    monkeypatch.setattr(database, "async_session_maker", Factory())
    with pytest.raises(DemoWorkspaceRefusal, match="no demo marker"):
        await database.init_db()
    await seed_demo_workspace(demo_session)
    await database.init_db()
