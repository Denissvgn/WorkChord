# test_agent_team_catalog Module

**Path:** `backend/tests/test_agent_team_catalog.py`

## Description

Team setup shares deployed bundle identities and integrity failures.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `get_settings` |
| `app.database` | `get_db` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentModelCatalogEntry` |
| `app.schemas.agent_skill_bundle` | `SkillBundleCatalogResponse` |
| `app.schemas.agent_team_setup` | `AgentTeamManifestRequest`, `AgentTeamMaster`, `AgentTeamPlanRequest` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.agent_skill_bundle_service` | `AgentSkillBundleService`, `SkillBundleArtifactError`, `SkillBundleNotFoundError` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupConflictError`, `AgentTeamSetupService` |
| `app.utils.time` | `utc_now` |
| `collections.abc` | `Iterator` |
| `hashlib` | `hashlib` |
| `httpx` | `httpx` |
| `io` | `io` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `scripts.build_agent_skills` | `installer`, `SkillPackError`, `retain_release`, `install_skill` |
| `shutil` | `shutil` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tarfile` | `tarfile` |
| `tempfile` | `tempfile` |
| `urllib.error` | `HTTPError` |
| `urllib.parse` | `parse_qs`, `urlsplit` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/database.py"]
    n2["backend/app/main.py"]
    n3["backend/app/models/agent.py"]
    n4["backend/app/schemas/agent_skill_bundle.py"]
    n5["backend/app/schemas/agent_team_setup.py"]
    n6["backend/app/services/agent_service.py"]
    n7["backend/app/services/agent_skill_bundle_service.py"]
    n8["backend/app/services/agent_team_setup_service.py"]
    n9["backend/app/utils/time.py"]
    n10["backend/tests/test_agent_team_catalog.py"]
    n11["backend/tests/test_agent_team_setup_qualification.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    n2 --> n5
    n3 --> n1
    n3 --> n9
    n6 --> n0
    n6 --> n3
    n6 --> n9
    n7 --> n0
    n7 --> n4
    n8 --> n0
    n8 --> n3
    n8 --> n4
    n8 --> n5
    n8 --> n6
    n8 --> n7
    n8 --> n9
    n10 --> n0
    n10 --> n1
    n10 --> n2
    n10 --> n3
    n10 --> n4
    n10 --> n5
    n10 --> n6
    n10 --> n7
    n10 --> n8
    n10 --> n9
    n11 --> n0
    n11 --> n1
    n11 --> n2
    n11 --> n3
    n11 --> n5
    n11 --> n6
    n11 --> n7
    n11 --> n8
    n11 --> n10
    click n0 "../modules/config.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/app_main.md"
    click n3 "../modules/models_agent.md"
    click n4 "../modules/agent_skill_bundle.md"
    click n5 "../modules/agent_team_setup.md"
    click n6 "../modules/agent_service.md"
    click n7 "../modules/agent_skill_bundle_service.md"
    click n8 "../modules/agent_team_setup_service.md"
    click n9 "../modules/time.md"
    click n10 "../modules/test_agent_team_catalog.md"
    click n11 "../modules/test_agent_team_setup_qualification.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_agent_team_setup_qualification](../modules/test_agent_team_setup_qualification.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [agent_skill_bundle](../modules/agent_skill_bundle.md) |
| Outbound | [agent_team_setup](../modules/agent_team_setup.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [agent_skill_bundle_service](../modules/agent_skill_bundle_service.md) |
| Outbound | [agent_team_setup_service](../modules/agent_team_setup_service.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 2 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `deployed_release` | `(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, agent_skill_artifact_root: Path) -> Iterator[Path]` | `@pytest.fixture` | — |
| `test_setup_uses_the_delivery_catalog_and_returns_independent_copies` | `(deployed_release: Path) -> None` | — | — |
| `test_setup_uses_an_explicit_release_service` | `(deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | — | — |
| `test_setup_and_delivery_fail_closed_on_damaged_release` | `(deployed_release: Path, monkeypatch: pytest.MonkeyPatch, damage: str) -> None` | `@pytest.mark.parametrize('damage', ['missing-directory', 'missing-checksums', 'invalid-catalog', 'invalid-checksums', 'archive', 'trust-pin'])` | — |
| `test_setup_revalidates_an_archive_changed_after_cache_population` | `(deployed_release: Path) -> None` | — | — |
| `_write_json` | `(path: Path, value: object) -> bytes` | — | — |
| `_historical_release` | `(source: Path, target: Path, version: str) -> None` | — | Create a complete, valid builder-shaped fixture with a distinct role pin. |
| `_run_handoff_cli_fixture` | `(release: Path, handoff_path: Path, destination: Path, monkeypatch: pytest.MonkeyPatch, *, failing: bool = False) -> tuple[int, str, str, int]` | — | Run the public CLI entry point with a mocked HTTP transport, not a live service. |
| `_write_worker_handoff` | `(path: Path, release: Path) -> dict[str, object]` | — | — |
| `test_normal_handoff_entry_point_restores_old_zip_after_catalog_advances` | `(deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | — | — |
| `test_handoff_cli_preserves_corrupt_pin_recovery_and_retries_after_restore` | `(deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | — | — |
| `test_ordinary_handoff_cli_cleans_staging_after_success_and_failure` | `(deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | — | Exercise the ordinary CLI against a REST mock and inspect its staging owner. |
| `test_cold_cache_resolves_historical_pin_after_catalog_advances` | `(deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | — | A cold service resolves and serves every file from the exact retained package. |
| `test_normal_build_retains_verified_generation_before_replacing_it` | `(deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | — | The regular builder retains the whole previous generation before publish. |
| `test_retention_retries_are_idempotent_and_conflicts_or_partial_layouts_fail` | `(deployed_release: Path, tmp_path: Path) -> None` | — | — |
| `test_invalid_historical_release_does_not_block_current_or_other_pin` | `(deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | — | — |
| `test_oversized_retained_generation_is_isolated_from_current_release` | `(deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | — | — |
| `test_rejected_retained_catalog_paths_use_bounded_artifact_reader` | `(deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | — | — |
| `test_fifo_in_retained_generation_is_rejected_without_blocking_unrelated_reads` | `(deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | — | Special files are rejected by the same bounded reader used for bad paths. |
| `test_unsafe_direct_archive_store_entry_is_isolated` | `(deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str) -> None` | `@pytest.mark.parametrize('kind', ['file', 'symlink'])` | — |
| `test_non_directory_archive_store_root_does_not_block_current_release` | `(deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | — | — |
| `test_authenticated_cold_download_installs_acknowledged_pin` | *(async)* `(deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, db_session: AsyncSession) -> None` | `@pytest.mark.asyncio` | — |
| `test_missing_and_corrupt_historical_pins_fail_closed` | `(deployed_release: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | — | — |
| `test_deployed_catalog_supports_validation_and_bound_planning` | *(async)* `(deployed_release: Path, db_session: AsyncSession, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | `@pytest.mark.asyncio` | — |
