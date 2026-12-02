# test_iteration_profiles Module

**Path:** `backend/tests/test_iteration_profiles.py`

## Description

_Auto-generated from `backend/tests/test_iteration_profiles.py`._

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli.iteration_profiles` | `doctor`, `load_profiles`, `_get_json`, `_service_origin`, `ProfileError` |
| `app.cli.iteration_publish` | `main` |
| `asyncio` | `asyncio` |
| `fastapi` | `FastAPI`, `Request` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_profiles.py"]
    n1["backend/app/cli/iteration_publish.py"]
    n2["backend/tests/test_iteration_profiles.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    click n0 "../modules/iteration_profiles.md"
    click n1 "../modules/iteration_publish.md"
    click n2 "../modules/test_iteration_profiles.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_profiles](../modules/iteration_profiles.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_Server](../entities/test_iteration_profiles_Server.md) | 58 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_git` | `(path: Path, *args: str) -> str` | — | — |
| `_repo` | `(path: Path, default: str) -> None` | — | — |
| `_caps` | `(role: str, actor_id: int, profile_id: int, scope: str, key: str, alias: str, mode: str = 'shadow') -> dict` | — | — |
| `_profiles` | `(tmp_path: Path, root: Path, server: _Server) -> tuple[dict, Path, Path]` | — | — |
| `test_portable_two_checkouts_remote_default_and_no_wiki_hook` | `(tmp_path: Path)` | — | — |
| `test_in_process_workchord_111_shape_and_bounded_mock_model_adapter` | `(tmp_path: Path, monkeypatch, capsys)` | — | — |
| `test_wrong_live_actor_mode_and_model_alias_are_blocked_without_secret_leaks` | `(tmp_path: Path, monkeypatch)` | — | — |
| `test_probe_rejects_echo_ready_even_with_live_configured_bindings` | `(tmp_path: Path, monkeypatch)` | — | — |
| `test_requested_plan_requires_separate_pm_write_principal_and_external_stage_is_held` | `(tmp_path: Path, monkeypatch)` | — | — |
| `test_missing_pm_write_principal_cannot_plan_despite_worker_assignment_read` | `(tmp_path: Path, monkeypatch)` | — | — |
| `test_assigned_role_contract_missing_features_holds_requested_stages` | `(tmp_path: Path, monkeypatch)` | — | — |
| `test_normal_doctor_cli_blocks_malformed_capability_records_safely` | `(tmp_path: Path, monkeypatch, capsys, role: str, mutation)` | `@pytest.mark.parametrize('role,mutation', [('reviewer', lambda record: record.update(actor=None)), ('reviewer', lambda record: record.update(actor='invalid')), ('worker', lambda record: record.update(actor=None)), ('worker', lambda record: record.update(features=['valid', None])), ('worker', lambda record: record.update(scopes='invalid'))])` | — |
| `test_planning_principal_contract_features_and_profile_are_required` | `(tmp_path: Path, monkeypatch)` | — | — |
| `test_normal_doctor_cli_blocks_malformed_planning_actor` | `(tmp_path: Path, monkeypatch, capsys, actor_value)` | `@pytest.mark.parametrize('actor_value', [None, 'invalid', {'role': 'pm', 'scopes': 'invalid'}])` | — |
| `test_normal_doctor_cli_accepts_healthy_planning_capabilities` | `(tmp_path: Path, monkeypatch, capsys)` | — | — |
| `test_primary_iteration_command_routes_doctor_and_keeps_pm_null_diagnostic` | `(tmp_path: Path, monkeypatch, capsys)` | — | — |
| `test_installed_iteration_entrypoint_exposes_doctor` | `(tmp_path: Path)` | — | — |
| `test_unconfigured_profile_reports_each_owner_and_missing_evidence_root` | `(tmp_path: Path)` | — | — |
| `test_origin_policy_allows_approved_loopback_and_remote_tls_only` | `()` | — | — |
| `test_role_origin_override_cannot_receive_role_secret_on_another_origin` | `(tmp_path: Path, monkeypatch)` | — | — |
| `test_pm_roster_failure_never_qualifies_reviewer` | `(tmp_path: Path, monkeypatch)` | — | — |
| `test_skipped_pm_roster_reads_never_qualify_reviewer` | `(tmp_path: Path, monkeypatch)` | — | — |
| `test_stage_authorization_intersects_profiles_and_never_grants_external_stages` | `(tmp_path: Path)` | — | — |
| `test_effective_routing_modes_report_preview_and_dispatch_limits` | `(tmp_path: Path, monkeypatch)` | — | — |
