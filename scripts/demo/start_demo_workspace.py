#!/usr/bin/env python3
"""Start a throwaway WorkChord with seed data and a local admin code for the browser.

    .venv/bin/python scripts/demo/start_demo_workspace.py

It builds the role skill release, creates a new SQLite database in a new
directory, upgrades and seeds it (``app.cli.demo_workspace``), then runs the
backend and, when requested, the frontend dev server. Once the launched servers
are ready it issues a local admin code against the demo database
(``app.cli.local_admin_code``) and prints it with the command that issues a fresh
one. It also creates a mode-0700 ``credentials`` folder in the data directory and points
``AGENT_TEAM_CREDENTIAL_SINK_DIR`` at it, so Connect can deliver a one-time agent key
there; the seed itself stores no credential. It never reads ``backend/.env`` values for the database or the admin key:
every setting that decides what the server is, is set here. Press Ctrl-C to stop
both and remove the data. A failed start removes temporary data. If a running
demo stops on its own, the data is kept and its path is printed.
"""

import argparse
from datetime import datetime
import errno
import http.client
import importlib.util
import os
from pathlib import Path
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from typing import Optional
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "backend"
sys.path.insert(0, str(BACKEND))

from app.demo_mode import DEMO_ADMIN_API_KEY  # noqa: E402


CREDENTIALS_DIRECTORY = "credentials"
REEXEC_GUARD = "WORKCHORD_DEMO_REEXEC"
DEMO_GITHUB_API_URL = "https://github-api.demo.invalid"  # a reserved name that never resolves
# Use the same address for the bind, probe and browser even when localhost resolves to both families.
DEMO_HOST = "127.0.0.1"
LAUNCH_HEADER = "X-WorkChord-Demo-Launch"


def find_uv() -> Optional[str]:
    """The uv executable on PATH or beside this interpreter, or None."""
    found = shutil.which("uv")
    if found:
        return found
    beside = Path(sys.executable).parent / "uv"
    return str(beside) if beside.is_file() and os.access(beside, os.X_OK) else None


def backend_command(script: str, arguments: list[str]) -> list[str]:
    """The command that runs this script in the backend project's environment."""
    return ["uv", "run", "--project", str(BACKEND), "--frozen", "python", script, *arguments]


def reexec_in_backend_environment(
    arguments: list[str], environ: Optional[dict] = None, execv=os.execv, dependencies_present: Optional[bool] = None,
) -> None:
    """Run again through uv in the backend environment when the backend dependencies are missing.

    Does nothing when pydantic can be imported or the guard is set, so the script never re-executes twice.
    """
    environ = os.environ if environ is None else environ
    if dependencies_present is None:
        dependencies_present = importlib.util.find_spec("pydantic") is not None
    if dependencies_present or environ.get(REEXEC_GUARD):
        return
    command = backend_command(str(Path(__file__).resolve()), arguments)
    uv = find_uv()
    if uv is None:
        raise SystemExit(
            "The backend dependencies are not installed in this Python and uv was not found. "
            f"Install uv, then run: {shlex.join(command)}"
        )
    environ[REEXEC_GUARD] = "1"
    execv(uv, [uv, *command[1:]])


def demo_environment(data_dir: Path, backend_port: int, frontend_port: int, skills_dir: Path) -> dict:
    """The process environment of every demo command: fixed values, and nothing inherited that selects data or keys."""
    environment = {
        key: value for key, value in os.environ.items()
        if not key.startswith(("WORKCHORD_", "DATABASE_", "OIDC_", "SMTP_", "SETTINGS_", "AGENT_", "UVICORN_"))
    }
    environment.update({
        "PYTHONPATH": os.pathsep.join([str(BACKEND), str(ROOT)]),
        "DATABASE_URL": f"sqlite+aiosqlite:///{data_dir / 'workchord-demo.db'}",
        "DEPLOYMENT_ENVIRONMENT": "development",
        "WORKCHORD_DEMO_MODE": "true",
        "WORKCHORD_ADMIN_API_KEY": DEMO_ADMIN_API_KEY,
        "WORKCHORD_AUTH_MODE": "trusted_local",
        "WORKCHORD_AGENT_SKILL_ARTIFACTS_DIR": str(skills_dir),
        "AGENT_TEAM_CREDENTIAL_SINK_DIR": str(data_dir / CREDENTIALS_DIRECTORY),
        # The seed holds a placeholder pull request; GitHub catch-up must not reach a real host or send a token.
        "GITHUB_API_URL": DEMO_GITHUB_API_URL,
        "GITHUB_TOKEN": "",
        "CORS_ORIGINS": f'["http://localhost:{frontend_port}","http://{DEMO_HOST}:{frontend_port}"]',
        "VITE_API_URL": f"http://{DEMO_HOST}:{backend_port}",
    })
    return environment


# The settings a fresh-code command carries: enough to reach this demo database as this demo server.
LOCAL_ADMIN_CODE_SETTINGS = (
    "PYTHONPATH", "DATABASE_URL", "DEPLOYMENT_ENVIRONMENT", "WORKCHORD_DEMO_MODE", "WORKCHORD_ADMIN_API_KEY",
    "WORKCHORD_AUTH_MODE",
)
ADMIN_CODE_PLACE = "Settings, then Access: enter it under Admin access in the Admin code field and choose Confirm"


def local_admin_code_command(environment: dict) -> list[str]:
    """The command that issues a local admin code for this demo database, with nothing inherited from the caller's shell."""
    return ["env", "-i", *(f"{key}={environment[key]}" for key in LOCAL_ADMIN_CODE_SETTINGS),
            sys.executable, "-m", "app.cli.local_admin_code"]


def local_admin_code_shell_command(environment: dict, cwd: Path) -> str:
    """The same command as one line to copy into a terminal."""
    return f"cd {shlex.quote(str(cwd))} && {shlex.join(local_admin_code_command(environment))}"


def issue_local_admin_code(environment: dict, cwd: Path) -> tuple[str, datetime]:
    """Issue a code with the server's own command and return it with its expiry."""
    result = subprocess.run(local_admin_code_command(environment), cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit(f"Could not issue a local admin code:\n{result.stderr.strip()}")
    code = result.stdout.strip()
    # The command reports the expiry as "Valid once until <ISO time> ...".
    try:
        expires = datetime.fromisoformat(result.stderr.split("until ", 1)[1].split()[0])
    except (IndexError, ValueError):
        raise SystemExit(f"The local admin code command did not report an expiry:\n{result.stderr.strip()}") from None
    return code, expires


def admin_code_instructions(code: str, expires: datetime, browser_address: Optional[str], environment: dict,
                            cwd: Path) -> str:
    """What the start command prints about the code: the code, its expiry, where it goes and how to get another."""
    opening = f"open {browser_address}, then" if browser_address else "open the WorkChord frontend, then"
    return "\n".join([
        f"Local admin code: {code}",
        f"It works once, until {expires.astimezone().strftime('%H:%M:%S')} (five minutes).",
        f"To turn the admin view on in the browser, {opening} {ADMIN_CODE_PLACE}.",
        "Unlock admin view on any hidden admin section opens the same field.",
        "For a fresh code while the demo runs:",
        f"  {local_admin_code_shell_command(environment, cwd)}",
    ])


def credentials_directory(data_dir: Path) -> Path:
    """The folder that receives one-time agent keys: owner-only, whatever the process mask or the parent's mode."""
    path = data_dir / CREDENTIALS_DIRECTORY
    path.mkdir(mode=0o700, exist_ok=True)
    path.chmod(0o700)
    return path


def run_directory(data_dir: Path) -> Path:
    """Where backend processes run: settings read ``.env`` from the working directory, and this one has none."""
    path = data_dir / "run"
    path.mkdir(exist_ok=True)
    return path


def run(command: list[str], environment: dict, cwd: Path, **extra: object) -> None:
    subprocess.run(command, cwd=cwd, env=environment, check=True, **extra)


def check_port_available(service: str, port: int) -> None:
    """Check both loopback families before starting any setup."""
    for family, host in ((socket.AF_INET, DEMO_HOST), (socket.AF_INET6, "::1")):
        try:
            with socket.socket(family, socket.SOCK_STREAM) as connection:
                # A reusable bind can coexist with a wildcard listener on some systems.
                connection.settimeout(0.25)
                result = connection.connect_ex((host, port))
                if result == 0:
                    result = errno.EADDRINUSE
                if result != errno.ECONNREFUSED:
                    raise OSError(result, os.strerror(result))
            with socket.socket(family, socket.SOCK_STREAM) as probe:
                # Permit a restart after TCP connections from an earlier demo have closed.
                probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                if family == socket.AF_INET6:
                    probe.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
                probe.bind((host, port))
                probe.listen()
        except OSError as error:
            if family == socket.AF_INET6 and error.errno in (
                errno.EAFNOSUPPORT, errno.EPROTONOSUPPORT, errno.EADDRNOTAVAIL, errno.ENETUNREACH,
            ):
                continue  # IPv6 loopback is unavailable on this host.
            raise SystemExit(f"The {service} port {port} is unavailable on {host}: {error.strerror}.") from None


# How long a dead child waits for a stop request that may still be on its way: Ctrl-C reaches the whole process
# group, so the children can be seen dead a moment before the launcher's own signal handler has run.
STOP_GRACE_SECONDS = 2.0


class StopRequest:
    """A stop request a signal handler can make: it only assigns a flag, which is safe at any point of the main thread."""

    def __init__(self) -> None:
        self.requested = False

    def set(self) -> None:
        self.requested = True

    def is_set(self) -> bool:
        return self.requested

    def check_startup(self) -> None:
        if self.requested:
            raise KeyboardInterrupt

    def wait(self, seconds: float) -> bool:
        """Sleep in short steps (a signal ends a sleep early) until the request is made or the time is over."""
        deadline = time.monotonic() + seconds
        while not self.requested and time.monotonic() < deadline:
            time.sleep(min(0.1, max(0.0, deadline - time.monotonic())))
        return self.requested


def require_running(service: str, port: int, process: subprocess.Popen) -> None:
    if process.poll() is not None:
        raise SystemExit(f"The {service} stopped during startup on port {port}; see its output above.")


def wait_ready(service: str, port: int, path: str, process: subprocess.Popen, launch_id: str,
               stop: StopRequest, seconds: float = 60) -> None:
    """Wait for a successful response carrying the ID configured only on this child."""
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        stop.check_startup()
        require_running(service, port, process)
        # Connect directly to the advertised address. Never follow redirects or use a proxy.
        connection = http.client.HTTPConnection(DEMO_HOST, port, timeout=2)
        try:
            connection.request("GET", path)
            with connection.getresponse() as response:
                if response.status == 200:
                    stop.check_startup()
                    if response.getheader(LAUNCH_HEADER) != launch_id:
                        raise SystemExit(f"Another server answered the {service} readiness probe on port {port}.")
                    require_running(service, port, process)
                    return
        except (OSError, http.client.HTTPException):
            pass
        finally:
            connection.close()
        stop.wait(min(0.5, max(0.0, deadline - time.monotonic())))
    stop.check_startup()
    raise SystemExit(f"The {service} did not become ready on port {port} within {seconds:.0f} seconds.")


def monitor(children: list[subprocess.Popen], stop: StopRequest) -> int:
    """Wait until a stop is requested (0) or a child exits on its own (1)."""
    while not stop.is_set():
        if any(child.poll() is not None for child in children):
            return 0 if stop.wait(STOP_GRACE_SECONDS) else 1
        stop.wait(1)
    return 0


def main() -> int:
    reexec_in_backend_environment(sys.argv[1:])
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--backend-port", type=int, default=8001)
    parser.add_argument("--frontend-port", type=int, default=5173)
    parser.add_argument("--no-frontend", action="store_true", help="Run only the backend.")
    parser.add_argument("--data-dir", type=Path, help="Use this new, empty directory and keep it; default is a temporary one removed on exit.")
    args = parser.parse_args()

    ports = {"backend": args.backend_port}
    if not args.no_frontend:
        ports["frontend"] = args.frontend_port
        if args.backend_port == args.frontend_port:
            parser.error("--backend-port and --frontend-port must be different")
    for service, port in ports.items():
        if not 1 <= port <= 65535:
            parser.error(f"--{service}-port must be between 1 and 65535")
        check_port_available(service, port)

    frontend = ROOT / "frontend"
    if not args.no_frontend and not (frontend / "node_modules").is_dir():
        raise SystemExit("Run `npm ci --prefix frontend` first, or pass --no-frontend.")

    stop = StopRequest()

    def request_stop(signum: int, frame: object) -> None:
        # A flag lets startup register each child before handling the stop.
        stop.set()

    signal.signal(signal.SIGINT, request_stop)
    signal.signal(signal.SIGTERM, request_stop)
    if args.data_dir is not None:
        if args.data_dir.exists() and any(args.data_dir.iterdir()):
            raise SystemExit(f"{args.data_dir} is not empty; the demo needs a new directory.")
        args.data_dir.mkdir(parents=True, exist_ok=True)
        data_dir, remove = args.data_dir.resolve(), False
    else:
        data_dir, remove = Path(tempfile.mkdtemp(prefix="workchord-demo-")).resolve(), True
    children: dict[str, subprocess.Popen] = {}
    announced = False
    stopped = False
    try:
        stop.check_startup()
        skills_dir = data_dir / "agent-skills"
        environment = demo_environment(data_dir, args.backend_port, args.frontend_port, skills_dir)
        cwd = run_directory(data_dir)
        credentials_directory(data_dir)
        subprocess.run(
            [sys.executable, str(ROOT / "scripts/build_agent_skills.py"), "--skills-dir", str(ROOT / "agent-skills"),
             "build", "--output-dir", str(skills_dir)],
            cwd=ROOT, env=environment, check=True, stdout=subprocess.DEVNULL,
        )
        for role, flag in (("migration", "--no-repairs"), ("repair", "--repairs-only")):
            stop.check_startup()
            run([sys.executable, "-m", "app.cli.upgrade", flag],
                {**environment, "DATABASE_PROCESS_ROLE": role, "DATABASE_POOL_SIZE": "1", "DATABASE_MAX_OVERFLOW": "0"},
                cwd, stdout=subprocess.DEVNULL)
        stop.check_startup()
        run([sys.executable, "-m", "app.cli.demo_workspace", "seed"], environment, cwd, stdout=subprocess.DEVNULL)
        stop.check_startup()
        backend_id = uuid4().hex
        children["backend"] = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--host", DEMO_HOST, "--port", str(args.backend_port),
             "--workers", "1", "--log-level", "warning", "--header", f"{LAUNCH_HEADER}:{backend_id}"],
            cwd=cwd, env=environment,
        )
        wait_ready("backend", args.backend_port, "/health/ready", children["backend"], backend_id, stop)
        address = f"http://{DEMO_HOST}:{args.backend_port}"
        if not args.no_frontend:
            stop.check_startup()
            frontend_id = uuid4().hex
            children["frontend"] = subprocess.Popen(
                ["node", str(frontend / "scripts/start-demo-server.mjs"), DEMO_HOST, str(args.frontend_port),
                 LAUNCH_HEADER, frontend_id, str(data_dir / "vite-cache")],
                cwd=frontend, env=environment,
            )
            wait_ready("frontend", args.frontend_port, "/", children["frontend"], frontend_id, stop)
            address = f"http://{DEMO_HOST}:{args.frontend_port}"
        stop.check_startup()
        for service, child in children.items():
            require_running(service, ports[service], child)
        code, expires = issue_local_admin_code(environment, cwd)
        # A server can stop while the separate code command is running.
        stop.check_startup()
        for service, child in children.items():
            require_running(service, ports[service], child)
        announced = True
        print(f"\nWorkChord demo workspace: {address}", flush=True)
        print(f"Data directory: {data_dir}", flush=True)
        print(admin_code_instructions(code, expires, None if args.no_frontend else address, environment, cwd), flush=True)
        print(f"Demo admin key for scripts and API calls, not the browser (published, valid only on this demo server): "
              f"{DEMO_ADMIN_API_KEY}", flush=True)
        print("Press Ctrl-C to stop and remove the demo data." if remove else f"Data kept in {data_dir}. Press Ctrl-C to stop.",
              flush=True)
        status = monitor(list(children.values()), stop)
        stopped = status == 0
        return status
    except KeyboardInterrupt:
        stopped = True
        return 0
    except (SystemExit, subprocess.CalledProcessError):
        if not stop.is_set():
            raise
        stopped = True
        return 0
    finally:
        for child in children.values():
            if child.poll() is None:
                child.terminate()
        for child in children.values():
            try:
                child.wait(timeout=10)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
        if remove and (stopped or not announced):
            shutil.rmtree(data_dir, ignore_errors=True)
        elif remove:
            print(f"The demo stopped without being asked to. Its data is kept in {data_dir}; remove it when done.",
                  file=sys.stderr, flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
