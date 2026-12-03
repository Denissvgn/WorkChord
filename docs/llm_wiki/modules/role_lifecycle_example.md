# role_lifecycle_example Module

**Path:** `examples/integrations/role-lifecycle/role_lifecycle_example.py`

## Description

Show which runner lifecycle operations a role may use on one WorkChord server.

An example to adapt, not part of the product. It only reads: it never writes to
WorkChord. It applies the shared runner lifecycle contract in
config/runner-lifecycle.json to what the server advertises, and prints one JSON
document with a status and a state for every operation of the role.

    status       meaning
    ready        every operation the role must have is available; fallbacks are listed
    rejected     the server answered but the role cannot proceed (another role, a
                 disabled actor, another API contract, a missing scope or feature)
    unavailable  the capability response could not be read

Run it from a checkout, offline, with saved responses:

    python3 role_lifecycle_example.py --role verifier --capabilities caps.json

or against a server, with the role's key in AGENT_API_KEY:

    AGENT_API_KEY=... python3 role_lifecycle_example.py --role worker         --base-url https://workchord.example.com

Exit status: 0 for ready, 2 for rejected, 3 for unavailable.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `argparse` | `argparse` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `sys` | `sys` |
| `typing` | `Any` |
| `urllib.error` | `urllib.error` |
| `urllib.request` | `urllib.request` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `load_contract` | `(path: Path = CONTRACT_PATH) -> dict[str, Any]` | — | — |
| `plan` | `(role: str, capabilities: Any, server_features: Any, contract: dict[str, Any]) -> dict[str, Any]` | — | Return the lifecycle plan for one role from the two advertisements. |
| `_get` | `(url: str, key: str \| None) -> Any` | — | — |
| `read_advertisements` | `(base_url: str, key: str) -> tuple[Any, Any]` | — | — |
| `main` | `(argv: list[str] \| None = None) -> int` | — | — |
