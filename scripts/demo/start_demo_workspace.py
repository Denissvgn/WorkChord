#!/usr/bin/env python3
"""Start a throwaway WorkChord with seed data and a local admin code for the browser.

    .venv/bin/python scripts/demo/start_demo_workspace.py

It builds the role skill release, creates a new SQLite database in a new
directory, upgrades and seeds it (``app.cli.demo_workspace``), then runs the
backend and, when ``frontend/node_modules`` exists, the frontend dev server. Once
the backend is ready it issues a local admin code against the demo database
(``app.cli.local_admin_code``) and prints it with the command that issues a fresh
one. It also creates a mode-0700 ``credentials`` folder in the data directory and points
``AGENT_TEAM_CREDENTIAL_SINK_DIR`` at it, so Connect can deliver a one-time agent key
there; the seed itself stores no credential. It never reads ``backend/.env`` values for the database or the admin key:
every setting that decides what the server is, is set here. Press Ctrl-C to stop
both and remove the data. If the backend or frontend stops on its own, the data is
kept and its path is printed.
"""

import argparse
from datetime import datetime
import importlib.util
import os
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from typing import Optional
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "backend"
sys.path.insert(0, str(BACKEND))

from app.demo_mode import DEMO_ADMIN_API_KEY  # noqa: E402


CREDENTIALS_DIRECTORY = "credentials"
REEXEC_GUARD = "WORKCHORD_DEMO_REEXEC"
DEMO_GITHUB_API_URL = "https://github-api.demo.invalid"  # a reserved name that never resolves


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
        if not key.startswith(("WORKCHORD_", "DATABASE_", "OIDC_", "SMTP_", "SETTINGS_", "AGENT_"))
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
        "CORS_ORIGINS": f'["http://localhost:{frontend_port}","http://127.0.0.1:{frontend_port}"]',
        "VITE_API_URL": f"http://localhost:{backend_port}",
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


def wait_ready(url: str, process: subprocess.Popen, seconds: float = 60) -> None:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise SystemExit("The backend stopped before it became ready; see its output above.")
        try:
            with urllib.request.urlopen(url, timeout=2):
                return
        except (urllib.error.URLError, OSError):
            time.sleep(0.5)
    raise SystemExit(f"The backend did not become ready at {url} within {seconds:.0f} seconds.")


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

    def wait(self, seconds: float) -> bool:
        """Sleep in short steps (a signal ends a sleep early) until the request is made or the time is over."""
        deadline = time.monotonic() + seconds
        while not self.requested and time.monotonic() < deadline:
            time.sleep(min(0.1, max(0.0, deadline - time.monotonic())))
        return self.requested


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

    if args.data_dir is not None:
        if args.data_dir.exists() and any(args.data_dir.iterdir()):
            raise SystemExit(f"{args.data_dir} is not empty; the demo needs a new directory.")
        args.data_dir.mkdir(parents=True, exist_ok=True)
        data_dir, remove = args.data_dir.resolve(), False
    else:
        data_dir, remove = Path(tempfile.mkdtemp(prefix="workchord-demo-")), True
    skills_dir = data_dir / "agent-skills"
    environment = demo_environment(data_dir, args.backend_port, args.frontend_port, skills_dir)
    cwd = run_directory(data_dir)
    credentials_directory(data_dir)
    children: list[subprocess.Popen] = []
    stop = StopRequest()
    monitoring = False
    stopped = False  # the data is removed only after a stop that was asked for

    def request_stop(signum: int, frame: object) -> None:
        stop.set()
        if not monitoring:  # while starting up, abandon the start; the cleanup below still runs
            raise KeyboardInterrupt

    signal.signal(signal.SIGINT, request_stop)
    signal.signal(signal.SIGTERM, request_stop)
    try:
        subprocess.run(
            [sys.executable, str(ROOT / "scripts/build_agent_skills.py"), "--skills-dir", str(ROOT / "agent-skills"),
             "build", "--output-dir", str(skills_dir)],
            cwd=ROOT, env=environment, check=True, stdout=subprocess.DEVNULL,
        )
        for role, flag in (("migration", "--no-repairs"), ("repair", "--repairs-only")):
            run([sys.executable, "-m", "app.cli.upgrade", flag],
                {**environment, "DATABASE_PROCESS_ROLE": role, "DATABASE_POOL_SIZE": "1", "DATABASE_MAX_OVERFLOW": "0"},
                cwd, stdout=subprocess.DEVNULL)
        run([sys.executable, "-m", "app.cli.demo_workspace", "seed"], environment, cwd, stdout=subprocess.DEVNULL)
        backend = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(args.backend_port)],
            cwd=cwd, env=environment,
        )
        children.append(backend)
        wait_ready(f"http://localhost:{args.backend_port}/health/ready", backend)
        address = f"http://localhost:{args.backend_port}"
        if not args.no_frontend:
            frontend = ROOT / "frontend"
            if not (frontend / "node_modules").is_dir():
                raise SystemExit("Run `npm ci --prefix frontend` first, or pass --no-frontend.")
            children.append(subprocess.Popen(
                ["npm", "run", "dev", "--", "--host", "localhost", "--port", str(args.frontend_port), "--strictPort"],
                cwd=frontend, env=environment,
            ))
            address = f"http://localhost:{args.frontend_port}"
        code, expires = issue_local_admin_code(environment, cwd)
        print(f"\nWorkChord demo workspace: {address}", flush=True)
        print(f"Data directory: {data_dir}", flush=True)
        print(admin_code_instructions(code, expires, None if args.no_frontend else address, environment, cwd), flush=True)
        print(f"Demo admin key for scripts and API calls, not the browser (published, valid only on this demo server): "
              f"{DEMO_ADMIN_API_KEY}", flush=True)
        print("Press Ctrl-C to stop and remove the demo data." if remove else f"Data kept in {data_dir}. Press Ctrl-C to stop.",
              flush=True)
        monitoring = True
        status = monitor(children, stop)
        stopped = status == 0
        return status
    except KeyboardInterrupt:
        stopped = True
        return 0
    finally:
        for child in children:
            if child.poll() is None:
                child.terminate()
        for child in children:
            try:
                child.wait(timeout=10)
            except subprocess.TimeoutExpired:
                child.kill()
        if remove and stopped:
            shutil.rmtree(data_dir, ignore_errors=True)
        elif remove:
            print(f"The demo stopped without being asked to. Its data is kept in {data_dir}; remove it when done.",
                  file=sys.stderr, flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
