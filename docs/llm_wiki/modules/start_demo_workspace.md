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
one. It never reads ``backend/.env`` values for the database or the admin key:
every setting that decides what the server is, is set here. Press Ctrl-C to stop
both and remove the data.

## Imports

| Source | Symbols |
|--------|---------|
| `app.demo_mode` | `DEMO_ADMIN_API_KEY` |
| `argparse` | `argparse` |
| `datetime` | `datetime` |
| `os` | `os` |
| `pathlib` | `Path` |
| `shlex` | `shlex` |
| `shutil` | `shutil` |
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

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `demo_environment` | `(data_dir: Path, backend_port: int, frontend_port: int, skills_dir: Path) -> dict` | — | The process environment of every demo command: fixed values, and nothing inherited that selects data or keys. |
| `local_admin_code_command` | `(environment: dict) -> list[str]` | — | The command that issues a local admin code for this demo database, with nothing inherited from the caller's shell. |
| `local_admin_code_shell_command` | `(environment: dict, cwd: Path) -> str` | — | The same command as one line to copy into a terminal. |
| `issue_local_admin_code` | `(environment: dict, cwd: Path) -> tuple[str, datetime]` | — | Issue a code with the server's own command and return it with its expiry. |
| `admin_code_instructions` | `(code: str, expires: datetime, browser_address: Optional[str], environment: dict, cwd: Path) -> str` | — | What the start command prints about the code: the code, its expiry, where it goes and how to get another. |
| `run_directory` | `(data_dir: Path) -> Path` | — | Where backend processes run: settings read ``.env`` from the working directory, and this one has none. |
| `run` | `(command: list[str], environment: dict, cwd: Path, **extra: object) -> None` | — | — |
| `wait_ready` | `(url: str, process: subprocess.Popen, seconds: float = 60) -> None` | — | — |
| `main` | `() -> int` | — | — |
