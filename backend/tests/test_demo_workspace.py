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
from app.services.agent_team_credentials import FilesystemAgentTeamCredentialSink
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

    without_frontend = module.admin_code_instructions("ABCD2345", expires, None, environment, cwd)
    assert "open the WorkChord frontend, then Settings, then Access" in without_frontend
    assert "localhost:8001" not in without_frontend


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
    import socket

    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


@pytest.mark.allow_network
@pytest.mark.parametrize("service", ["backend", "frontend"])
@pytest.mark.parametrize("host", ["127.0.0.1", "0.0.0.0", "::1"])
def test_the_demo_checks_both_loopback_families_before_setup(monkeypatch, tmp_path, capsys, service, host):
    import errno
    import socket

    module = start_command_module()
    monkeypatch.setattr(module, "reexec_in_backend_environment", lambda _: None)
    monkeypatch.setattr(module.subprocess, "run", lambda *args, **kwargs: pytest.fail("setup started"))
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
        def start(port, response_headers, status=200):
            class Handler(BaseHTTPRequestHandler):
                def do_GET(self):
                    self.send_response(status)
                    for name, value in response_headers().items():
                        self.send_header(name, value)
                    self.end_headers()
                    self.wfile.write(b'{"status": "ready"}')

                def log_message(self, *_):
                    pass

            server = cleanup.enter_context(HTTPServer(("127.0.0.1", port), Handler))
            thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
            thread.start()
            cleanup.callback(thread.join)
            cleanup.callback(server.shutdown)
            return server.server_port

        yield start


@pytest.mark.allow_network
def test_readiness_does_not_follow_a_redirect(demo_http_servers):
    from unittest.mock import Mock

    module = start_command_module()
    headers = {module.LAUNCH_HEADER: "expected-launch"}
    target_port = demo_http_servers(0, lambda: headers)
    redirect_port = demo_http_servers(
        0, lambda: {**headers, "Location": f"http://127.0.0.1:{target_port}/health/ready"}, status=302,
    )
    process = Mock()
    process.poll.return_value = None

    with pytest.raises(SystemExit, match="The backend did not become ready"):
        module.wait_ready("backend", redirect_port, "/health/ready", process, "expected-launch",
                          module.StopRequest(), seconds=0.25)


@pytest.mark.allow_network
@pytest.mark.parametrize(("collision", "backend_only", "boundary", "retain"), [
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
def test_a_late_listener_never_publishes_the_demo(
    monkeypatch, tmp_path, capsys, demo_http_servers, collision, backend_only, boundary, retain,
):
    from datetime import datetime, timezone
    from http.client import HTTPConnection
    from unittest.mock import Mock

    module = start_command_module()
    monkeypatch.setattr(module, "reexec_in_backend_environment", lambda _: None)
    monkeypatch.setattr(module.signal, "signal", lambda *args: None)
    monkeypatch.setattr(module, "ROOT", tmp_path)
    (tmp_path / "frontend" / "node_modules").mkdir(parents=True)
    data_dir = tmp_path / "demo"
    unrelated = tmp_path / "other-demo"
    unrelated.mkdir()
    (unrelated / "keep").touch()
    backend_port, frontend_port = free_port(), free_port()
    while frontend_port == backend_port:
        frontend_port = free_port()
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
    monkeypatch.setattr(module.subprocess, "run", seed_commands)
    fake_code = "fake-demo-code"
    issue_code = Mock(return_value=(fake_code, datetime(2026, 1, 1, tzinfo=timezone.utc)))
    monkeypatch.setattr(module, "issue_local_admin_code", issue_code)
    monkeypatch.setattr(module, "monitor", Mock(side_effect=AssertionError("started monitoring a failed launch")))
    monkeypatch.setattr(module.StopRequest, "wait", Mock(side_effect=AssertionError("retried a readiness probe")))
    children = {}
    probe_counts = {}
    foreign_id = None if collision == "backend" and boundary == "startup" else "foreign-launch"
    failed_probe = {"startup": 1, "before-code": 2, "after-code": 3}[boundary]

    def launch(command, **kwargs):
        child = Mock()
        child.poll.return_value = None
        if command[0] == "node":
            service, port, launch_id = "frontend", int(command[3]), command[5]
            assert command[2] == module.DEMO_HOST
            assert kwargs["env"]["VITE_API_URL"] == f"http://{module.DEMO_HOST}:{backend_port}"
        else:
            service = "backend"
            port = int(command[command.index("--port") + 1])
            assert command[command.index("--host") + 1] == module.DEMO_HOST
            launch_id = command[command.index("--header") + 1].split(":", 1)[1]
        probe_counts[service] = 0

        def response_headers():
            probe_counts[service] += 1
            # The child still looks alive when a competing listener answers.
            replaced = service == collision and probe_counts[service] >= failed_probe
            response_id = foreign_id if replaced else launch_id
            return {module.LAUNCH_HEADER: response_id} if response_id else {}

        demo_http_servers(port, response_headers)
        children[service] = child
        return child

    monkeypatch.setattr(module.subprocess, "Popen", launch)
    with pytest.raises(SystemExit, match=f"Another server answered the {collision} readiness probe") as failure:
        module.main()
    assert "http://" not in str(failure.value)
    output = capsys.readouterr()
    assert "http://" not in output.out + output.err
    assert "Local admin code" not in output.out + output.err
    assert fake_code not in output.out + output.err
    if boundary == "after-code":
        issue_code.assert_called_once()
    else:
        issue_code.assert_not_called()
    assert seed_commands.call_count == 4
    assert set(children) == ({"backend"} if backend_only else {"backend", "frontend"})
    assert probe_counts[collision] == failed_probe
    for child in children.values():
        child.terminate.assert_called_once_with()
        child.wait.assert_called_once_with(timeout=10)
    assert data_dir.exists() is retain
    if retain:
        assert list((data_dir / "credentials").iterdir()) == []
    assert (unrelated / "keep").is_file()

    port = backend_port if collision == "backend" else frontend_port
    connection = HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        connection.request("GET", "/")
        with connection.getresponse() as response:
            assert response.status == 200 and response.getheader(module.LAUNCH_HEADER) == foreign_id
    finally:
        connection.close()


def process_is_alive(pid: int) -> bool:
    import os

    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


@pytest.fixture
def running_demo(tmp_path):
    """The start command running for real without the frontend, with the ids of what it started."""
    import os
    import shutil
    import signal
    import subprocess
    import sys
    import threading
    import time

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
    import os
    import signal

    process, data_dir, children = running_demo
    os.killpg(process.pid, signal.SIGINT)  # as the terminal does: the whole process group, children included
    assert process.wait(timeout=60) == 0
    assert not data_dir.exists()
    wait_until_gone(children)


def test_a_demo_process_that_dies_on_its_own_keeps_the_data_and_exits_with_status_one(running_demo):
    import os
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
