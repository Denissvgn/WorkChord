#!/usr/bin/env python3
"""Start a throwaway WorkChord with seed data and the published demo admin key.

    .venv/bin/python scripts/demo/start_demo_workspace.py

It builds the role skill release, creates a new SQLite database in a new
directory, upgrades and seeds it (``app.cli.demo_workspace``), then runs the
backend and, when ``frontend/node_modules`` exists, the frontend dev server. It
never reads ``backend/.env`` values for the database or the admin key: every
setting that decides what the server is, is set here. Press Ctrl-C to stop both
and remove the data.
"""

import argparse
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "backend"
sys.path.insert(0, str(BACKEND))

from app.demo_mode import DEMO_ADMIN_API_KEY  # noqa: E402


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
        "CORS_ORIGINS": f'["http://localhost:{frontend_port}","http://127.0.0.1:{frontend_port}"]',
        "VITE_API_URL": f"http://localhost:{backend_port}",
    })
    return environment


def mint_admin_code_command(data_dir: Path, environment: dict) -> str:
    """A shell line that mints a one-time admin code for this demo's database, from its run directory."""
    settings = {
        "PYTHONPATH": environment["PYTHONPATH"],
        "DATABASE_URL": environment["DATABASE_URL"],
        "DEPLOYMENT_ENVIRONMENT": environment["DEPLOYMENT_ENVIRONMENT"],
        "WORKCHORD_AUTH_MODE": "trusted_local",
        "WORKCHORD_DEMO_MODE": "true",
        "WORKCHORD_ADMIN_API_KEY": environment["WORKCHORD_ADMIN_API_KEY"],
    }
    assignments = " ".join(f"{name}={shlex.quote(value)}" for name, value in settings.items())
    return f"cd {shlex.quote(str(run_directory(data_dir)))} && {assignments} {shlex.quote(sys.executable)} -m app.cli.local_admin_code"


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


def main() -> int:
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
    children: list[subprocess.Popen] = []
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
        print(f"\nWorkChord demo workspace: {address}", flush=True)
        print(f"Admin key for scripts (published, valid only on this demo server): {DEMO_ADMIN_API_KEY}", flush=True)
        print(f"Data directory: {data_dir}", flush=True)
        print("To unlock the admin view in the browser, run this in a second terminal and enter the code it prints:", flush=True)
        print(f"  {mint_admin_code_command(data_dir, environment)}", flush=True)
        print("Press Ctrl-C to stop and remove the demo data." if remove else f"Data kept in {data_dir}. Press Ctrl-C to stop.")
        while all(child.poll() is None for child in children):
            time.sleep(1)
        return 1
    except KeyboardInterrupt:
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
        if remove:
            shutil.rmtree(data_dir, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
