"""The demo workspace: a seed with every admin state, and a published credential that only a demo server honours."""

import importlib.util
import os
import shutil
import socket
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
from app.services.agent_team_credentials import FilesystemAgentTeamCredentialSink
from app.services.agent_team_setup_service import AgentTeamSetupService
from tests.support.working_day import child_clock_directory

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.usefixtures("deployed_agent_skill_release")


@pytest.fixture(autouse=True)
def no_reserved_ports(monkeypatch):
    """The start command reads this setting of the machine; the tests choose their own ports."""
    monkeypatch.delenv("WORKCHORD_RESERVED_PORTS", raising=False)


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
        database = request.getfixturevalue("postgres_schema_database")
        engine = create_async_engine(database.url)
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
    from app.services.operating_teams import initialize_team_policy
    await initialize_team_policy(demo_session)
    await refuse_unless_empty(demo_session)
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


def test_the_demo_gets_an_owner_only_credential_folder_for_connect(monkeypatch, tmp_path):
    import stat

    monkeypatch.setenv("AGENT_TEAM_CREDENTIAL_SINK_DIR", "/somewhere/real")
    module = start_command_module()
    environment = module.demo_environment(tmp_path, 8001, 5173, tmp_path / "skills")
    folder = module.credentials_directory(tmp_path)
    assert environment["AGENT_TEAM_CREDENTIAL_SINK_DIR"] == str(folder) == str(tmp_path / "credentials")
    assert stat.S_IMODE(folder.stat().st_mode) == 0o700
    sink = FilesystemAgentTeamCredentialSink(directory=environment["AGENT_TEAM_CREDENTIAL_SINK_DIR"], reference="demo")
    assert sink.available
    folder.chmod(0o755)
    assert module.credentials_directory(tmp_path) == folder
    assert stat.S_IMODE(folder.stat().st_mode) == 0o700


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


def start_command_module():
    spec = importlib.util.spec_from_file_location("start_demo_workspace", ROOT / "scripts/demo/start_demo_workspace.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_start_command_says_where_the_code_goes_and_how_to_get_another(monkeypatch, tmp_path):
    import shlex
    from datetime import datetime, timezone

    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", "a-private-key")
    monkeypatch.setenv("MAINTENANCE_MODE", "read_only")
    module = start_command_module()
    environment = module.demo_environment(tmp_path, 8001, 5173, tmp_path / "skills")
    cwd = module.run_directory(tmp_path)
    expires = datetime(2026, 1, 20, 9, 30, 15, tzinfo=timezone.utc)
    text = module.admin_code_instructions("ABCD2345", expires, "http://localhost:5173", environment, cwd)
    lines = text.splitlines()

    assert lines[0] == "Local admin code: ABCD2345"
    assert f"until {expires.astimezone().strftime('%H:%M:%S')} (five minutes)" in lines[1]
    assert ("open http://localhost:5173, then Settings, then Access: enter it under Admin access "
            "in the Admin code field and choose Confirm") in lines[2]
    assert "Unlock admin view" in lines[3]
    # The names are the ones the browser shows.
    copy = (ROOT / "frontend/src/i18n/adminView.ts").read_text()
    for shown in ("title: 'Admin access'", "codeLabel: 'Admin code'", "confirm: 'Confirm'", "unlockAction: 'Unlock admin view'"):
        assert shown in copy
    assert "access: 'Access'" in (ROOT / "frontend/src/i18n/resources.en.ts").read_text()

    words = shlex.split(lines[-1])
    assert words[:3] == ["cd", str(cwd), "&&"]
    assert words[3:5] == ["env", "-i"]
    assert words[-3:] == [module.sys.executable, "-m", "app.cli.local_admin_code"]
    settings = dict(word.split("=", 1) for word in words[5:-3])
    assert settings["DATABASE_URL"] == f"sqlite+aiosqlite:///{tmp_path / 'workchord-demo.db'}"
    assert settings["WORKCHORD_AUTH_MODE"] == "trusted_local"
    assert settings["WORKCHORD_DEMO_MODE"] == "true"
    assert settings["WORKCHORD_ADMIN_API_KEY"] == DEMO_ADMIN_API_KEY
    assert "MAINTENANCE_MODE" not in settings


@pytest.mark.sqlite
async def test_the_start_command_issues_codes_that_confirm_a_demo_browser(monkeypatch, tmp_path):
    import subprocess
    from datetime import timedelta

    from fastapi import Request

    from app.commands import command_transaction
    from app.database import get_db, request_command_mode
    from app.main import app
    from app.models.user_session import UserSession
    from app.services.identity_service import digest
    from app.utils.time import utc_now

    module = start_command_module()
    environment = module.demo_environment(tmp_path, 8001, 5173, tmp_path / "skills")
    cwd = module.run_directory(tmp_path)
    # The command that issues a code is its own program; put it on the clock of the server that this test is.
    clock = child_clock_directory(tmp_path / "test-clock")
    environment["PYTHONPATH"] = os.pathsep.join([str(clock), environment["PYTHONPATH"]])
    for name in ("WORKCHORD_DEMO_MODE", "WORKCHORD_ADMIN_API_KEY", "WORKCHORD_AUTH_MODE"):
        monkeypatch.setenv(name, environment[name])
    monkeypatch.setenv("CORS_ORIGINS", '["https://test"]')
    get_settings.cache_clear()
    engine = create_async_engine(environment["DATABASE_URL"])
    factory = async_sessionmaker(engine, expire_on_commit=False)
    token = "d" * 43
    try:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        async with factory() as db:
            await seed_demo_workspace(db)
            db.add(UserSession(session_token_hash=digest(token), ip_address="127.0.0.1", user_agent="demo-browser",
                               expires_at=utc_now() + timedelta(hours=1)))
            await db.commit()

        code, expires = module.issue_local_admin_code(environment, cwd)
        assert len(code) == 8
        assert timedelta(minutes=4) < expires - utc_now() <= timedelta(minutes=5)
        printed = module.admin_code_instructions(code, expires, "http://localhost:5173", environment, cwd)
        fresh = subprocess.run(printed.splitlines()[-1].strip(), shell=True, capture_output=True, text=True, check=True)
        fresh_code = fresh.stdout.strip()
        assert len(fresh_code) == 8 and fresh_code != code

        async def demo_db(request: Request):
            async with factory() as db:
                async with command_transaction(db, mode=await request_command_mode(request)):
                    yield db

        previous = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = demo_db
        try:
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test",
                                         cookies={"workchord_session": token}) as browser:
                assert (await browser.get("/api/auth/me")).json()["admin"] is False
                for issued in (code, fresh_code):
                    confirmed = await browser.post("/api/auth/local-admin/confirm", json={"code": issued})
                    assert confirmed.status_code == 200, confirmed.text
                    assert confirmed.json()["local_admin_confirmed"] is True
                assert (await browser.get("/api/auth/me")).json()["admin"] is True
                reused = await browser.post("/api/auth/local-admin/confirm", json={"code": code})
                assert reused.status_code == 403
        finally:
            app.dependency_overrides.clear()
            app.dependency_overrides.update(previous)
    finally:
        await engine.dispose()
        get_settings.cache_clear()


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


@pytest.mark.allow_network
@pytest.mark.skipif(os.name != "posix", reason="The demo launcher passes listener descriptors on POSIX")
@pytest.mark.parametrize("service", ["backend", "frontend"])
@pytest.mark.parametrize("host", ["127.0.0.1", "0.0.0.0", "::1"])
def test_the_demo_checks_both_loopback_families_before_setup(monkeypatch, tmp_path, capsys, service, host):
    import errno

    module = start_command_module()
    monkeypatch.setattr(module, "reexec_in_backend_environment", lambda _: None)
    monkeypatch.setattr(module, "run_setup", lambda *args, **kwargs: pytest.fail("setup started"))
    monkeypatch.setattr(module, "issue_local_admin_code", lambda *args: pytest.fail("issued a code"))
    data_dir = tmp_path / "demo"
    family = socket.AF_INET6 if host == "::1" else socket.AF_INET
    try:
        listener = socket.socket(family, socket.SOCK_STREAM)
    except OSError as error:
        if family == socket.AF_INET6 and error.errno in (errno.EAFNOSUPPORT, errno.EPROTONOSUPPORT):
            pytest.skip("IPv6 sockets are unavailable")
        raise
    with listener:
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        if family == socket.AF_INET6:
            listener.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
        try:
            listener.bind((host, 0))
        except OSError as error:
            if family == socket.AF_INET6 and error.errno == errno.EADDRNOTAVAIL:
                pytest.skip("IPv6 loopback is unavailable")
            raise
        listener.listen()
        occupied = listener.getsockname()[1]
        if service == "backend":
            args = ["--backend-port", str(occupied), "--no-frontend"]
        else:
            backend_port = free_port()
            while backend_port == occupied:
                backend_port = free_port()
            args = ["--frontend-port", str(occupied), "--backend-port", str(backend_port)]
        monkeypatch.setattr(module.sys, "argv", ["demo", *args, "--data-dir", str(data_dir)])
        with pytest.raises(SystemExit, match=f"The {service} port {occupied} is unavailable") as failure:
            module.main()
        assert "http://" not in str(failure.value)
        loopback = "127.0.0.1" if host == "0.0.0.0" else host
        listener.settimeout(1)
        with socket.create_connection((loopback, occupied), timeout=1) as client:
            marker = b"intentional client\n"
            client.sendall(marker)
            accepted, peer = listener.accept()
            with accepted, accepted.makefile("rb") as stream:
                accepted.settimeout(1)
                assert peer == client.getsockname()
                assert stream.readline() == marker
    output = capsys.readouterr()
    assert "http://" not in output.out + output.err
    assert "Local admin code" not in output.out + output.err
    assert not data_dir.exists()


@pytest.fixture
def demo_http_servers():
    """Disposable loopback servers that answer readiness requests with controlled headers."""
    from contextlib import ExitStack
    from http.server import BaseHTTPRequestHandler, HTTPServer
    from threading import Thread

    with ExitStack() as cleanup:
        def start(response_headers, status=200, *, listener_fd=None):
            class Handler(BaseHTTPRequestHandler):
                def do_GET(self):
                    self.send_response(status)
                    for name, value in response_headers().items():
                        self.send_header(name, value)
                    self.send_header("Content-Length", "0")
                    self.end_headers()

                def log_message(self, *_):
                    pass

            server = cleanup.enter_context(HTTPServer(
                ("127.0.0.1", 0), Handler, bind_and_activate=listener_fd is None,
            ))
            if listener_fd is not None:
                server.socket.close()
                server.socket = socket.fromfd(listener_fd, socket.AF_INET, socket.SOCK_STREAM)
                server.server_address = server.socket.getsockname()
                server.server_activate()
            thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
            thread.start()
            cleanup.callback(thread.join)
            cleanup.callback(server.shutdown)
            return server

        yield start


@pytest.mark.allow_network
def test_readiness_does_not_follow_a_redirect(demo_http_servers):
    from unittest.mock import Mock

    module = start_command_module()
    headers = {module.LAUNCH_HEADER: "expected-launch"}
    target = demo_http_servers(lambda: headers)
    redirect = demo_http_servers(
        lambda: {**headers, "Location": f"http://127.0.0.1:{target.server_port}/health/ready"}, status=302,
    )
    process = Mock()
    process.poll.return_value = None

    with pytest.raises(SystemExit, match="The backend did not become ready"):
        module.wait_ready("backend", redirect.socket, "/health/ready", process, "expected-launch",
                          module.StopRequest(), seconds=0.25)


@pytest.mark.allow_network
@pytest.mark.skipif(os.name != "posix", reason="The demo launcher passes listener descriptors on POSIX")
def test_reserved_listener_requires_ready_child_identity(demo_http_servers):
    module = start_command_module()
    path = "/health/ready"
    launch_id = "expected-launch"
    with socket.socket() as listener:
        listener.bind((module.DEMO_HOST, 0))
        address = listener.getsockname()
        assert not module.probe_ready("backend", listener, path, launch_id)
        assert_replacement_cannot_bind(address[1])

        demo_http_servers(lambda: {module.LAUNCH_HEADER: launch_id}, listener_fd=listener.fileno())
        with pytest.raises(SystemExit, match="did not identify this demo"):
            module.probe_ready("backend", listener, path, "other-launch")
        assert module.probe_ready("backend", listener, path, launch_id)


@pytest.fixture
def fake_demo_launch(monkeypatch, tmp_path, demo_http_servers):
    from datetime import datetime, timezone
    from types import SimpleNamespace
    from unittest.mock import Mock

    if os.name != "posix":
        pytest.skip("The demo launcher passes listener descriptors on POSIX")
    module = start_command_module()
    monkeypatch.setattr(module, "reexec_in_backend_environment", lambda _: None)
    monkeypatch.setattr(module.signal, "signal", lambda *args: None)
    timers = []
    monkeypatch.setattr(module.signal, "setitimer", lambda which, *values: timers.append(values))
    monkeypatch.setattr(module, "ROOT", tmp_path)
    (tmp_path / "frontend" / "node_modules").mkdir(parents=True)
    data_dir = tmp_path / "demo"
    unrelated = tmp_path / "other-demo"
    unrelated.mkdir()
    (unrelated / "keep").touch()
    backend_port, frontend_port = free_port(), free_port()
    while frontend_port == backend_port:
        frontend_port = free_port()
    ports = {"backend": backend_port, "frontend": frontend_port}

    def configure(*, backend_only=False, retain=False):
        args = ["demo", "--backend-port", str(backend_port), "--frontend-port", str(frontend_port)]
        if backend_only:
            args.append("--no-frontend")
        if retain:
            args.extend(["--data-dir", str(data_dir)])
        monkeypatch.setattr(module.sys, "argv", args)

    def make_temp_dir(**kwargs):
        data_dir.mkdir()
        return str(data_dir)

    monkeypatch.setattr(module.tempfile, "mkdtemp", make_temp_dir)
    seed_commands = Mock()
    monkeypatch.setattr(module, "run_setup", seed_commands)
    fake_code = "fake-demo-code"
    issue_code = Mock(return_value=(fake_code, datetime(2026, 1, 1, tzinfo=timezone.utc)))
    monkeypatch.setattr(module, "issue_local_admin_code", issue_code)
    monkeypatch.setattr(module, "monitor", Mock(side_effect=AssertionError("started monitoring a failed launch")))
    monkeypatch.setattr(module.StopRequest, "wait", Mock(side_effect=AssertionError("retried a readiness probe")))
    children = {}
    servers = {}
    listeners = {}
    reserve_ports = module.reserve_ports

    def reserve(required_ports, reservations):
        listeners.update(reserve_ports(required_ports, reservations))
        return listeners

    monkeypatch.setattr(module, "reserve_ports", reserve)
    headers = Mock(side_effect=lambda service, launch_id: {module.LAUNCH_HEADER: launch_id})

    def close_server(service):
        servers[service].shutdown()
        servers[service].server_close()

    def launch(command, **kwargs):
        child = Mock()
        child.poll.return_value = None
        if command[0] == "node":
            service, fd, launch_id = "frontend", int(command[-1]), command[5]
            assert command[2] == module.DEMO_HOST
            assert int(command[3]) == frontend_port
            assert kwargs["env"]["VITE_API_URL"] == f"http://{module.DEMO_HOST}:{backend_port}"
        else:
            assert command[2] == "--serve-backend"
            service, fd, launch_id = "backend", int(command[3]), command[4]
        assert kwargs["pass_fds"] == (fd,)
        assert listeners[service].fileno() == fd
        server = demo_http_servers(lambda: headers(service, launch_id), listener_fd=fd)
        assert server.server_address == (module.DEMO_HOST, ports[service])
        servers[service] = server
        child.terminate.side_effect = lambda: close_server(service)
        children[service] = child
        return child

    monkeypatch.setattr(module.subprocess, "Popen", launch)
    return SimpleNamespace(
        module=module, configure=configure, ports=ports, listeners=listeners, children=children,
        seed_commands=seed_commands, issue_code=issue_code, fake_code=fake_code, headers=headers,
        close_server=close_server, data_dir=data_dir, unrelated=unrelated, timers=timers,
    )


def assert_demo_cleanup(demo, *, backend_only=False, retain=False):
    assert set(demo.children) == ({"backend"} if backend_only else {"backend", "frontend"})
    for child in demo.children.values():
        child.terminate.assert_called_once_with()
        child.wait.assert_called_once()
        assert 0 <= child.wait.call_args.kwargs["timeout"] <= demo.module.CHILD_EXIT_TIMEOUT
    assert all(listener.fileno() == -1 for listener in demo.listeners.values())
    assert demo.data_dir.exists() is retain
    if retain:
        assert list((demo.data_dir / "credentials").iterdir()) == []
    assert (demo.unrelated / "keep").is_file()


def assert_no_announcement(demo, capsys):
    captured = capsys.readouterr()
    output = captured.out + captured.err
    assert "http://" not in output
    assert "Local admin code" not in output
    assert demo.fake_code not in output


@pytest.mark.allow_network
@pytest.mark.parametrize(("service", "backend_only", "boundary", "retain"), [
    ("backend", True, "startup", False),
    ("frontend", False, "startup", False),
    ("frontend", False, "startup", True),
    ("backend", False, "before-code", False),
    ("frontend", False, "before-code", False),
    ("backend", True, "before-code", True),
    ("backend", False, "after-code", False),
    ("frontend", False, "after-code", True),
    ("backend", True, "after-code", False),
])
def test_an_unexpected_readiness_identity_never_publishes_the_demo(
    fake_demo_launch, capsys, service, backend_only, boundary, retain,
):
    demo = fake_demo_launch
    demo.configure(backend_only=backend_only, retain=retain)
    failed_probe = {"startup": 1, "before-code": 2, "after-code": 3}[boundary]
    probe_count = 0

    def response_headers(responding_service, launch_id):
        nonlocal probe_count
        if responding_service == service:
            probe_count += 1
            if probe_count == failed_probe:
                return {} if service == "backend" and boundary == "startup" else {
                    demo.module.LAUNCH_HEADER: "foreign-launch",
                }
        return {demo.module.LAUNCH_HEADER: launch_id}

    demo.headers.side_effect = response_headers
    with pytest.raises(SystemExit, match=rf"The {service} readiness response .* did not identify this demo") as failure:
        demo.module.main()
    assert "http://" not in str(failure.value)
    assert_no_announcement(demo, capsys)
    if boundary == "after-code":
        demo.issue_code.assert_called_once()
    else:
        demo.issue_code.assert_not_called()
    assert demo.seed_commands.call_count == 4
    assert probe_count == failed_probe
    assert_demo_cleanup(demo, backend_only=backend_only, retain=retain)


def assert_replacement_cannot_bind(port):
    import errno

    with socket.socket() as replacement:
        replacement.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        with pytest.raises(OSError) as exc:
            replacement.bind(("127.0.0.1", port))
        assert exc.value.errno == errno.EADDRINUSE


@pytest.mark.allow_network
@pytest.mark.parametrize("backend_only", [False, True])
def test_required_ports_are_reserved_during_seeding(fake_demo_launch, capsys, backend_only):
    demo = fake_demo_launch
    demo.configure(backend_only=backend_only)
    required = ["backend"] if backend_only else ["backend", "frontend"]
    attempted = []

    def seed(command, *_):
        if command[-1] == "seed":
            assert not demo.children
            for service in required:
                assert_replacement_cannot_bind(demo.ports[service])
                attempted.append(service)

    def monitor(children, stop):
        assert all(listener.fileno() == -1 for listener in demo.listeners.values())
        assert demo.timers[-1] == (0,)  # the announcement left no timer running
        return 0

    demo.seed_commands.side_effect = seed
    demo.module.monitor.side_effect = monitor
    with socket.socket() as unused_frontend:
        if backend_only:
            unused_frontend.bind((demo.module.DEMO_HOST, demo.ports["frontend"]))
            unused_frontend.listen()
        assert demo.module.main() == 0
    assert attempted == required
    demo.issue_code.assert_called_once()
    named, address_port = ("API", demo.ports["backend"]) if backend_only else ("workspace", demo.ports["frontend"])
    printed = capsys.readouterr().out
    assert f"WorkChord demo {named}: http://{demo.module.DEMO_HOST}:{address_port}\n" in printed
    assert ("VITE_API_URL=" in printed) is backend_only
    assert_demo_cleanup(demo, backend_only=backend_only)


@pytest.mark.allow_network
def test_a_backend_only_start_names_the_api_and_sends_the_reader_to_their_own_frontend(fake_demo_launch, capsys):
    import shlex

    demo = fake_demo_launch
    demo.configure(backend_only=True)
    demo.module.monitor.side_effect = lambda children, stop: 0
    assert demo.module.main() == 0

    printed = capsys.readouterr().out
    api = f"http://127.0.0.1:{demo.ports['backend']}"
    frontend = f"http://127.0.0.1:{demo.ports['frontend']}"
    assert f"WorkChord demo API: {api}\n" in printed
    assert "WorkChord demo workspace" not in printed
    command = next(line for line in printed.splitlines() if "VITE_API_URL=" in line)
    assert shlex.split(command) == [
        f"VITE_API_URL={api}", "npm", "--prefix", str(demo.module.ROOT / "frontend"), "run", "dev", "--",
        "--host", "127.0.0.1", "--port", str(demo.ports["frontend"]), "--strictPort",
    ]
    assert f"Then open the app at {frontend}." in printed
    assert f"open {frontend}, then Settings, then Access" in printed
    assert f"open {api}" not in printed
    # The server takes browser changes from the address the reader is sent to.
    environment = demo.issue_code.call_args.args[0]
    assert f'"{frontend}"' in environment["CORS_ORIGINS"]


def run_start_command(monkeypatch, *arguments: str):
    """Run ``main`` with what would create anything replaced, and return what it asked to start."""
    module = start_command_module()
    reexecuted, launched = [], []
    monkeypatch.setattr(module, "reexec_in_backend_environment", reexecuted.append)
    monkeypatch.setattr(module, "launch_demo", lambda *launch: launched.append(launch) or 0)
    monkeypatch.setattr(module.sys, "argv", ["demo", *arguments])
    return module.main, reexecuted, launched


def assert_refused(monkeypatch, capsys, arguments: list[str], refusal: str) -> None:
    main, reexecuted, launched = run_start_command(monkeypatch, *arguments)
    with pytest.raises(SystemExit) as stopped:
        main()
    assert stopped.value.code == 2
    assert refusal in capsys.readouterr().err
    assert reexecuted == launched == []


@pytest.mark.parametrize("frontend", [[], ["--no-frontend"]], ids=["frontend", "backend-only"])
@pytest.mark.parametrize(("option", "port"), [
    ("--backend-port", "49001"), ("--backend-port", "49003"),
    ("--frontend-port", "49001"), ("--frontend-port", "49002"),
])
def test_the_start_command_keeps_the_ports_of_the_setting_free(monkeypatch, capsys, frontend, option, port):
    monkeypatch.setenv("WORKCHORD_RESERVED_PORTS", "49001, 49002,49003")
    assert_refused(monkeypatch, capsys, [option, port, *frontend],
                   f"{option} {port} is named in WORKCHORD_RESERVED_PORTS")


@pytest.mark.parametrize(("option", "port"), [("--backend-port", 8001), ("--frontend-port", 5173)])
def test_the_start_command_keeps_a_default_port_free_too(monkeypatch, capsys, option, port):
    monkeypatch.setenv("WORKCHORD_RESERVED_PORTS", str(port))
    assert_refused(monkeypatch, capsys, [], f"{option} {port} is named in WORKCHORD_RESERVED_PORTS")


@pytest.mark.parametrize(("setting", "wrong"), [
    ("web", "web"), ("49001,web", "web"), ("49001 49002", "49001 49002"), ("49001,", ""), ("0", "0"),
    ("65536", "65536"), ("-1", "-1"), ("49001.5", "49001.5"), ("49000-49010", "49000-49010"),
])
def test_the_start_command_refuses_a_wrong_list_of_reserved_ports(monkeypatch, capsys, setting, wrong):
    monkeypatch.setenv("WORKCHORD_RESERVED_PORTS", setting)
    assert_refused(monkeypatch, capsys, ["--backend-port", "49011", "--frontend-port", "49012"],
                   f"WORKCHORD_RESERVED_PORTS holds {wrong!r}, which is not a port")


@pytest.mark.parametrize("setting", [None, "", "  ", "49001"], ids=["unset", "empty", "blank", "other-ports"])
def test_the_start_command_takes_any_port_that_the_setting_does_not_name(monkeypatch, setting):
    if setting is not None:
        monkeypatch.setenv("WORKCHORD_RESERVED_PORTS", setting)
    main, _, launched = run_start_command(monkeypatch, "--backend-port", "49011", "--frontend-port", "49012")
    assert main() == 0
    (arguments, ports, _), = launched
    assert ports == {"backend": 49011, "frontend": 49012}
    assert (arguments.backend_port, arguments.frontend_port) == (49011, 49012)


@pytest.mark.parametrize(("arguments", "refusal"), [
    (["--frontend-port", "70000", "--no-frontend"], "--frontend-port must be between 1 and 65535"),
    (["--backend-port", "5173", "--no-frontend"], "--backend-port and --frontend-port must be different"),
])
def test_the_start_command_checks_the_frontend_port_without_a_frontend(monkeypatch, capsys, arguments, refusal):
    assert_refused(monkeypatch, capsys, arguments, refusal)


@pytest.mark.allow_network
@pytest.mark.parametrize("backend_only", [False, True])
@pytest.mark.parametrize("after_code", [False, True])
def test_a_live_backend_that_releases_its_listener_cannot_be_replaced(
    fake_demo_launch, capsys, monkeypatch, backend_only, after_code,
):
    demo = fake_demo_launch
    demo.configure(backend_only=backend_only)
    checks = 0
    release_at = 3 if after_code else 2
    released = False

    def release_backend():
        nonlocal released
        demo.close_server("backend")
        assert demo.children["backend"].poll() is None
        assert_replacement_cannot_bind(demo.ports["backend"])
        released = True

    if backend_only:
        probe_ready = demo.module.probe_ready

        def probe(*args):
            nonlocal checks
            checks += 1
            if checks == release_at:
                release_backend()
            return probe_ready(*args)

        monkeypatch.setattr(demo.module, "probe_ready", probe)
    else:
        def response_headers(service, launch_id):
            nonlocal checks
            if service == "frontend":
                checks += 1
                if checks == release_at:
                    release_backend()
            return {demo.module.LAUNCH_HEADER: launch_id}

        demo.headers.side_effect = response_headers

    with pytest.raises(SystemExit, match="The backend is no longer ready"):
        demo.module.main()
    assert released
    assert_no_announcement(demo, capsys)
    assert demo.issue_code.call_count == int(after_code)
    assert_demo_cleanup(demo, backend_only=backend_only)


@pytest.mark.allow_network
@pytest.mark.parametrize("retain", [False, True])
@pytest.mark.parametrize("failed_flush", [1, 5])
def test_a_failed_announcement_flush_cleans_the_demo(fake_demo_launch, monkeypatch, retain, failed_flush):
    demo = fake_demo_launch
    demo.configure(retain=retain)

    def verify_reservations():
        for port in demo.ports.values():
            assert_replacement_cannot_bind(port)
        assert all(listener.fileno() >= 0 for listener in demo.listeners.values())

    def issue_code(*args, **kwargs):
        verify_reservations()
        return demo.issue_code.return_value

    demo.issue_code.side_effect = issue_code

    class BrokenOutput:
        flushes = 0

        def write(self, text):
            return len(text)

        def flush(self):
            self.flushes += 1
            verify_reservations()
            if self.flushes == failed_flush:
                raise BrokenPipeError("closed announcement pipe")

    with monkeypatch.context() as patch:
        patch.setattr(demo.module.sys, "stdout", BrokenOutput())
        with pytest.raises(BrokenPipeError, match="closed announcement pipe"):
            demo.module.main()
    demo.issue_code.assert_called_once()
    assert_demo_cleanup(demo, retain=retain)


def process_is_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


# The real launcher over an inert tree: setup does nothing, and disposable services serve the inherited sockets.
FAKE_LAUNCHER = (
    "import sys\n"
    "from pathlib import Path\n"
    "sys.path.insert(0, sys.argv.pop(1))\n"
    "import start_demo_workspace as demo\n"
    "demo.ROOT = Path(sys.argv.pop(1))\n"
    "demo.BACKEND = demo.ROOT / 'backend'\n"
    "demo.reexec_in_backend_environment = lambda _: None\n"
    "real_popen = demo.subprocess.Popen\n"
    "def popen(command, **kwargs):\n"
    "    if 'pass_fds' not in kwargs:\n"
    "        return real_popen(command, **kwargs)\n"
    "    launch_id = command[5] if command[0] == 'node' else command[4]\n"
    "    fd, = kwargs['pass_fds']\n"
    "    child = real_popen([sys.executable, str(demo.ROOT / 'fake_service.py'), str(fd), launch_id], **kwargs)\n"
    "    run_dir = Path(kwargs['env']['AGENT_TEAM_CREDENTIAL_SINK_DIR']).parent / 'run'\n"
    "    (run_dir / f'service-{child.pid}').touch()\n"
    "    return child\n"
    "demo.subprocess.Popen = popen\n"
)


def write_fake_demo_tree(root: Path) -> Path:
    """Write the inert tree the fake launcher runs over, and return its command line CLI directory."""
    (root / "frontend" / "node_modules").mkdir(parents=True)
    (root / "scripts").mkdir()
    (root / "scripts" / "build_agent_skills.py").touch()
    cli = root / "backend" / "app" / "cli"
    cli.mkdir(parents=True)
    (cli.parent / "__init__.py").touch()
    (cli / "upgrade.py").touch()
    (cli / "demo_workspace.py").touch()
    (root / "fake_service.py").write_text(
        "import socket, sys\n"
        "from http.server import BaseHTTPRequestHandler, HTTPServer\n"
        "class Handler(BaseHTTPRequestHandler):\n"
        "    protocol_version = 'HTTP/1.1'\n"
        "    def do_GET(self):\n"
        "        self.send_response(200)\n"
        "        self.send_header('X-WorkChord-Demo-Launch', sys.argv[2])\n"
        "        self.send_header('Content-Length', '0')\n"
        "        self.end_headers()\n"
        "    def log_message(self, *_):\n"
        "        pass\n"
        "with HTTPServer(('127.0.0.1', 0), Handler, bind_and_activate=False) as server:\n"
        "    server.socket.close()\n"
        "    server.socket = socket.socket(fileno=int(sys.argv[1]))\n"
        "    server.server_activate()\n"
        "    server.serve_forever()\n",
    )
    return cli


@pytest.mark.allow_network
@pytest.mark.skipif(os.name != "posix", reason="The demo launcher passes listener descriptors on POSIX")
@pytest.mark.parametrize("retain", [False, True])
@pytest.mark.parametrize("blocked_stage", ["seed", "issuer"])
def test_sigterm_cancels_startup_and_reaps_its_children(tmp_path, demo_http_servers, retain, blocked_stage):
    import signal
    import subprocess
    import sys
    import time
    from contextlib import ExitStack

    cli = write_fake_demo_tree(tmp_path)
    seed = cli / "demo_workspace.py"
    blocked_child = seed if blocked_stage == "seed" else cli / "local_admin_code.py"
    # Fill both pipes before signaling that the issuer has blocked.
    issuer_output = (
        "print('issuer stdout marker' * 32768, flush=True)\n"
        "print('issuer stderr marker' * 32768, file=sys.stderr, flush=True)\n"
        if blocked_stage == "issuer" else ""
    )
    blocked_child.write_text(
        "import os, signal, sys\n"
        "from pathlib import Path\n"
        "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
        f"{issuer_output}"
        "Path(f'blocked-{os.getpid()}').touch()\n"
        "while True:\n"
        "    signal.pause()\n",
    )
    module = start_command_module()
    other_launch = "other-demo"
    other_server = demo_http_servers(lambda: {module.LAUNCH_HEADER: other_launch})
    assert module.probe_ready("backend", other_server.socket, "/health/ready", other_launch)

    data_parent = tmp_path / "data"
    data_parent.mkdir()
    backend_port, frontend_port = free_port(), free_port()
    while frontend_port == backend_port:
        frontend_port = free_port()
    ports = {"backend": backend_port, "frontend": frontend_port}
    args = ["--backend-port", str(backend_port), "--frontend-port", str(frontend_port)]
    if retain:
        args.extend(["--data-dir", str(data_parent / "retained")])

    with subprocess.Popen(
        [sys.executable, "-c", FAKE_LAUNCHER + "raise SystemExit(demo.main())\n",
         str(ROOT / "scripts" / "demo"), str(tmp_path), *args],
        env={"TMPDIR": str(data_parent)}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, start_new_session=True,
    ) as process:
        try:
            deadline = time.monotonic() + 10
            while not (markers := list(data_parent.glob("*/run/blocked-*"))):
                assert process.poll() is None, f"the launcher exited before the {blocked_stage} blocked"
                assert time.monotonic() < deadline, f"the {blocked_stage} did not signal that it was blocked"
                time.sleep(0.05)
            marker, = markers
            blocked_pid = int(marker.name.removeprefix("blocked-"))
            service_pids = [int(path.name.removeprefix("service-")) for path in marker.parent.glob("service-*")]
            assert len(service_pids) == (2 if blocked_stage == "issuer" else 0)
            assert all(process_is_alive(pid) for pid in [blocked_pid, *service_pids])
            for port in ports.values():
                assert_replacement_cannot_bind(port)

            process.send_signal(signal.SIGTERM)
            output, _ = process.communicate(timeout=10)
            assert process.returncode == 0
            assert not any(process_is_alive(pid) for pid in [blocked_pid, *service_pids])
            assert "http://" not in output
            assert "Local admin code" not in output
            assert "issuer stdout marker" not in output
            assert "issuer stderr marker" not in output
            assert marker.parents[1].exists() is retain
            assert marker.is_file() is retain
            with ExitStack() as reservations:
                module.reserve_ports(ports, reservations)
            assert module.probe_ready("backend", other_server.socket, "/health/ready", other_launch)
        except BaseException:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait(timeout=5)
            raise


def marked_writes(stream: str, before_first_write: str = "") -> str:
    """Launcher code that leaves a file named ``writing`` when the launcher first writes to a standard stream."""
    descriptor = {"stdout": 1, "stderr": 2}[stream]
    return (
        "import io, os, signal\n"
        "class Marked(io.FileIO):\n"
        "    def write(self, data):\n"
        "        if not (demo.ROOT / 'writing').exists():\n"
        f"            {before_first_write or 'pass'}\n"
        "            (demo.ROOT / 'writing').touch()\n"
        "        return super().write(data)\n"
        f"sys.{stream} = io.TextIOWrapper(io.BufferedWriter(Marked({descriptor}, 'w', closefd=False)),\n"
        f"                              line_buffering={stream == 'stderr'})\n"
    )


# A second thread takes the stop signals while the main thread blocks them, so the blocked write is not interrupted:
# this is what a signal that lands just before the write does.
SIGNALS_TAKEN_ELSEWHERE = (
    "import signal, threading\n"
    "def take_signals():\n"
    "    signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGALRM})\n"
    "    threading.Event().wait()\n"
    "threading.Thread(target=take_signals, daemon=True).start()\n"
)


def full_pipe() -> tuple[int, int, bytes]:
    """A pipe that takes nothing more until it is read: both ends and the bytes that fill it, whatever its size."""
    read_end, write_end = os.pipe()
    os.set_blocking(write_end, False)
    filled = 0
    for size in (4096, 1):
        while True:
            try:
                filled += os.write(write_end, b"x" * size)
            except BlockingIOError:
                break
    os.set_blocking(write_end, True)
    return read_end, write_end, b"x" * filled


def read_to_end(descriptor: int) -> bytes:
    received = bytearray()
    while chunk := os.read(descriptor, 65536):
        received += chunk
    return bytes(received)


def wait_for(condition, process, what: str, seconds: float = 30) -> None:
    import time

    deadline = time.monotonic() + seconds
    while True:
        exited = process.poll() is not None  # read first: it may do the awaited thing and then exit
        if condition():
            return
        assert not exited, f"the launcher exited before {what}"
        assert time.monotonic() < deadline, f"timed out before {what}"
        time.sleep(0.02)


@pytest.fixture
def inert_demo(tmp_path):
    """Start the real launcher over an inert tree with chosen output descriptors and a dummy code.

    A watchdog, and the teardown, kill the process group of each launcher started here and nothing else.
    """
    import signal
    import subprocess
    import sys
    import threading
    from contextlib import ExitStack
    from types import SimpleNamespace

    if os.name != "posix":
        pytest.skip("The demo launcher passes listener descriptors on POSIX")

    def kill_group(process) -> None:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass  # nothing is left in the group

    cli = write_fake_demo_tree(tmp_path)
    (cli / "local_admin_code.py").write_text(
        "import sys\n"
        "print('SENTINEL')\n"
        "print('Valid once until 2026-01-01T00:00:00+00:00 (dummy)', file=sys.stderr)\n",
    )
    data_parent = tmp_path / "data"
    data_parent.mkdir()
    backend_port, frontend_port = free_port(), free_port()
    while frontend_port == backend_port:
        frontend_port = free_port()
    ports = {"backend": backend_port, "frontend": frontend_port}

    with ExitStack() as cleanup:
        def start(extra: str, *, stdout, stderr, retain: bool = False):
            arguments = ["--backend-port", str(backend_port), "--frontend-port", str(frontend_port)]
            if retain:
                arguments.extend(["--data-dir", str(data_parent / "retained")])
            process = subprocess.Popen(
                [sys.executable, "-c", FAKE_LAUNCHER + extra + "raise SystemExit(demo.main())\n",
                 str(ROOT / "scripts" / "demo"), str(tmp_path), *arguments],
                env={"TMPDIR": str(data_parent)}, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                start_new_session=True,
            )
            cleanup.callback(process.wait, timeout=10)
            cleanup.callback(kill_group, process)
            watchdog = threading.Timer(60, kill_group, [process])
            watchdog.daemon = True
            watchdog.start()
            cleanup.callback(watchdog.cancel)
            return process

        def service_pids() -> list[int]:
            return [int(path.name.removeprefix("service-")) for path in data_parent.glob("*/run/service-*")]

        def pipe():
            read_end, write_end, filler = full_pipe()
            cleanup.callback(os.close, read_end)
            return read_end, write_end, filler

        def assert_released(pids: list[int], *, retain: bool) -> None:
            assert not any(process_is_alive(pid) for pid in pids)
            assert [path.name for path in data_parent.iterdir()] == (["retained"] if retain else [])
            with ExitStack() as reservations:
                start_command_module().reserve_ports(ports, reservations)

        yield SimpleNamespace(
            start=start, pipe=pipe, service_pids=service_pids, assert_released=assert_released,
            writing=(tmp_path / "writing").exists, root=tmp_path,
        )


@pytest.mark.allow_network
@pytest.mark.parametrize(("stderr_shares_the_pipe", "retain", "delivery"), [
    (False, False, "once"),
    (True, False, "once"),
    (False, True, "once"),
    (False, False, "repeated"),
    (False, False, "without-interrupting-the-write"),
])
def test_a_stop_ends_the_demo_while_nothing_reads_its_output(inert_demo, stderr_shares_the_pipe, retain, delivery):
    import signal
    import subprocess
    import time

    extra = marked_writes("stdout")
    if delivery == "without-interrupting-the-write":
        block = "signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM})"
        extra = SIGNALS_TAKEN_ELSEWHERE + marked_writes("stdout", block)
    if delivery == "repeated":
        # The services ignore the request to end, so cleanup is still running when the second signal arrives.
        service = inert_demo.root / "fake_service.py"
        service.write_text("import signal\nsignal.signal(signal.SIGTERM, signal.SIG_IGN)\n" + service.read_text())
    read_end, write_end, filler = inert_demo.pipe()
    process = inert_demo.start(
        extra, stdout=write_end, stderr=write_end if stderr_shares_the_pipe else subprocess.DEVNULL, retain=retain,
    )
    os.close(write_end)
    wait_for(inert_demo.writing, process, "it wrote the announcement")
    time.sleep(0.5)
    assert process.poll() is None
    pids = inert_demo.service_pids()
    assert len(pids) == 2 and all(process_is_alive(pid) for pid in pids)

    process.send_signal(signal.SIGTERM)
    if delivery == "repeated":
        time.sleep(0.5)
        assert process.poll() is None
        process.send_signal(signal.SIGINT)
    assert process.wait(timeout=10) == 0  # the documented bound, with the reader still not reading

    # Before reading: a child left alive would hold the pipe until the watchdog ended it, and then look released.
    inert_demo.assert_released(pids, retain=retain)
    assert read_to_end(read_end) == filler  # no address, code or message was written


@pytest.mark.allow_network
@pytest.mark.parametrize("reader", ["late", "gone", "stops-as-the-write-starts"])
def test_the_announcement_still_reaches_a_reader_that_is_there_and_wanted(inert_demo, reader):
    import signal
    import subprocess
    import time

    stopping = reader == "stops-as-the-write-starts"
    extra = marked_writes("stdout", "signal.raise_signal(signal.SIGTERM)" if stopping else "")
    if stopping:
        # A later error message must still be seen: this stream takes data, so the stop leaves it alone.
        extra += "import atexit, os\natexit.register(os.write, 2, b'errors stay visible')\n"
    read_end, write_end, filler = inert_demo.pipe()
    if stopping:
        assert os.read(read_end, len(filler)) == filler  # the reader keeps up: nothing blocks
        filler = b""
    errors = inert_demo.root / "errors.log"
    with errors.open("wb") as log:
        process = inert_demo.start(extra, stdout=write_end, stderr=log)
    os.close(write_end)
    wait_for(inert_demo.writing, process, "it wrote the announcement")

    if reader == "stops-as-the-write-starts":
        assert process.wait(timeout=10) == 0
        inert_demo.assert_released(inert_demo.service_pids(), retain=False)
        assert read_to_end(read_end) == b""
        assert errors.read_bytes() == b"errors stay visible"
        return
    time.sleep(0.5)  # longer than the interval at which the blocked write is interrupted
    assert process.poll() is None
    pids = inert_demo.service_pids()
    if reader == "gone":
        replacement = os.open(os.devnull, os.O_RDONLY)
        os.dup2(replacement, read_end)  # close the pipe's reader; the fixture still owns the descriptor
        os.close(replacement)
        assert process.wait(timeout=10) != 0
        inert_demo.assert_released(pids, retain=False)
        assert b"BrokenPipeError" in errors.read_bytes()
        assert b"SENTINEL" not in errors.read_bytes()
    else:
        received = b""
        while b"Press Ctrl-C to stop and remove the demo data.\n" not in received:
            chunk = os.read(read_end, 65536)
            assert chunk, "the launcher ended before the announcement was complete"
            received += chunk
        announcement = received.removeprefix(filler).decode()
        for line in ("WorkChord demo workspace: http://", "Data directory: ", "Local admin code: SENTINEL",
                     "Demo admin key for scripts", "Press Ctrl-C"):
            assert announcement.count(line) == 1
        assert process.poll() is None
        process.send_signal(signal.SIGTERM)
        assert process.wait(timeout=10) == 0
        inert_demo.assert_released(pids, retain=False)
        assert read_to_end(read_end) == b""


@pytest.mark.allow_network
@pytest.mark.parametrize("failure", ["a-service-died", "no-code-was-issued"])
def test_a_stop_ends_the_demo_while_nothing_reads_its_errors(inert_demo, failure):
    import signal

    if failure == "no-code-was-issued":
        (inert_demo.root / "backend" / "app" / "cli" / "local_admin_code.py").write_text("raise SystemExit(3)\n")
    read_end, write_end, filler = inert_demo.pipe()
    output = inert_demo.root / "output.log"
    with output.open("wb") as log:
        process = inert_demo.start(marked_writes("stderr"), stdout=log, stderr=write_end)
    os.close(write_end)
    pids = []
    if failure == "a-service-died":
        wait_for(lambda: b"Press Ctrl-C" in output.read_bytes(), process, "the demo was ready")
        pids = inert_demo.service_pids()
        os.kill(pids[0], signal.SIGKILL)
    wait_for(inert_demo.writing, process, "it wrote the error")
    assert process.poll() is None

    process.send_signal(signal.SIGTERM)
    assert process.wait(timeout=10) == 1  # the failure happened first, so the status still reports it

    if failure == "a-service-died":  # the data of a demo that stopped on its own is kept
        data_directory, = (inert_demo.root / "data").iterdir()
        assert (data_directory / "run").is_dir()
        shutil.rmtree(data_directory)
    inert_demo.assert_released(pids, retain=False)
    assert read_to_end(read_end) == filler


@pytest.fixture
def running_demo(tmp_path):
    """The start command running for real without the frontend, with the ids of what it started."""
    import signal
    import subprocess
    import sys
    import threading
    import time

    if os.name != "posix":
        pytest.skip("The demo launcher passes listener descriptors on POSIX")
    process = subprocess.Popen(
        [sys.executable, str(ROOT / "scripts/demo/start_demo_workspace.py"), "--no-frontend",
         "--backend-port", str(free_port())],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True,
        env={**os.environ, "PYTHONUNBUFFERED": "1"},
    )

    def kill_group() -> None:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass

    # A hard limit: a demo that never prints its ready line must not hang the run on a blocked read.
    watchdog = threading.Timer(240, kill_group)
    watchdog.daemon = True
    watchdog.start()
    data_dir = None
    try:
        deadline = time.monotonic() + 180
        for line in process.stdout:
            if line.startswith("Data directory: "):
                data_dir = Path(line.split(": ", 1)[1].strip())
            if line.startswith("Press Ctrl-C"):
                break
            assert time.monotonic() < deadline, "the demo did not become ready in time"
        assert data_dir is not None and data_dir.is_dir()
        children = [int(pid) for pid in subprocess.run(
            ["pgrep", "-P", str(process.pid)], capture_output=True, text=True).stdout.split()]
        assert children, "the demo started no backend process"
        yield process, data_dir, children
    finally:
        watchdog.cancel()
        if process.poll() is None:
            kill_group()
        process.wait()
        # A failed test can leave the data behind; always remove it.
        if data_dir is not None:
            shutil.rmtree(data_dir, ignore_errors=True)


def wait_until_gone(pids: list[int], seconds: float = 15) -> None:
    import time

    deadline = time.monotonic() + seconds
    while any(process_is_alive(pid) for pid in pids) and time.monotonic() < deadline:
        time.sleep(0.2)
    assert not any(process_is_alive(pid) for pid in pids)


def test_the_running_demo_has_an_empty_owner_only_credential_folder(running_demo):
    import stat

    _, data_dir, _ = running_demo
    folder = data_dir / "credentials"
    assert stat.S_IMODE(folder.stat().st_mode) == 0o700
    assert list(folder.iterdir()) == []  # the seed delivers no key


def test_ctrl_c_stops_the_demo_workspace_with_status_zero_after_cleanup(running_demo):
    import signal

    process, data_dir, children = running_demo
    os.killpg(process.pid, signal.SIGINT)  # as the terminal does: the whole process group, children included
    assert process.wait(timeout=60) == 0
    assert not data_dir.exists()
    wait_until_gone(children)


def test_a_demo_process_that_dies_on_its_own_keeps_the_data_and_exits_with_status_one(running_demo):
    import signal

    process, data_dir, children = running_demo
    os.kill(children[0], signal.SIGKILL)
    assert process.wait(timeout=60) == 1
    assert data_dir.is_dir() and (data_dir / "workchord-demo.db").is_file()
    assert str(data_dir) in process.stdout.read()
    wait_until_gone(children)


def test_the_stop_flag_decides_the_status_of_the_monitor():
    import subprocess
    import sys

    module = start_command_module()
    module.STOP_GRACE_SECONDS = 0.2
    child = subprocess.Popen([sys.executable, "-c", "pass"])
    child.wait()
    assert module.monitor([child], module.StopRequest()) == 1
    requested = module.StopRequest()
    requested.set()
    assert module.monitor([child], requested) == 0


def test_the_start_command_reruns_in_the_backend_environment_only_when_it_must(monkeypatch):
    module = start_command_module()
    calls = []
    monkeypatch.setattr(module, "find_uv", lambda: "/tools/uv")

    def execv(path, arguments):
        calls.append((path, arguments))

    environ: dict = {}
    module.reexec_in_backend_environment(["--no-frontend"], environ, execv, dependencies_present=True)
    assert calls == [] and environ == {}

    module.reexec_in_backend_environment(["--no-frontend"], environ, execv, dependencies_present=False)
    assert environ[module.REEXEC_GUARD] == "1"
    (path, arguments), = calls
    assert path == "/tools/uv"
    assert arguments[:6] == ["/tools/uv", "run", "--project", str(ROOT / "backend"), "--frozen", "python"]
    assert arguments[-2:] == [str(ROOT / "scripts/demo/start_demo_workspace.py"), "--no-frontend"]

    module.reexec_in_backend_environment(["--no-frontend"], environ, execv, dependencies_present=False)
    assert len(calls) == 1  # the guard stops a second re-execution


def test_the_start_command_names_the_uv_command_when_uv_is_missing(monkeypatch):
    module = start_command_module()
    monkeypatch.setattr(module, "find_uv", lambda: None)
    calls = []
    with pytest.raises(SystemExit) as stop:
        module.reexec_in_backend_environment([], {}, lambda *args: calls.append(args), dependencies_present=False)
    assert calls == []
    assert "uv run --project" in str(stop.value) and "start_demo_workspace.py" in str(stop.value)


async def test_the_seed_holds_a_task_awaiting_merge_and_triage_items_that_need_details(demo_session, monkeypatch):
    from app import database
    from app.main import app

    await seed_demo_workspace(demo_session)
    task_id = await demo_session.scalar(select(Task.id).where(Task.title == demo_workspace.DELIVERY_TASK_TITLE))
    monkeypatch.setattr(database, "async_session_maker", async_sessionmaker(demo_session.bind, expire_on_commit=False))
    headers = {ADMIN_API_KEY_HEADER: DEMO_ADMIN_API_KEY}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001") as client:
        detail = await client.get(f"/api/tasks/{task_id}/detail", headers=headers)
        assert detail.status_code == 200, detail.text
        task = detail.json()["task"]
        assert task["status"] == "resolved" and not task["is_accepted"]
        approval = task["merge_approval"]
        assert (approval["state"], approval["approver_kind"], approval["stale_reasons"]) == ("pending", "agent", [])
        assert approval["pr_url"] == demo_workspace.DELIVERY_PULL_REQUEST
        assert task["merge_hold"]["reason"] == "open"
        assert approval["commit_sha"] == task["merge_hold"]["submitted_sha"] == demo_workspace.DELIVERY_SHA
        assert len(demo_workspace.DELIVERY_SHA) == 40
        from app.models.identity import Principal
        from app.models.task_merge_approval import TaskMergeApproval

        stored = await demo_session.scalar(select(TaskMergeApproval).where(TaskMergeApproval.task_id == task_id))
        principal = await demo_session.get(Principal, stored.principal_id)
        assert principal.kind == "agent" and principal.agent_actor_id == stored.actor_id
        assert task["merge_hold"]["pull_request"] == demo_workspace.DELIVERY_PULL_REQUEST

        needing = await client.get("/api/triage", params={"needs_details": "true"}, headers=headers)
        assert needing.status_code == 200, needing.text
        titles = {item["title"] for item in needing.json()}
        assert {"Guests cannot find the cancel button", "Confirmation email repeats the price twice"} <= titles
        complete = await client.get("/api/triage", params={"needs_details": "false"}, headers=headers)
        assert complete.status_code == 200, complete.text
        assert not titles & {item["title"] for item in complete.json()}


def test_the_demo_cannot_reach_a_public_github_host(monkeypatch, tmp_path):
    from urllib.parse import urlparse

    from app.utils.url_policy import normalize_provider_api_url

    monkeypatch.setenv("GITHUB_API_URL", "https://api.github.com")
    monkeypatch.setenv("GITHUB_TOKEN", "a-private-token")
    environment = start_command_module().demo_environment(tmp_path, 8001, 5173, tmp_path / "skills")
    assert environment["GITHUB_TOKEN"] == ""
    host = urlparse(environment["GITHUB_API_URL"]).hostname
    assert host.endswith(".invalid") and host != "api.github.com"
    assert normalize_provider_api_url(environment["GITHUB_API_URL"])  # the server still accepts the setting
