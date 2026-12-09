# test_agent_skill_validation_modes Module

**Path:** `backend/tests/test_agent_skill_validation_modes.py`

## Description

Strict and lenient validation of the role packages.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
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
| `_run` | `(skills_dir: Path, *args: str) -> int` | — | — |
| `test_untouched_skills_pass_both_modes` | `(skills_dir: Path, capsys: pytest.CaptureFixture[str]) -> None` | — | — |
| `test_skill_text_edit_without_version_bump_passes_lenient_and_fails_strict` | `(skills_dir: Path, capsys: pytest.CaptureFixture[str]) -> None` | — | — |
| `test_lenient_flag_stays_strict_on_main_and_release_branches` | `(skills_dir: Path, capsys: pytest.CaptureFixture[str], branch: str) -> None` | `@pytest.mark.parametrize('branch', ['main', 'refs/heads/main', 'release/1.15.0', 'release-1.15.0'])` | — |
| `test_broken_skill_source_fails_both_modes` | `(skills_dir: Path, capsys: pytest.CaptureFixture[str], flags: tuple[str, ...]) -> None` | `@pytest.mark.parametrize('flags', [(), ('--skills-only',)])` | — |
| `test_stale_catalog_fails_both_modes` | `(skills_dir: Path, capsys: pytest.CaptureFixture[str], flags: tuple[str, ...]) -> None` | `@pytest.mark.parametrize('flags', [(), ('--skills-only',)])` | — |
| `test_branch_policy` | `() -> None` | — | — |
