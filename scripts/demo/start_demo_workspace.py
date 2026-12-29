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
demo stops on its own, the data is kept and its path is printed. A stop does not
wait for a reader of the output, and nothing more is written after it.
"""

import argparse
from contextlib import ExitStack, contextmanager
from datetime import datetime
import errno
import http.client
import importlib.util
import os
from pathlib import Path
import re
import select
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from typing import Iterator, Optional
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
# A setting of the machine: ports that a demo must leave free, for example those of a server that runs here. A demo
# on one of them would, while that server is down, receive the requests of the browsers, scripts and agents that
# belong to it. Empty by default.
RESERVED_PORTS_VARIABLE = "WORKCHORD_RESERVED_PORTS"


def reserved_ports(value: str) -> set[int]:
    """The ports of a comma-separated list; none when the value is blank. Anything else is a ``ValueError``."""
    if not value.strip():
        return set()
    ports = set()
    for item in value.split(","):
        item = item.strip()
        if not re.fullmatch(r"[0-9]{1,5}", item) or not 1 <= int(item) <= 65535:
            raise ValueError(item)
        ports.add(int(item))
    return ports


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
        # Demo mode refuses every read of GitHub by itself; no token or real address is handed on either.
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


def local_admin_code_environment(environment: dict) -> dict:
    return {key: environment[key] for key in LOCAL_ADMIN_CODE_SETTINGS}


def local_admin_code_command() -> list[str]:
    return [sys.executable, "-m", "app.cli.local_admin_code"]


def local_admin_code_shell_command(environment: dict, cwd: Path) -> str:
    """The command to copy into a terminal, with an isolated environment."""
    settings = [f"{key}={value}" for key, value in local_admin_code_environment(environment).items()]
    command = ["env", "-i", *settings, *local_admin_code_command()]
    return f"cd {shlex.quote(str(cwd))} && {shlex.join(command)}"


def issue_local_admin_code(environment: dict, cwd: Path, *, stop: Optional["StopRequest"] = None) -> tuple[str, datetime]:
    """Issue a code with the server's own command and return it with its expiry."""
    result = run_startup_command(
        local_admin_code_command(), local_admin_code_environment(environment), cwd, stop or StopRequest(),
        capture_output=True,
    )
    if result.returncode != 0:
        raise SystemExit(f"Could not issue a local admin code (exit status {result.returncode}).")
    code = result.stdout.strip()
    if not re.fullmatch(r"[A-Z2-9]{8}", code):
        raise SystemExit("The local admin code command did not return a valid code.")
    # The command reports the expiry as "Valid once until <ISO time> ...".
    try:
        expires = datetime.fromisoformat(result.stderr.split("until ", 1)[1].split()[0])
    except (IndexError, ValueError):
        raise SystemExit("The local admin code command did not report an expiry.") from None
    return code, expires


def own_frontend_instructions(api_address: str, frontend_address: str, frontend_port: int) -> str:
    """What a backend-only start prints: the address above serves no pages, and how to start a frontend for it."""
    command = shlex.join([
        "npm", "--prefix", str(ROOT / "frontend"), "run", "dev", "--",
        "--host", DEMO_HOST, "--port", str(frontend_port), "--strictPort",
    ])
    return "\n".join([
        "This address is the API only. Settings and Access are pages of the frontend, which you start yourself,",
        "in another terminal:",
        f"  VITE_API_URL={api_address} {command}",
        f"Then open the app at {frontend_address}. The server takes the admin view's changes from this frontend",
        "port only; for another one, start the demo again with --frontend-port.",
    ])


def admin_code_instructions(code: str, expires: datetime, browser_address: str, environment: dict,
                            cwd: Path) -> str:
    """What the start command prints about the code: the code, its expiry, where it goes and how to get another."""
    return "\n".join([
        f"Local admin code: {code}",
        f"It works once, until {expires.astimezone().strftime('%H:%M:%S')} (five minutes).",
        f"To turn the admin view on in the browser, open {browser_address}, then {ADMIN_CODE_PLACE}.",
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


def reserve_ports(ports: dict[str, int], reservations: ExitStack) -> dict[str, socket.socket]:
    """Hold both loopback families and give the children the IPv4 sockets to listen on."""
    listeners = {}
    for service, port in ports.items():
        for family, host in ((socket.AF_INET, DEMO_HOST), (socket.AF_INET6, "::1")):
            try:
                listener = reservations.enter_context(socket.socket(family, socket.SOCK_STREAM))
                # A reusable bind can coexist with a wildcard listener on some systems.
                listener.bind((host, port))
            except OSError as error:
                if family == socket.AF_INET6 and error.errno in (
                    errno.EAFNOSUPPORT, errno.EPROTONOSUPPORT, errno.EADDRNOTAVAIL, errno.ENETUNREACH,
                ):
                    continue  # IPv6 loopback is unavailable on this host.
                raise SystemExit(f"The {service} port {port} is unavailable on {host}: {error.strerror}.") from None
            if family == socket.AF_INET:
                listeners[service] = listener
    return listeners


def serve_backend(fd: int, launch_id: str) -> None:
    """Run Uvicorn on the socket reserved by the launcher."""
    import uvicorn

    with socket.socket(fileno=fd) as listener:
        listener.set_inheritable(False)
        config = uvicorn.Config("app.main:app", workers=1, log_level="warning", headers=[(LAUNCH_HEADER, launch_id)])
        uvicorn.Server(config).run(sockets=[listener])


# How long a dead child waits for a stop request that may still be on its way: Ctrl-C reaches the whole process
# group, so the children can be seen dead a moment before the launcher's own signal handler has run.
STOP_GRACE_SECONDS = 2.0
CHILD_EXIT_TIMEOUT = 2.0
# The announcement's writes are interrupted this often, so a stop whose signal did not interrupt one is still handled.
OUTPUT_CHECK_SECONDS = 0.2


class StopRequest:
    """Defer signals during resource bookkeeping and interrupt blocking startup waits."""

    def __init__(self) -> None:
        self.requested = False
        self.interruptible = False

    def set(self) -> None:
        if not self.requested:
            self.requested = True
            if self.interruptible:
                raise KeyboardInterrupt

    def is_set(self) -> bool:
        return self.requested

    def check_startup(self) -> None:
        if self.requested:
            raise KeyboardInterrupt

    @contextmanager
    def interruptible_wait(self) -> Iterator[None]:
        try:
            self.interruptible = True
            self.check_startup()
            yield
        finally:
            self.interruptible = False

    def wait(self, seconds: float) -> bool:
        """Check for a stop request between short sleeps while waiting for the deadline."""
        deadline = time.monotonic() + seconds
        while not self.requested and time.monotonic() < deadline:
            time.sleep(min(0.1, max(0.0, deadline - time.monotonic())))
        return self.requested


def discard_output(descriptor: int) -> None:
    """Point a standard descriptor at the null device."""
    null = os.open(os.devnull, os.O_WRONLY)
    try:
        os.dup2(null, descriptor)
    finally:
        os.close(null)


def release_output_after_stop() -> None:
    """Print nothing more after a stop, and do not let output that nobody reads hold it up.

    Called from a signal handler: the signal interrupts a blocked write, which is then retried on the null
    device. Standard error is left alone while it still takes data, so that cleanup errors stay visible.
    """
    # A stream that was closed at launch is None, and its number may belong to something else by now.
    if sys.__stdout__ is not None:
        discard_output(1)
    if sys.__stderr__ is not None and not select.select([], [2], [], 0)[1]:
        discard_output(2)


def stop_children(children: list[subprocess.Popen]) -> None:
    """Ask every child to stop, then kill and reap any that outlast the shared grace period."""
    for child in children:
        if child.poll() is None:
            child.terminate()
    deadline = time.monotonic() + CHILD_EXIT_TIMEOUT
    killed = []
    for child in children:
        try:
            child.wait(timeout=max(0.0, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            child.kill()
            killed.append(child)
    deadline = time.monotonic() + CHILD_EXIT_TIMEOUT
    for child in killed:
        child.wait(timeout=max(0.0, deadline - time.monotonic()))


def run_startup_command(command: list[str], environment: dict, cwd: Path, stop: StopRequest,
                        *, capture_output: bool = False) -> subprocess.CompletedProcess:
    """Wait for a startup child, draining both output streams when requested."""
    stop.check_startup()
    child = subprocess.Popen(
        command, cwd=cwd, env=environment,
        stdout=subprocess.PIPE if capture_output else subprocess.DEVNULL,
        stderr=subprocess.PIPE if capture_output else None, text=True, errors="replace",
    )
    try:
        with stop.interruptible_wait():
            stdout, stderr = child.communicate()
    finally:
        try:
            if child.poll() is None:
                stop_children([child])
        finally:
            if capture_output:
                child.stdout.close()
                child.stderr.close()
    stop.check_startup()
    return subprocess.CompletedProcess(command, child.returncode, stdout, stderr)


def run_setup(command: list[str], environment: dict, cwd: Path, stop: StopRequest) -> None:
    run_startup_command(command, environment, cwd, stop).check_returncode()


def require_running(service: str, port: int, process: subprocess.Popen) -> None:
    if process.poll() is not None:
        raise SystemExit(f"The {service} stopped during startup on port {port}; see its output above.")


def probe_ready(service: str, listener: socket.socket, path: str, launch_id: str) -> bool:
    """Probe the held socket's address and validate the child's HTTP response."""
    host, port = listener.getsockname()
    connection = http.client.HTTPConnection(host, port, timeout=2)
    try:
        connection.request("GET", path)
        with connection.getresponse() as response:
            ready = response.status == 200
            response_id = response.getheader(LAUNCH_HEADER)
            if response_id != launch_id and (ready or response_id is not None):
                raise SystemExit(f"The {service} readiness response on port {port} did not identify this demo.")
            return ready
    except (OSError, http.client.HTTPException):
        return False
    finally:
        connection.close()


def wait_ready(service: str, listener: socket.socket, path: str, process: subprocess.Popen, launch_id: str,
               stop: StopRequest, seconds: float = 60) -> None:
    """Wait for a successful response carrying the ID configured only on this child."""
    port = listener.getsockname()[1]
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        stop.check_startup()
        require_running(service, port, process)
        with stop.interruptible_wait():
            ready = probe_ready(service, listener, path, launch_id)
        if ready:
            stop.check_startup()
            require_running(service, port, process)
            return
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
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--backend-port", type=int, default=8001, help="Port of the API; default %(default)s.")
    parser.add_argument("--frontend-port", type=int, default=5173,
                        help="Port of the frontend, also of your own one with --no-frontend; default %(default)s.")
    parser.add_argument("--no-frontend", action="store_true", help="Run only the backend.")
    parser.add_argument("--data-dir", type=Path, help="Use this new, empty directory and keep it; default is a temporary one removed on exit.")
    args = parser.parse_args()

    try:
        reserved = reserved_ports(os.environ.get(RESERVED_PORTS_VARIABLE, ""))
    except ValueError as wrong:
        parser.error(f"{RESERVED_PORTS_VARIABLE} holds {str(wrong)!r}, which is not a port; give ports from 1 to "
                     "65535, separated by commas")
    # The frontend port counts without a frontend too: it is the browser origin the server allows.
    for service, port in (("backend", args.backend_port), ("frontend", args.frontend_port)):
        if not 1 <= port <= 65535:
            parser.error(f"--{service}-port must be between 1 and 65535")
        if port in reserved:
            parser.error(f"--{service}-port {port} is named in {RESERVED_PORTS_VARIABLE}, the ports to keep free on "
                         "this machine; choose another port")
    if args.backend_port == args.frontend_port:
        parser.error("--backend-port and --frontend-port must be different")
    ports = {"backend": args.backend_port}
    if not args.no_frontend:
        ports["frontend"] = args.frontend_port
    if os.name != "posix":
        parser.error("The demo launcher requires POSIX socket inheritance.")
    reexec_in_backend_environment(sys.argv[1:])

    with ExitStack() as reservations:
        return launch_demo(args, ports, reservations)


def launch_demo(args: argparse.Namespace, ports: dict[str, int], reservations: ExitStack) -> int:
    listeners = reserve_ports(ports, reservations)
    frontend = ROOT / "frontend"
    if not args.no_frontend and not (frontend / "node_modules").is_dir():
        raise SystemExit("Run `npm ci --prefix frontend` first, or pass --no-frontend.")

    readiness_paths = {"backend": "/health/ready", "frontend": "/"}
    launch_ids = {service: uuid4().hex for service in ports}
    stop = StopRequest()

    def request_stop(signum: int, frame: object) -> None:
        release_output_after_stop()
        # Startup can register each child before the stop interrupts a wait.
        stop.set()

    signal.signal(signal.SIGINT, request_stop)
    signal.signal(signal.SIGTERM, request_stop)
    # Nothing to do on the timer itself: interrupting a write lets a pending stop handler run.
    signal.signal(signal.SIGALRM, lambda signum, frame: None)
    if args.data_dir is not None:
        if args.data_dir.exists() and any(args.data_dir.iterdir()):
            raise SystemExit(f"{args.data_dir} is not empty; the demo needs a new directory.")
        args.data_dir.mkdir(parents=True, exist_ok=True)
        data_dir, remove = args.data_dir.resolve(), False
    else:
        data_dir, remove = Path(tempfile.mkdtemp(prefix="workchord-demo-")).resolve(), True
    children: dict[str, subprocess.Popen] = {}

    def require_ready_listeners() -> None:
        # Check the backend after the frontend, whose page may take time to render.
        for service in reversed(ports):
            port = ports[service]
            stop.check_startup()
            require_running(service, port, children[service])
            with stop.interruptible_wait():
                ready = probe_ready(service, listeners[service], readiness_paths[service], launch_ids[service])
            if not ready:
                raise SystemExit(f"The {service} is no longer ready on port {port}.")
        stop.check_startup()
        for service, child in children.items():
            require_running(service, ports[service], child)

    announced = False
    stopped = False
    try:
        stop.check_startup()
        skills_dir = data_dir / "agent-skills"
        environment = demo_environment(data_dir, args.backend_port, args.frontend_port, skills_dir)
        cwd = run_directory(data_dir)
        credentials_directory(data_dir)
        run_setup(
            [sys.executable, str(ROOT / "scripts/build_agent_skills.py"), "--skills-dir", str(ROOT / "agent-skills"),
             "build", "--output-dir", str(skills_dir)],
            environment, ROOT, stop,
        )
        for role, flag in (("migration", "--no-repairs"), ("repair", "--repairs-only")):
            run_setup(
                [sys.executable, "-m", "app.cli.upgrade", flag],
                {**environment, "DATABASE_PROCESS_ROLE": role, "DATABASE_POOL_SIZE": "1", "DATABASE_MAX_OVERFLOW": "0"},
                cwd, stop,
            )
        run_setup([sys.executable, "-m", "app.cli.demo_workspace", "seed"], environment, cwd, stop)
        stop.check_startup()
        backend_fd = listeners["backend"].fileno()
        children["backend"] = subprocess.Popen(
            [sys.executable, str(Path(__file__).resolve()), "--serve-backend", str(backend_fd), launch_ids["backend"]],
            cwd=cwd, env=environment, pass_fds=(backend_fd,),
        )
        wait_ready("backend", listeners["backend"], readiness_paths["backend"], children["backend"],
                   launch_ids["backend"], stop)
        address = f"http://{DEMO_HOST}:{args.backend_port}"
        if not args.no_frontend:
            stop.check_startup()
            frontend_fd = listeners["frontend"].fileno()
            children["frontend"] = subprocess.Popen(
                ["node", str(frontend / "scripts/start-demo-server.mjs"), DEMO_HOST, str(args.frontend_port),
                 LAUNCH_HEADER, launch_ids["frontend"], str(data_dir / "vite-cache"), str(frontend_fd)],
                cwd=frontend, env=environment, pass_fds=(frontend_fd,),
            )
            wait_ready("frontend", listeners["frontend"], readiness_paths["frontend"], children["frontend"],
                       launch_ids["frontend"], stop)
            address = f"http://{DEMO_HOST}:{args.frontend_port}"
        require_ready_listeners()
        code, expires = issue_local_admin_code(environment, cwd, stop=stop)
        require_ready_listeners()
        browser_address = address
        if args.no_frontend:
            browser_address = f"http://{DEMO_HOST}:{args.frontend_port}"
        instructions = admin_code_instructions(code, expires, browser_address, environment, cwd)
        stop.check_startup()
        signal.setitimer(signal.ITIMER_REAL, OUTPUT_CHECK_SECONDS, OUTPUT_CHECK_SECONDS)
        try:
            print(f"\nWorkChord demo {'API' if args.no_frontend else 'workspace'}: {address}", flush=True)
            if args.no_frontend:
                print(own_frontend_instructions(address, browser_address, args.frontend_port), flush=True)
            print(f"Data directory: {data_dir}", flush=True)
            print(instructions, flush=True)
            print(f"Demo admin key for scripts and API calls, not the browser (published, valid only on this demo "
                  f"server): {DEMO_ADMIN_API_KEY}", flush=True)
            print("Press Ctrl-C to stop and remove the demo data." if remove
                  else f"Data kept in {data_dir}. Press Ctrl-C to stop.", flush=True)
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
        # A failed flush leaves startup incomplete and the default data directory disposable.
        announced = True
        reservations.close()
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
        try:
            stop_children(list(children.values()))
        finally:
            if remove and (stopped or not announced):
                shutil.rmtree(data_dir, ignore_errors=True)
            elif remove:
                print(f"The demo stopped without being asked to. Its data is kept in {data_dir}; remove it when done.",
                      file=sys.stderr, flush=True)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--serve-backend":
        serve_backend(int(sys.argv[2]), sys.argv[3])
    else:
        raise SystemExit(main())
