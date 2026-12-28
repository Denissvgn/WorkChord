# advisory Module

**Path:** `backend/tests/support/advisory.py`

## Description

A small frozen candidate and a WorkChord stand-in for the advisory commands.

The stand-in answers the few routes those commands use, in this process through
a mock transport or to other processes over a loopback port. What the real
server does with the same requests is tested on its routes.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_publish`, `iteration_publish` |
| `app.cli.iteration_advisory` | `AdvisoryHold`, `_require_notable` |
| `app.schemas.agent` | `TaskEventCreate` |
| `contextlib` | `contextmanager` |
| `copy` | `deepcopy` |
| `functools` | `partial` |
| `http.server` | `BaseHTTPRequestHandler`, `ThreadingHTTPServer` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `shutil` | `shutil` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tests.support.host_names` | `CHECKOUT`, `REVIEWS`, `STATE` |
| `threading` | `threading` |
| `urllib.parse` | `parse_qs`, `urlsplit` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_advisory.py"]
    n1["backend/app/cli/iteration_publish.py"]
    n2["backend/app/schemas/agent.py"]
    n3["backend/tests/support/advisory.py"]
    n4["backend/tests/support/host_names.py"]
    n5["backend/tests/test_iteration_advisory.py"]
    n6["backend/tests/test_iteration_advisory_server.py"]
    n0 --> n1
    n0 --> n2
    n1 --> n0
    n1 --> n2
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n4 --> n0
    n5 --> n0
    n5 --> n1
    n5 --> n3
    n6 --> n0
    n6 --> n1
    n6 --> n3
    click n0 "../modules/iteration_advisory.md"
    click n1 "../modules/iteration_publish.md"
    click n2 "../modules/schemas_agent.md"
    click n3 "../modules/advisory.md"
    click n4 "../modules/host_names.md"
    click n5 "../modules/test_iteration_advisory.md"
    click n6 "../modules/test_iteration_advisory_server.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_iteration_advisory](../modules/test_iteration_advisory.md) |
| Inbound | [test_iteration_advisory_server](../modules/test_iteration_advisory_server.md) |
| Outbound | [iteration_advisory](../modules/iteration_advisory.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [schemas_agent](../modules/schemas_agent.md) |
| Outbound | [host_names](../modules/host_names.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [WorkChord](../entities/WorkChord.md) | 89 | — | — |
| [Delivery](../entities/Delivery.md) | 153 | — | One candidate with its operator files; ``cli`` runs the command as one of the four processes. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `git` | `(root, *args)` | — | — |
| `commit` | `(root, message, files)` | — | — |
| `words` | `(length)` | — | Ordinary text. The search for credentials needs seconds for one endless word of this size. |
| `longest_observed` | `(path, text = words)` | — | The longest observed text with which this saved answer could still be noted. |
| `finding` | `(name = 'F1', **changes)` | — | — |
| `model` | `(alias = 'reviewer@high', *, tools = ('host-shell',), publisher = 'reviews')` | — | — |
| `person` | `(actor, role, profile, **changes)` | — | — |
