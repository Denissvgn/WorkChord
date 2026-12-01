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
| `argparse` | `argparse` |
| `ipaddress` | `ipaddress` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `shutil` | `shutil` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tomllib` | `tomllib` |
| `typing` | `Any` |
| `urllib.error` | `HTTPError`, `URLError` |
| `urllib.parse` | `urlsplit` |
| `urllib.request` | `HTTPRedirectHandler`, `Request`, `build_opener` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_dispatch.py"]
    n1["backend/app/cli/iteration_hooks.py"]
    n2["backend/app/cli/iteration_profiles.py"]
    n3["backend/app/cli/iteration_publish.py"]
    n4["backend/app/cli/iteration_watch.py"]
    n5["backend/tests/test_iteration_profiles.py"]
    n6["backend/tests/test_iteration_watch.py"]
    n0 --> n2
    n0 --> n3
    n1 --> n2
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n4 --> n2
    n5 --> n2
    n5 --> n3
    n6 --> n2
    n6 --> n3
    n6 --> n4
    click n0 "../modules/iteration_dispatch.md"
    click n1 "../modules/iteration_hooks.md"
    click n2 "../modules/iteration_profiles.md"
    click n3 "../modules/iteration_publish.md"
    click n4 "../modules/iteration_watch.md"
    click n5 "../modules/test_iteration_profiles.md"
    click n6 "../modules/test_iteration_watch.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_dispatch](../modules/iteration_dispatch.md) |
| Inbound | [iteration_hooks](../modules/iteration_hooks.md) |
| Inbound | [iteration_publish](../modules/iteration_publish.md) |
| Inbound | [iteration_watch](../modules/iteration_watch.md) |
| Inbound | [test_iteration_profiles](../modules/test_iteration_profiles.md) |
| Inbound | [test_iteration_watch](../modules/test_iteration_watch.md) |
| Outbound | [iteration_hooks](../modules/iteration_hooks.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ProfileError](../entities/ProfileError.md) | 25 | `ValueError` | — |
| [_IterationProfileRedirectHandler](../entities/IterationProfileRedirectHandler.md) | 48 | `HTTPRedirectHandler` | — |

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
