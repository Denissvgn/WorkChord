"""Strict and lenient validation of the role packages."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY_ROOT))

from scripts import build_agent_skills as tool  # noqa: E402

SKILL = "workchord-worker"


@pytest.fixture
def skills_dir(tmp_path: Path) -> Path:
    target = tmp_path / "agent-skills"
    shutil.copytree(REPOSITORY_ROOT / "agent-skills", target)
    return target


def _edit_skill_text(skills_dir: Path) -> None:
    skill_file = skills_dir / SKILL / "SKILL.md"
    skill_file.write_text(skill_file.read_text(encoding="utf-8") + "\nAn extra sentence.\n", encoding="utf-8")
    tool.write_catalog(skills_dir)


def _run(skills_dir: Path, *args: str) -> int:
    return tool.main(["--skills-dir", str(skills_dir), "validate", *args])


def test_untouched_skills_pass_both_modes(skills_dir: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert _run(skills_dir) == 0
    assert _run(skills_dir, "--skills-only") == 0
    assert "0 baseline drift" in capsys.readouterr().out


def test_skill_text_edit_without_version_bump_passes_lenient_and_fails_strict(
    skills_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _edit_skill_text(skills_dir)
    assert _run(skills_dir) == 2
    assert "Immutable published role drift" in capsys.readouterr().err

    assert _run(skills_dir, "--skills-only", "--branch", "claude/some-feature") == 0
    assert _run(skills_dir, "--skills-only") == 0
    out = capsys.readouterr().out
    assert "expected baseline drift: Immutable published role drift" in out
    assert SKILL in out


@pytest.mark.parametrize("branch", ["main", "refs/heads/main", "release/1.15.0", "release-1.15.0"])
def test_lenient_flag_stays_strict_on_main_and_release_branches(
    skills_dir: Path, capsys: pytest.CaptureFixture[str], branch: str
) -> None:
    _edit_skill_text(skills_dir)
    assert _run(skills_dir, "--skills-only", "--branch", branch) == 2
    assert "Immutable published role drift" in capsys.readouterr().err


@pytest.mark.parametrize("flags", [(), ("--skills-only",)])
def test_broken_skill_source_fails_both_modes(
    skills_dir: Path, capsys: pytest.CaptureFixture[str], flags: tuple[str, ...]
) -> None:
    (skills_dir / SKILL / "SKILL.md").write_text("not a skill\n", encoding="utf-8")
    assert _run(skills_dir, *flags) == 2
    assert "agent skill packaging error" in capsys.readouterr().err


@pytest.mark.parametrize("flags", [(), ("--skills-only",)])
def test_stale_catalog_fails_both_modes(
    skills_dir: Path, capsys: pytest.CaptureFixture[str], flags: tuple[str, ...]
) -> None:
    skill_file = skills_dir / SKILL / "SKILL.md"
    skill_file.write_text(skill_file.read_text(encoding="utf-8") + "\nUnregistered edit.\n", encoding="utf-8")
    assert _run(skills_dir, *flags) == 2
    assert "agent skill packaging error" in capsys.readouterr().err


def test_branch_policy() -> None:
    assert tool.branch_requires_strict_validation("main")
    assert tool.branch_requires_strict_validation("release/2.0")
    assert not tool.branch_requires_strict_validation("feature/skill-text")
    assert not tool.branch_requires_strict_validation("mainline")
    assert not tool.branch_requires_strict_validation(None)
