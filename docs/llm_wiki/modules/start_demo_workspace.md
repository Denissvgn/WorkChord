# start_demo_workspace Module

**Path:** `scripts/demo/start_demo_workspace.py`

## Description

Start a throwaway WorkChord with seed data and a local admin code for the browser.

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

## Imports

| Source | Symbols |
|--------|---------|
| `app.demo_mode` | `DEMO_ADMIN_API_KEY` |
| `argparse` | `argparse` |
| `contextlib` | `ExitStack`, `contextmanager` |
| `datetime` | `datetime` |
| `errno` | `errno` |
| `http.client` | `http.client` |
| `importlib.util` | `importlib.util` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `select` | `select` |
| `shlex` | `shlex` |
| `shutil` | `shutil` |
| `signal` | `signal` |
| `socket` | `socket` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `time` | `time` |
| `typing` | `Iterator`, `Optional` |
| `uuid` | `uuid4` |
| `uvicorn` | `uvicorn` |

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
| python | 2 | 2 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [StopRequest](../entities/StopRequest.md) | 257 | — | Defer signals during resource bookkeeping and interrupt blocking startup waits. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `reserved_ports` | `(value: str) -> set[int]` | — | The ports of a comma-separated list; none when the value is blank. Anything else is a ``ValueError``. |
| `find_uv` | `() -> Optional[str]` | — | The uv executable on PATH or beside this interpreter, or None. |
| `backend_command` | `(script: str, arguments: list[str]) -> list[str]` | — | The command that runs this script in the backend project's environment. |
| `reexec_in_backend_environment` | `(arguments: list[str], environ: Optional[dict] = None, execv = os.execv, dependencies_present: Optional[bool] = None) -> None` | — | Run again through uv in the backend environment when the backend dependencies are missing. |
| `demo_environment` | `(data_dir: Path, backend_port: int, frontend_port: int, skills_dir: Path) -> dict` | — | The process environment of every demo command: fixed values, and nothing inherited that selects data or keys. |
| `local_admin_code_environment` | `(environment: dict) -> dict` | — | — |
| `local_admin_code_command` | `() -> list[str]` | — | — |
| `local_admin_code_shell_command` | `(environment: dict, cwd: Path) -> str` | — | The command to copy into a terminal, with an isolated environment. |
| `issue_local_admin_code` | `(environment: dict, cwd: Path, *, stop: Optional['StopRequest'] = None) -> tuple[str, datetime]` | — | Issue a code with the server's own command and return it with its expiry. |
| `own_frontend_instructions` | `(api_address: str, frontend_address: str, frontend_port: int) -> str` | — | What a backend-only start prints: the address above serves no pages, and how to start a frontend for it. |
| `admin_code_instructions` | `(code: str, expires: datetime, browser_address: str, environment: dict, cwd: Path) -> str` | — | What the start command prints about the code: the code, its expiry, where it goes and how to get another. |
| `credentials_directory` | `(data_dir: Path) -> Path` | — | The folder that receives one-time agent keys: owner-only, whatever the process mask or the parent's mode. |
| `run_directory` | `(data_dir: Path) -> Path` | — | Where backend processes run: settings read ``.env`` from the working directory, and this one has none. |
| `reserve_ports` | `(ports: dict[str, int], reservations: ExitStack) -> dict[str, socket.socket]` | — | Hold both loopback families and give the children the IPv4 sockets to listen on. |
| `serve_backend` | `(fd: int, launch_id: str) -> None` | — | Run Uvicorn on the socket reserved by the launcher. |
| `discard_output` | `(descriptor: int) -> None` | — | Point a standard descriptor at the null device. |
| `release_output_after_stop` | `() -> None` | — | Print nothing more after a stop, and do not let output that nobody reads hold it up. |
| `stop_children` | `(children: list[subprocess.Popen]) -> None` | — | Ask every child to stop, then kill and reap any that outlast the shared grace period. |
| `run_startup_command` | `(command: list[str], environment: dict, cwd: Path, stop: StopRequest, *, capture_output: bool = False) -> subprocess.CompletedProcess` | — | Wait for a startup child, draining both output streams when requested. |
| `run_setup` | `(command: list[str], environment: dict, cwd: Path, stop: StopRequest) -> None` | — | — |
| `require_running` | `(service: str, port: int, process: subprocess.Popen) -> None` | — | — |
| `probe_ready` | `(service: str, listener: socket.socket, path: str, launch_id: str) -> bool` | — | Probe the held socket's address and validate the child's HTTP response. |
| `wait_ready` | `(service: str, listener: socket.socket, path: str, process: subprocess.Popen, launch_id: str, stop: StopRequest, seconds: float = 60) -> None` | — | Wait for a successful response carrying the ID configured only on this child. |
| `monitor` | `(children: list[subprocess.Popen], stop: StopRequest) -> int` | — | Wait until a stop is requested (0) or a child exits on its own (1). |
| `main` | `() -> int` | — | — |
| `launch_demo` | `(args: argparse.Namespace, ports: dict[str, int], reservations: ExitStack) -> int` | — | — |
