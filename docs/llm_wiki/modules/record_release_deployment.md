# record_release_deployment Module

**Path:** `scripts/server/record_release_deployment.py`

## Description

Record a verified self-hosted deployment on its WorkChord release.

Reads an accepted self-hosted acceptance receipt, checks its digest, and sends
only an allow-list of safe facts to the release's deployment history: the
environment name, the source revision, the deployed time, the downtime, an
opaque recovery-point reference, the acceptance decision and the receipt
digest. The receipt itself, file paths and credentials are never sent. The
agent key is read from WORKCHORD_DEPLOYMENT_RECORD_API_KEY, never from argv.

The deployment's identity is its environment, revision and deployed time, so
running this again with the same arguments records nothing new.

## Imports

| Source | Symbols |
|--------|---------|
| `argparse` | `argparse` |
| `datetime` | `datetime`, `timezone` |
| `hashlib` | `sha256` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `sys` | `sys` |
| `urllib.error` | `urllib.error` |
| `urllib.parse` | `urllib.parse` |
| `urllib.request` | `urllib.request` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["scripts/server/record_release_deployment.py"]
    n1["scripts/server/write_deployment_record.py"]
    n1 --> n0
    click n0 "../modules/record_release_deployment.md"
    click n1 "../modules/write_deployment_record.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [write_deployment_record](../modules/write_deployment_record.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [RecordRefused](../entities/RecordRefused.md) | 45 | `Exception` | The deployment cannot be recorded safely; nothing was sent. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `receipt_digest` | `(receipt)` | — | Recompute the digest the acceptance run sealed into its receipt. |
| `recovery_point` | `(value)` | — | — |
| `deployed_time` | `(value)` | — | — |
| `build_payload` | `(receipt, *, environment, deployed_at, downtime_seconds = None, recovery_point_reference = None, expected_source_revision = None)` | — | Return the allow-listed facts of one accepted deployment. |
| `post` | `(api_url, project_id, release_id, payload, api_key, timeout = 30)` | — | Send the payload; return the HTTP status and the recorded event. |
| `parser` | `()` | — | — |
| `preflight` | `(args)` | — | Refuse unsafe settings before anything is deployed. |
| `main` | `(argv = None)` | — | — |
