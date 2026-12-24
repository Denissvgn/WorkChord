# build_agent_skills Module

**Path:** `scripts/build_agent_skills.py`

## Description

Generated operations describe usage read, attempt-total report/correction and scoped summary parity across REST and MCP. Canonical roles require explicit provenance and coverage, retain immutable quotes, separate simulations and currencies, and distinguish provider reconciliation from task acceptance.

Generated submission tables include the optional typed `criterion_progress` packet alongside artifacts and version/fence fields. A complete schema-field parity assertion guards against the prose and generated table advertising different submission contracts.

Canonical role guidance requires stable criterion IDs and revisions for submission and independent review. Package identities and example manifest checksum pins must advance together; frozen published role and catalog identities remain append-only.

`config/workflow-vocabulary.json` is the shared source for role display names, workflow steps, task states, action verbs, My Work queues, and terms. The script validates it, renders one identical generated block into each role's `references/workflow-and-names.md`, and fails validation when that block drifts; the frontend checks its interface labels against the same file. Each role's `SKILL.md` also carries a generated list of the live features that role's package requires, so the prose gate cannot drift from the catalog metadata.

Three role packages exist, one per code role: `workchord-pm` (`pm`), `workchord-worker` (`worker`), and `workchord-reviewer` (`verifier`). The reviewer package declares only scopes inside the `verifier-v1` preset, carries its own copy of the generated assigned-work contract, and owns the review packet and verdict guidance; the PM package routes work to review but never records a verdict, matching the server rule that only a `verifier`-role agent can accept.

Validate and reproducibly package WorkChord role skills.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `argparse` | `argparse` |
| `binascii` | `binascii` |
| `contextlib` | `contextmanager` |
| `ctypes` | `ctypes` |
| `datetime` | `datetime`, `timezone` |
| `fcntl` | `fcntl` |
| `hashlib` | `hashlib` |
| `io` | `io` |
| `ipaddress` | `ipaddress` |
| `json` | `json` |
| `msvcrt` | `msvcrt` |
| `os` | `os` |
| `pathlib` | `Path`, `PurePosixPath` |
| `re` | `re` |
| `shutil` | `shutil` |
| `stat` | `stat` |
| `struct` | `struct` |
| `sys` | `sys` |
| `tarfile` | `tarfile` |
| `tempfile` | `tempfile` |
| `time` | `time` |
| `typing` | `Any`, `Iterable`, `Iterator` |
| `urllib.error` | `urllib.error` |
| `urllib.parse` | `unquote`, `urlsplit` |
| `urllib.request` | `Request`, `urlopen`, `build_opener`, `HTTPRedirectHandler` |
| `zipfile` | `zipfile` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SkillPackError](../entities/SkillPackError.md) | 1142 | `ValueError` | Raised when skill source, catalog, or archive validation fails. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_contract_parameters` | `(required: Iterable[str] = (), optional: Iterable[str] = ()) -> list[dict[str, Any]]` | — | Build an ordered, JSON-compatible operation-parameter declaration. |
| `_assigned_work_operation` | `(operation_id: str, audience: str, method: str, path: str, tool: str, summary: str, *, body_model: str \| None = None, body_required: Iterable[str] = (), body_optional: Iterable[str] = (), path_required: Iterable[str] = (), query_required: Iterable[str] = (), query_optional: Iterable[str] = (), header_required: Iterable[str] = (), header_optional: Iterable[str] = (), tool_required: Iterable[str] = (), tool_optional: Iterable[str] = (), required_feature: str \| None = None, feature_source: str \| None = None) -> dict[str, Any]` | — | Build one canonical REST/Pydantic/MCP operation declaration. |
| `_sha256` | `(data: bytes) -> str` | — | — |
| `_canonical_json` | `(value: Any) -> bytes` | — | — |
| `_validate_relative_path` | `(path: str, *, context: str) -> PurePosixPath` | — | — |
| `_validate_semver` | `(value: Any, *, field: str) -> str` | — | — |
| `_validate_compatibility` | `(value: Any) -> str` | — | — |
| `_collect_role_files` | `(role_dir: Path) -> dict[str, bytes]` | — | — |
| `_parse_frontmatter` | `(skill_bytes: bytes, *, folder_name: str) -> dict[str, str]` | — | — |
| `_local_markdown_targets` | `(text: str) -> Iterable[str]` | — | — |
| `_validate_references` | `(folder_name: str, files: dict[str, bytes]) -> None` | — | — |
| `_is_private_url` | `(raw_url: str) -> bool` | — | — |
| `_validate_content` | `(folder_name: str, files: dict[str, bytes]) -> None` | — | — |
| `validate_role_source` | `(role_dir: Path) -> dict[str, bytes]` | — | Validate one canonical role folder and return its ordered file bytes. |
| `_format_generated_parameters` | `(parameters: list[dict[str, Any]]) -> str` | — | — |
| `_format_generated_rest` | `(operation: dict[str, Any]) -> str` | — | — |
| `_format_generated_mcp` | `(operation: dict[str, Any]) -> str` | — | — |
| `render_assigned_work_contract_markdown` | `() -> str` | — | Render the canonical assigned-work contract as one reusable Markdown block. |
| `_generated_block` | `(text: str, *, begin: str, end: str, label: str, context: str) -> str` | — | — |
| `_generated_contract_block` | `(text: str, *, context: str) -> str` | — | — |
| `_replace_generated_contract_block` | `(text: str, *, context: str) -> str` | — | — |
| `_require_text` | `(value: Any, *, field: str) -> str` | — | — |
| `_require_localized` | `(value: Any, *, field: str) -> dict[str, str]` | — | — |
| `load_workflow_vocabulary` | `(repository_root: Path = REPOSITORY_ROOT) -> dict[str, Any]` | — | Load and validate the shared workflow vocabulary used by role skills and UI. |
| `render_workflow_vocabulary_markdown` | `(vocabulary: dict[str, Any]) -> str` | — | Render the shared workflow vocabulary as one identical block for every role. |
| `render_role_features_markdown` | `(role_name: str) -> str` | — | Render one role's required live features from its package metadata. |
| `_role_features_block` | `(text: str, *, context: str) -> str` | — | — |
| `_workflow_vocabulary_block` | `(text: str, *, context: str) -> str` | — | — |
| `load_runner_lifecycle` | `(repository_root: Path = REPOSITORY_ROOT) -> dict[str, Any]` | — | Load the shared runner lifecycle contract and check it against the role metadata. |
| `render_runner_lifecycle_markdown` | `(repository_root: Path = REPOSITORY_ROOT) -> str` | — | Render the one shared lifecycle reference that every role package carries. |
| `render_runner_lifecycle_link` | `() -> str` | — | Render the SKILL.md block that points a role at the shared lifecycle reference. |
| `_runner_lifecycle_adopted` | `(skills_dir: Path) -> dict[str, bool]` | — | — |
| `_write_if_changed` | `(path: Path, content: bytes) -> bool` | — | — |
| `adopt_runner_lifecycle` | `(repository_root: Path = REPOSITORY_ROOT, skills_dir: Path = DEFAULT_SKILLS_DIR) -> list[Path]` | — | Link the shared lifecycle reference from every role and write it. |
| `validate_runner_lifecycle` | `(repository_root: Path = REPOSITORY_ROOT, skills_dir: Path = DEFAULT_SKILLS_DIR, *, require_adopted: bool = False) -> bool` | — | Check the contract and, once adopted, that every role carries identical bytes. |
| `render_openai_adapter` | `(role_dir: Path) -> bytes` | — | Derive deterministic optional UI metadata from one portable SKILL.md. |
| `sync_generated_skill_sources` | `(repository_root: Path = REPOSITORY_ROOT, skills_dir: Path = DEFAULT_SKILLS_DIR) -> list[Path]` | — | Synchronize shared references and optional adapters from canonical sources. |
| `validate_generated_skill_sources` | `(repository_root: Path = REPOSITORY_ROOT, skills_dir: Path = DEFAULT_SKILLS_DIR) -> None` | — | Fail when generated role/manual blocks or adapters drift from their sources. |
| `_zip_bytes` | `(folder_name: str, files: dict[str, bytes]) -> bytes` | — | — |
| `_deterministic_gzip` | `(data: bytes) -> bytes` | — | Return a gzip stream whose stored DEFLATE blocks do not depend on zlib. |
| `_tar_gz_bytes` | `(folder_name: str, files: dict[str, bytes]) -> bytes` | — | — |
| `_archive_records` | `(folder_name: str, version: str, files: dict[str, bytes]) -> tuple[list[dict[str, Any]], dict[str, bytes]]` | — | — |
| `generate_catalog` | `(skills_dir: Path) -> tuple[dict[str, Any], dict[str, bytes]]` | — | Generate the canonical catalog and reproducible role archive bytes. |
| `write_catalog` | `(skills_dir: Path) -> Path` | — | Regenerate catalog.json from validated canonical skill folders. |
| `_catalog_skill_files` | `(catalog: dict[str, Any], folder_name: str) -> dict[str, dict[str, Any]]` | — | — |
| `_catalog_entry_digest` | `(skill: dict[str, Any]) -> str` | — | Return the immutable content identity for one independently versioned role. |
| `_catalog_release_digest` | `(catalog: dict[str, Any]) -> str` | — | Return the immutable identity shared by one catalog and plugin version. |
| `_load_release_baseline` | `(skills_dir: Path) -> dict[str, Any] \| None` | — | Load and strictly validate the append-only published-version baseline. |
| `_validate_release_baseline` | `(skills_dir: Path, catalog: dict[str, Any], *, require_current: bool, drift: list[str] \| None = None) -> None` | — | Prevent published role/version bytes from being changed in place. |
| `branch_requires_strict_validation` | `(branch: str \| None) -> bool` | — | Main and release branches always validate against the frozen baseline. |
| `_retain_frozen_text_metadata` | `(expected: dict[str, Any], catalog: dict[str, Any], changed_files: dict[str, dict[str, dict[str, Any]]]) -> None` | — | Use frozen byte metadata for comparison wherever a text edit affects it. |
| `validate_catalog` | `(skills_dir: Path, *, require_frozen: bool = True, drift: list[str] \| None = None) -> dict[str, Any]` | — | Validate catalog fields, file coverage, digests, and generated archive metadata. |
| `freeze_release` | `(skills_dir: Path) -> Path` | — | Append each current role/version identity to the immutable baseline. |
| `_expected_archive_members` | `(catalog: dict[str, Any], folder_name: str) -> dict[str, dict[str, Any]]` | — | — |
| `_validate_member_names` | `(names: Iterable[str], *, context: str) -> list[str]` | — | — |
| `_validated_archive_members` | `(archive_name: str, archive_bytes: bytes, catalog: dict[str, Any], folder_name: str) -> dict[str, bytes]` | — | Return validated regular-file members read from one in-memory snapshot. |
| `validate_archive` | `(archive_path: Path, catalog: dict[str, Any], folder_name: str) -> None` | — | Validate an exact role archive without extracting it. |
| `build_release` | `(skills_dir: Path, output_dir: Path) -> dict[str, Any]` | — | Build and validate deterministic role archives plus their checksum index. |
| `retain_release` | `(release_dir: Path, archive_store: Path) -> Path` | — | Atomically retain one complete verified generation before it is replaced. |
| `build_codex_plugin` | `(skills_dir: Path, output_dir: Path) -> Path` | — | Generate a Codex plugin adapter from the canonical validated role folders. |
| `_verified_role_files` | `(skills_dir: Path, catalog: dict[str, Any]) -> dict[str, dict[str, bytes]]` | — | Read every canonical role folder and prove it still matches the catalog. |
| `_portable_role_files` | `(files: dict[str, bytes]) -> dict[str, bytes]` | — | Drop the Codex-only interface metadata from a role for other runtimes. |
| `_write_role_skills` | `(skills_root: Path, role_files: dict[str, dict[str, bytes]]) -> None` | — | — |
| `build_claude_code_plugin` | `(skills_dir: Path, output_dir: Path) -> Path` | — | Generate a Claude Code plugin adapter from the canonical validated role folders. |
| `build_antigravity_skills` | `(skills_dir: Path, output_dir: Path) -> Path` | — | Generate an Antigravity skills adapter from the canonical validated role folders. |
| `build_adapters` | `(skills_dir: Path, output_dir: Path) -> dict[str, Path]` | — | Generate every runtime adapter under one directory, one folder per runtime. |
| `_inspect_regular_tree` | `(root: Path) -> set[str]` | — | Return a tree inventory while rejecting links and special entries. |
| `_fsync_tree` | `(root: Path) -> None` | — | Flush staged regular files and directories before publication. |
| `_rename_exchange` | `(first: Path, second: Path) -> bool` | — | Atomically exchange two trees on Linux; return false when unavailable. |
| `_replace_built_tree` | `(destination: Path, expected_files: set[str], populate: Any) -> None` | — | Publish one validated allowlisted tree without exposing partial output. |
| `_load_release` | `(release_dir: Path) -> tuple[dict[str, Any], dict[str, Any]]` | — | Validate release metadata and every declared artifact checksum. |
| `_release_skill` | `(catalog: dict[str, Any], skill_name: str, version: str) -> dict[str, Any]` | — | — |
| `_read_install_lock` | `(destination: Path) -> dict[str, Any]` | — | — |
| `_fsync_directory` | `(path: Path) -> None` | — | Persist directory-entry changes where the platform exposes directory fsync. |
| `_write_atomic_json` | `(destination: Path, filename: str, payload: dict[str, Any]) -> None` | — | — |
| `_write_install_lock` | `(destination: Path, payload: dict[str, Any]) -> None` | — | — |
| `_read_transaction` | `(destination: Path) -> dict[str, Any] \| None` | — | — |
| `_write_transaction` | `(destination: Path, payload: dict[str, Any]) -> None` | — | — |
| `_clear_transaction` | `(destination: Path) -> None` | — | — |
| `_destination_mutation_lock` | `(destination: Path, *, create: bool = False) -> Iterator[None]` | `@contextmanager` | Hold a process-lifetime advisory lock while mutating one destination. |
| `_extract_validated_archive` | `(archive_path: Path, archive_record: dict[str, Any], catalog: dict[str, Any], skill_name: str, destination: Path) -> Path` | — | Validate and extract one immutable in-memory snapshot into staging. |
| `_validate_installed` | `(destination: Path, catalog: dict[str, Any], skill_name: str, version: str) -> None` | — | — |
| `_validate_recorded_install` | `(role_dir: Path, skill_name: str, file_records: Any) -> None` | — | Validate a managed current or backup copy against its locked file hashes. |
| `_remove_managed_path` | `(path: Path) -> None` | — | Remove one managed path without following a substituted symlink. |
| `_validated_backup_root` | `(destination: Path, *, require_exists: bool = False) -> Path` | — | Return the real backup directory only when it is directly contained. |
| `_validated_backup_child` | `(backups: Path, child_name: str) -> Path` | — | Return one non-symlink direct child of the validated backup root. |
| `_path_present` | `(path: Path) -> bool` | — | — |
| `_validate_role_record` | `(path: Path, skill_name: str, record: Any) -> None` | — | — |
| `_validated_stage_paths` | `(destination: Path, stage_name: Any, skill_name: str) -> tuple[Path, Path]` | — | — |
| `_validate_transaction` | `(payload: dict[str, Any]) -> tuple[str, str]` | — | — |
| `_set_transaction_phase` | `(destination: Path, payload: dict[str, Any], phase: str) -> None` | — | — |
| `_begin_transaction` | `(destination: Path, *, operation: str, skill_name: str, before_lock: dict[str, Any], after_lock: dict[str, Any], stage_name: str \| None = None) -> dict[str, Any]` | — | — |
| `_clone_json_object` | `(payload: dict[str, Any]) -> dict[str, Any]` | — | — |
| `_validate_install_final` | `(destination: Path, payload: dict[str, Any], skill_name: str) -> None` | — | — |
| `_recover_install_transaction` | `(destination: Path, payload: dict[str, Any], skill_name: str) -> None` | — | — |
| `_validate_rollback_final` | `(destination: Path, payload: dict[str, Any], skill_name: str) -> None` | — | — |
| `_recover_rollback_transaction` | `(destination: Path, payload: dict[str, Any], skill_name: str) -> None` | — | — |
| `_recover_uninstall_transaction` | `(destination: Path, payload: dict[str, Any], skill_name: str) -> None` | — | — |
| `_recover_interrupted_transaction` | `(destination: Path) -> None` | — | — |
| `install_skill` | `(release_dir: Path, destination: Path, skill_name: str, version: str, archive_format: str) -> None` | — | Atomically install or upgrade one exact skill and retain one rollback copy. |
| `install_handoff_skill` | `(handoff_path: Path, destination: Path, api_key: str, archive_format: str = 'tar.gz') -> None` | — | Fetch and install only the package acknowledged by a runtime handoff. |
| `validate_installed_skill` | `(release_dir: Path, destination: Path, skill_name: str) -> None` | — | Validate an installed role against the exact version in its lock record. |
| `rollback_skill` | `(destination: Path, skill_name: str) -> None` | — | Swap the current installation with its retained rollback copy. |
| `uninstall_skill` | `(destination: Path, skill_name: str) -> None` | — | Remove one managed skill, its rollback copy, and its lock entry. |
| `_parser` | `() -> argparse.ArgumentParser` | — | — |
| `main` | `(argv: list[str] \| None = None) -> int` | — | — |
