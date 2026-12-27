# iteration_profiles Module

**Path:** `backend/app/cli/iteration_profiles.py`

## Description

Discover portable repository, host, and authenticated WorkChord profiles.

All WorkChord requests made here are bounded GETs. Model checks invoke the
configured runtime adapter and require structured, alias-bound output.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli.iteration_hooks` | `Hold`, `hook_dependencies` |
| `app.cli.iteration_throttle` | `ReadThrottle`, `retry_deadline` |
| `argparse` | `argparse` |
| `ipaddress` | `ipaddress` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `shutil` | `shutil` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `time` | `time` |
| `tomllib` | `tomllib` |
| `typing` | `Any` |
| `urllib.error` | `HTTPError`, `URLError` |
| `urllib.parse` | `urlsplit` |
| `urllib.request` | `HTTPRedirectHandler`, `Request`, `build_opener` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/cli/iteration_profiles.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/iteration_profiles.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (15) |
| Outbound | `backend` (2) |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ProfileError](../entities/ProfileError.md) | 26 | `ValueError` | — |
| [_IterationProfileRedirectHandler](../entities/IterationProfileRedirectHandler.md) | 49 | `HTTPRedirectHandler` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_read` | `(path: Path) -> dict[str, Any]` | — | — |
| `_path` | `(value: str \| None, base: Path) -> Path \| None` | — | — |
| `load_profiles` | `(repository: Path, instance_file: Path \| None, host_file: Path \| None) -> dict[str, Any]` | — | — |
| `_git` | `(root: Path, *args: str) -> str` | — | — |
| `_check` | `(name: str, owner: str, ok: bool, reason: str, report: list[dict[str, str]]) -> None` | — | — |
| `_diagnostic` | `(name: str, owner: str, status: str, reason: str, report: list[dict[str, str]]) -> None` | — | — |
| `_safe_origin` | `(value: Any) -> bool` | — | — |
| `_service_origin` | `(value: Any) -> bool` | — | — |
| `_same_service_origin` | `(left: Any, right: Any) -> bool` | — | — |
| `_get_json` | `(origin: str, path: str, key: str, *, timeout: float = 8, header: str = 'X-Agent-API-Key') -> dict[str, Any] \| list[Any]` | — | — |
| `_binding` | `(actor: dict[str, Any] \| None, key: str, alias: str) -> bool` | — | — |
| `_capability_object` | `(value: Any) -> dict[str, Any] \| None` | — | Return only capability payloads with the typed shapes consumed below. |
| `doctor` | `(profiles: dict[str, Any], *, probe_models: bool = False, http_get = _get_json, run = subprocess.run) -> dict[str, Any]` | — | — |
| `build_parser` | `() -> argparse.ArgumentParser` | — | — |
| `add_doctor_arguments` | `(parser: argparse.ArgumentParser) -> None` | — | Add the shared doctor options to each supported command surface. |
| `main` | `(argv: list[str] \| None = None, *, http_get = _get_json, run = subprocess.run) -> int` | — | — |
