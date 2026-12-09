# test_compose_settings_coverage Module

**Path:** `backend/tests/test_compose_settings_coverage.py`

## Description

Every backend setting reaches the container in each Compose combination, or is left out on purpose.

The Compose files list the backend environment by hand, so a new field in
``app.config.Settings`` is easy to forget. These tests merge each supported
combination of Compose files the way Compose does, normalise the backend
environment and compare it with the Settings fields. A setting that is not
passed must be on the allow-list below with the reason it is left out.

The self-hosted acceptance script rewrites its environment file on every run,
so a value an operator adds there survives only if the script writes it back.
The last tests check that every variable the script's services read is
written by the script or allow-listed with a reason.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `Settings` |
| `app.services.system_settings_service` | `SETTING_DEFINITIONS` |
| `copy` | `copy` |
| `dataclasses` | `dataclass` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pydantic` | `AliasChoices`, `AliasPath` |
| `pytest` | `pytest` |
| `re` | `re` |
| `shutil` | `shutil` |
| `subprocess` | `subprocess` |
| `typing` | `Any` |
| `yaml` | `yaml` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/services/system_settings_service.py"]
    n2["backend/tests/test_compose_settings_coverage.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    click n0 "../modules/config.md"
    click n1 "../modules/system_settings_service.md"
    click n2 "../modules/test_compose_settings_coverage.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [config](../modules/config.md) |
| Outbound | [system_settings_service](../modules/system_settings_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Omission](../entities/Omission.md) | 86 | — | A setting deliberately not passed to the backend in some combinations. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_load` | `(filename: str) -> dict[str, Any]` | — | — |
| `_scalar` | `(value: Any) -> str \| None` | — | — |
| `_environment` | `(definition: Any) -> dict[str, str \| None]` | — | Normalise a service's list or mapping environment to a mapping. |
| `_merged_environment` | `(filenames: tuple[str, ...], service: str) -> dict[str, str \| None]` | — | Merge one service's environment across overlays, by variable name as Compose does. |
| `_setting_names` | `() -> dict[str, frozenset[str]]` | — | Map each Settings field to the environment names that set it. |
| `_runtime_setting_names` | `() -> set[str]` | — | — |
| `test_combinations_cover_every_compose_file_that_runs_the_backend` | `() -> None` | — | — |
| `test_every_setting_is_passed_to_the_backend_or_allow_listed` | `(combination: str) -> None` | `@pytest.mark.parametrize('combination', list(COMBINATIONS))` | — |
| `test_backend_receives_no_unknown_variables` | `(combination: str) -> None` | `@pytest.mark.parametrize('combination', list(COMBINATIONS))` | — |
| `test_allow_list_entries_have_reasons_and_are_still_needed` | `() -> None` | — | — |
| `test_runtime_setting_reason_names_only_runtime_settings` | `() -> None` | — | — |
| `_acceptance_script` | `() -> str` | — | — |
| `_names_kept_by_acceptance_script` | `() -> set[str]` | — | — |
| `_services_started_by_acceptance_script` | `(services: set[str]) -> set[str]` | — | — |
| `_interpolations` | `(value: Any) -> set[str]` | — | — |
| `_variables_read_by_services` | `(filenames: tuple[str, ...], services: set[str]) -> set[str]` | — | — |
| `test_acceptance_script_keeps_every_variable_its_services_read` | `() -> None` | — | — |
| `_docker_compose` | `() -> str` | — | — |
| `_split_outside_interpolations` | `(spec: str) -> list[str]` | — | Split a short-syntax spec on the colons that are not inside a ``${...}`` expression. |
| `_long_volume` | `(spec: str) -> dict[str, Any]` | — | Write a short-syntax service volume in long syntax, keeping ``${...}`` expressions whole. |
| `_colon_inside_interpolation` | `(spec: str) -> bool` | — | — |
| `_compose_file_for_rendering` | `(filename: str, directory: Path) -> str` | — | Return a Compose file that every supported Compose version reads without interpolation. |
| `test_short_syntax_split_keeps_interpolations_whole` | `(spec: str, parts: list[str]) -> None` | `@pytest.mark.parametrize(('spec', 'parts'), [('${WORKCHORD_TLS_CERT_DIR:-./certs}:/etc/workchord/tls:ro', ['${WORKCHORD_TLS_CERT_DIR:-./certs}', '/etc/workchord/tls', 'ro']), ('${DATABASE_TLS_CERT_DIR:?Mount database TLS certificates}:/etc/workchord/database-tls:ro', ['${DATABASE_TLS_CERT_DIR:?Mount database TLS certificates}', '/etc/workchord/database-tls', 'ro']), ('${DATABASE_BACKUP_DIR:-./backups}:/backups', ['${DATABASE_BACKUP_DIR:-./backups}', '/backups']), ('${OUTER:-${INNER:-/srv/data}}:/data', ['${OUTER:-${INNER:-/srv/data}}', '/data']), ('$HOME/certs:/certs:ro', ['$HOME/certs', '/certs', 'ro']), ('./deploy/site.conf:/etc/nginx/site.conf:ro', ['./deploy/site.conf', '/etc/nginx/site.conf', 'ro']), ('${WORKCHORD_HTTP_BIND:-127.0.0.1}:${WORKCHORD_HTTP_PORT:-80}:80', ['${WORKCHORD_HTTP_BIND:-127.0.0.1}', '${WORKCHORD_HTTP_PORT:-80}', '80']), ('127.0.0.1:${POSTGRES_HOST_PORT:-5432}:5432', ['127.0.0.1', '${POSTGRES_HOST_PORT:-5432}', '5432']), ('/literal/$${NOT:SUBSTITUTED}:/t', ['/literal/$${NOT', 'SUBSTITUTED}', '/t']), ('pgdata:/var/lib/postgresql/data', ['pgdata', '/var/lib/postgresql/data'])])` | — |
| `test_short_syntax_split_rejects_an_unterminated_interpolation` | `() -> None` | — | — |
| `test_short_syntax_volume_becomes_long_syntax` | `(spec: str, volume: dict[str, Any]) -> None` | `@pytest.mark.parametrize(('spec', 'volume'), [('${WORKCHORD_TLS_CERT_DIR:-./certs}:/etc/workchord/tls:ro', {'type': 'bind', 'source': '${WORKCHORD_TLS_CERT_DIR:-./certs}', 'target': '/etc/workchord/tls', 'read_only': True, 'bind': {'create_host_path': True}}), ('${DATABASE_TLS_CERT_DIR:?Mount database TLS certificates}:/etc/workchord/database-tls:ro', {'type': 'bind', 'source': '${DATABASE_TLS_CERT_DIR:?Mount database TLS certificates}', 'target': '/etc/workchord/database-tls', 'read_only': True, 'bind': {'create_host_path': True}}), ('${DATABASE_BACKUP_DIR:-./backups}:/backups', {'type': 'bind', 'source': '${DATABASE_BACKUP_DIR:-./backups}', 'target': '/backups', 'bind': {'create_host_path': True}}), ('./certs:/etc/workchord/tls:rw,Z', {'type': 'bind', 'source': './certs', 'target': '/etc/workchord/tls', 'read_only': False, 'bind': {'create_host_path': True, 'selinux': 'Z'}}), ('pgdata:/var/lib/postgresql/data:nocopy', {'type': 'volume', 'source': 'pgdata', 'target': '/var/lib/postgresql/data', 'volume': {'nocopy': True}}), ('/var/cache', {'type': 'volume', 'target': '/var/cache'})])` | — |
| `test_short_syntax_volume_rejects_what_it_cannot_express` | `(spec: str) -> None` | `@pytest.mark.parametrize('spec', ['${A:-/a}:/b:ro:extra', '${A:-/a}::/b', '${A:-/a}:/b:delegated-ish'])` | — |
| `test_rendering_copy_changes_only_volumes_with_colons_in_interpolations` | `(combination: str, tmp_path: Path) -> None` | `@pytest.mark.parametrize('combination', list(COMBINATIONS))` | — |
| `test_production_volumes_with_interpolated_defaults_are_rewritten` | `(tmp_path: Path) -> None` | — | — |
| `test_normalised_environment_matches_the_compose_rendering` | `(combination: str, tmp_path: Path) -> None` | `@pytest.mark.parametrize('combination', list(COMBINATIONS))` | Compose's own merge must agree with the one these tests rely on. |
