# start_demo_workspace Module

**Path:** `scripts/demo/start_demo_workspace.py`

## Description

Start a throwaway WorkChord with seed data and a local admin code for the browser.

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

## Imports

| Source | Symbols |
|--------|---------|
| `app.demo_mode` | `DEMO_ADMIN_API_KEY` |
| `argparse` | `argparse` |
| `datetime` | `datetime` |
| `importlib.util` | `importlib.util` |
| `os` | `os` |
| `pathlib` | `Path` |
| `shlex` | `shlex` |
| `shutil` | `shutil` |
| `signal` | `signal` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `time` | `time` |
| `typing` | `Optional` |
| `urllib.error` | `urllib.error` |
| `urllib.request` | `urllib.request` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/demo_mode.py"]
    n1["scripts/demo/start_demo_workspace.py"]
    n1 --> n0
    click n0 "../modules/demo_mode.md"
    click n1 "../modules/start_demo_workspace.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [demo_mode](../modules/demo_mode.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [StopRequest](../entities/StopRequest.md) | 192 | — | A stop request a signal handler can make: it only assigns a flag, which is safe at any point of the main thread. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `find_uv` | `() -> Optional[str]` | — | The uv executable on PATH or beside this interpreter, or None. |
| `backend_command` | `(script: str, arguments: list[str]) -> list[str]` | — | The command that runs this script in the backend project's environment. |
| `reexec_in_backend_environment` | `(arguments: list[str], environ: Optional[dict] = None, execv = os.execv, dependencies_present: Optional[bool] = None) -> None` | — | Run again through uv in the backend environment when the backend dependencies are missing. |
| `demo_environment` | `(data_dir: Path, backend_port: int, frontend_port: int, skills_dir: Path) -> dict` | — | The process environment of every demo command: fixed values, and nothing inherited that selects data or keys. |
| `local_admin_code_command` | `(environment: dict) -> list[str]` | — | The command that issues a local admin code for this demo database, with nothing inherited from the caller's shell. |
| `local_admin_code_shell_command` | `(environment: dict, cwd: Path) -> str` | — | The same command as one line to copy into a terminal. |
| `issue_local_admin_code` | `(environment: dict, cwd: Path) -> tuple[str, datetime]` | — | Issue a code with the server's own command and return it with its expiry. |
| `admin_code_instructions` | `(code: str, expires: datetime, browser_address: Optional[str], environment: dict, cwd: Path) -> str` | — | What the start command prints about the code: the code, its expiry, where it goes and how to get another. |
| `credentials_directory` | `(data_dir: Path) -> Path` | — | The folder that receives one-time agent keys: owner-only, whatever the process mask or the parent's mode. |
| `run_directory` | `(data_dir: Path) -> Path` | — | Where backend processes run: settings read ``.env`` from the working directory, and this one has none. |
| `run` | `(command: list[str], environment: dict, cwd: Path, **extra: object) -> None` | — | — |
| `wait_ready` | `(url: str, process: subprocess.Popen, seconds: float = 60) -> None` | — | — |
| `monitor` | `(children: list[subprocess.Popen], stop: StopRequest) -> int` | — | Wait until a stop is requested (0) or a child exits on its own (1). |
| `main` | `() -> int` | — | — |
