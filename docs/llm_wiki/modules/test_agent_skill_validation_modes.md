# test_agent_skill_validation_modes Module

**Path:** `backend/tests/test_agent_skill_validation_modes.py`

## Description

Strict and lenient validation of the role packages.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `scripts` | `build_agent_skills` |
| `shutil` | `shutil` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 2 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `skills_dir` | `(tmp_path: Path) -> Path` | `@pytest.fixture` | — |
| `_edit_skill_text` | `(skills_dir: Path) -> None` | — | — |
| `_edit_reference_text` | `(skills_dir: Path) -> None` | — | — |
| `_file_contents` | `(root: Path) -> dict[Path, bytes]` | — | — |
| `_run` | `(skills_dir: Path, *args: str) -> int` | — | — |
| `test_untouched_skills_pass_both_modes` | `(skills_dir: Path, capsys: pytest.CaptureFixture[str]) -> None` | — | — |
| `test_skill_text_edit_without_version_bump_passes_lenient_and_fails_strict` | `(skills_dir: Path, capsys: pytest.CaptureFixture[str]) -> None` | — | — |
| `test_lenient_flag_stays_strict_on_main_and_release_branches` | `(skills_dir: Path, capsys: pytest.CaptureFixture[str], branch: str) -> None` | `@pytest.mark.parametrize('branch', ['main', 'refs/heads/main', 'release/1.15.0', 'release-1.15.0'])` | — |
| `test_broken_skill_source_fails_both_modes` | `(skills_dir: Path, capsys: pytest.CaptureFixture[str], flags: tuple[str, ...]) -> None` | `@pytest.mark.parametrize('flags', [(), ('--skills-only',)])` | — |
| `test_original_catalog_reports_same_size_and_size_changing_edits` | `(skills_dir: Path, capsys: pytest.CaptureFixture[str]) -> None` | — | — |
| `test_original_catalog_stays_strict_outside_ordinary_branch_validation` | `(skills_dir: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str], args: tuple[str, ...]) -> None` | `@pytest.mark.parametrize('args', [('validate',), ('validate', '--skills-only', '--branch', 'main'), ('validate', '--skills-only', '--branch', 'release/2.0.0'), ('validate', '--skills-only', '--branch', 'release-2.0.0'), ('build',), ('build-adapters',), ('freeze-release',)])` | — |
| `test_expected_text_drift_does_not_hide_a_second_source_defect` | `(skills_dir: Path, capsys: pytest.CaptureFixture[str], path: str, replacement: bytes \| None, error: str) -> None` | `@pytest.mark.parametrize(('path', 'replacement', 'error'), [('SKILL.md', b'not a skill\n', 'SKILL.md must start with YAML frontmatter'), ('references/task-context-and-scope.md', None, 'Missing Markdown target'), ('forbidden.txt', b'unexpected\n', 'Unexpected skill file: forbidden.txt')])` | — |
| `test_expected_text_drift_does_not_hide_a_broken_generated_block` | `(skills_dir: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, canonical: bool) -> None` | `@pytest.mark.parametrize('canonical', [True, False])` | — |
| `test_expected_text_drift_does_not_hide_catalog_changes` | `(skills_dir: Path, capsys: pytest.CaptureFixture[str], change_archive_digest: bool) -> None` | `@pytest.mark.parametrize('change_archive_digest', [False, True])` | — |
| `test_branch_policy` | `() -> None` | — | — |
