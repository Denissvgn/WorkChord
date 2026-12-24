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
    n0["backend/app/cli/iteration_coordinator.py"]
    n1["backend/app/cli/iteration_dispatch.py"]
    n2["backend/app/cli/iteration_hooks.py"]
    n3["backend/app/cli/iteration_limits.py"]
    n4["backend/app/cli/iteration_profiles.py"]
    n5["backend/app/cli/iteration_publish.py"]
    n6["backend/app/cli/iteration_throttle.py"]
    n7["backend/app/cli/iteration_watch.py"]
    n8["backend/app/cli/subscription_sources.py"]
    n9["backend/tests/test_iteration_coordinator.py"]
    n10["backend/tests/test_iteration_profiles.py"]
    n11["backend/tests/test_iteration_watch.py"]
    n0 --> n4
    n1 --> n4
    n1 --> n5
    n2 --> n4
    n3 --> n4
    n3 --> n5
    n3 --> n8
    n4 --> n2
    n4 --> n6
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n6 --> n4
    n7 --> n4
    n7 --> n6
    n8 --> n3
    n8 --> n4
    n8 --> n5
    n9 --> n0
    n9 --> n4
    n9 --> n5
    n10 --> n4
    n10 --> n5
    n11 --> n4
    n11 --> n5
    n11 --> n6
    n11 --> n7
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/iteration_dispatch.md"
    click n2 "../modules/iteration_hooks.md"
    click n3 "../modules/iteration_limits.md"
    click n4 "../modules/iteration_profiles.md"
    click n5 "../modules/iteration_publish.md"
    click n6 "../modules/iteration_throttle.md"
    click n7 "../modules/iteration_watch.md"
    click n8 "../modules/subscription_sources.md"
    click n9 "../modules/test_iteration_coordinator.md"
    click n10 "../modules/test_iteration_profiles.md"
    click n11 "../modules/test_iteration_watch.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Inbound | [iteration_dispatch](../modules/iteration_dispatch.md) |
| Inbound | [iteration_hooks](../modules/iteration_hooks.md) |
| Inbound | [iteration_limits](../modules/iteration_limits.md) |
| Inbound | [iteration_publish](../modules/iteration_publish.md) |
| Inbound | [iteration_throttle](../modules/iteration_throttle.md) |
| Inbound | [iteration_watch](../modules/iteration_watch.md) |
| Inbound | [subscription_sources](../modules/subscription_sources.md) |
| Inbound | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) |
| Inbound | [test_iteration_profiles](../modules/test_iteration_profiles.md) |
| Inbound | [test_iteration_watch](../modules/test_iteration_watch.md) |
| Outbound | [iteration_hooks](../modules/iteration_hooks.md) |
| Outbound | [iteration_throttle](../modules/iteration_throttle.md) |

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
