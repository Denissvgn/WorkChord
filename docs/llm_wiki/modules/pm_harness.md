# pm_harness Module

**Path:** `scripts/api_keys/pm_harness.py`

## Description

Enroll one PM installation and prepare a private REST or MCP session key.

## Imports

| Source | Symbols |
|--------|---------|
| `argparse` | `argparse` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `secrets` | `secrets` |
| `stat` | `stat` |
| `tempfile` | `tempfile` |
| `urllib.error` | `HTTPError`, `URLError` |
| `urllib.parse` | `urlsplit` |
| `urllib.request` | `HTTPRedirectHandler`, `Request`, `build_opener` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [NoRedirect](../entities/pm_harness_NoRedirect.md) | 17 | `HTTPRedirectHandler` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `private_read` | `(path)` | — | — |
| `private_write` | `(path, data)` | — | — |
| `request` | `(server, path, key, payload = None)` | — | — |
| `installation_path` | `(identifier)` | — | — |
| `enroll` | `(args)` | — | — |
| `activate` | `(args, connection)` | — | — |
| `main` | `()` | — | — |
