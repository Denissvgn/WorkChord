"""Strict and lenient validation of the role packages."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import pytest

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY_ROOT))

from scripts import build_agent_skills as tool  # noqa: E402

SKILL = "workchord-worker"
PM_REFERENCE = "workchord-pm/references/api-and-mcp.md"
ORDINARY_BRANCH = "feature/skill-text"


@pytest.fixture
def skills_dir(tmp_path: Path) -> Path:
    target = tmp_path / "agent-skills"
    shutil.copytree(REPOSITORY_ROOT / "agent-skills", target)
    return target


def _edit_skill_text(skills_dir: Path) -> None:
    skill_file = skills_dir / SKILL / "SKILL.md"
    skill_file.write_text(skill_file.read_text(encoding="utf-8") + "\nAn extra sentence.\n", encoding="utf-8")
    tool.write_catalog(skills_dir)


def _edit_reference_text(skills_dir: Path) -> None:
    reference = skills_dir / PM_REFERENCE
    reference.write_bytes(reference.read_bytes() + b"\nAn extra sentence.\n")


def _file_contents(root: Path) -> dict[Path, bytes]:
    return {
        path.relative_to(root): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file()
    }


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


def test_original_catalog_reports_same_size_and_size_changing_edits(
    skills_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    skill_file = skills_dir / SKILL / "SKILL.md"
    original = skill_file.read_bytes()
    edited = original.replace(
        b"Operate as an execution worker.", b"Operate as an Execution worker.", 1
    )
    assert edited != original and len(edited) == len(original)
    skill_file.write_bytes(edited)
    original_reference_size = (skills_dir / PM_REFERENCE).stat().st_size
    _edit_reference_text(skills_dir)
    before = _file_contents(skills_dir)
    edited_reference_size = len(before[Path(PM_REFERENCE)])

    assert _run(skills_dir, "--skills-only", "--branch", ORDINARY_BRANCH) == 0
    out, err = capsys.readouterr()
    assert not err
    assert f"expected baseline drift: Digest mismatch for {SKILL}/SKILL.md\n" in out
    assert (
        f"expected baseline drift: Digest mismatch for {PM_REFERENCE} "
        f"(size changed from {original_reference_size} to {edited_reference_size} bytes)"
        in out
    )
    assert "2 baseline drift" in out
    assert _file_contents(skills_dir) == before


@pytest.mark.parametrize(
    "args",
    [
        ("validate",),
        ("validate", "--skills-only", "--branch", "main"),
        ("validate", "--skills-only", "--branch", "release/2.0.0"),
        ("validate", "--skills-only", "--branch", "release-2.0.0"),
        ("build",),
        ("build-adapters",),
        ("freeze-release",),
    ],
)
def test_original_catalog_stays_strict_outside_ordinary_branch_validation(
    skills_dir: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    args: tuple[str, ...],
) -> None:
    _edit_reference_text(skills_dir)
    before = _file_contents(skills_dir)
    output_dir = tmp_path / "output"
    if args[0] in {"build", "build-adapters"}:
        args += ("--output-dir", str(output_dir))

    assert tool.main(["--skills-dir", str(skills_dir), *args]) == 2
    assert f"Digest mismatch for {PM_REFERENCE}" in capsys.readouterr().err
    assert _file_contents(skills_dir) == before
    assert not output_dir.exists()


@pytest.mark.parametrize(
    ("path", "replacement", "error"),
    [
        ("SKILL.md", b"not a skill\n", "SKILL.md must start with YAML frontmatter"),
        ("references/task-context-and-scope.md", None, "Missing Markdown target"),
        ("forbidden.txt", b"unexpected\n", "Unexpected skill file: forbidden.txt"),
    ],
)
def test_expected_text_drift_does_not_hide_a_second_source_defect(
    skills_dir: Path,
    capsys: pytest.CaptureFixture[str],
    path: str,
    replacement: bytes | None,
    error: str,
) -> None:
    _edit_reference_text(skills_dir)
    defect = skills_dir / SKILL / path
    if replacement is None:
        defect.unlink()
    else:
        defect.write_bytes(replacement)

    assert _run(skills_dir, "--skills-only", "--branch", ORDINARY_BRANCH) == 2
    assert error in capsys.readouterr().err


@pytest.mark.parametrize("canonical", [True, False])
def test_expected_text_drift_does_not_hide_a_broken_generated_block(
    skills_dir: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    canonical: bool,
) -> None:
    args = ["--skills-dir", str(skills_dir)]
    if canonical:
        root = skills_dir.parent
        for source in (
            tool.WORKFLOW_VOCABULARY_SOURCE,
            tool.RUNNER_LIFECYCLE_SOURCE,
            tool.RUNNER_LIFECYCLE_TEMPLATE,
        ):
            target = root / source
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPOSITORY_ROOT / source, target)
        monkeypatch.setattr(tool, "REPOSITORY_ROOT", root)
        monkeypatch.setattr(tool, "DEFAULT_SKILLS_DIR", skills_dir)
        args = []
    args += ["validate", "--skills-only", "--branch", ORDINARY_BRANCH]
    _edit_reference_text(skills_dir)
    assert tool.main(args) == 0
    capsys.readouterr()

    contract = skills_dir / SKILL / "references/api-and-mcp.md"
    original = contract.read_bytes()
    edited = original.replace(tool.ASSIGNED_WORK_CONTRACT_END.encode(), b"", 1)
    assert edited != original
    contract.write_bytes(edited)

    assert tool.main(args) == 2
    assert (
        f"{SKILL}/references/api-and-mcp.md must contain exactly one assigned-work generated block"
        in capsys.readouterr().err
    )


@pytest.mark.parametrize("change_archive_digest", [False, True])
def test_expected_text_drift_does_not_hide_catalog_changes(
    skills_dir: Path, capsys: pytest.CaptureFixture[str], change_archive_digest: bool
) -> None:
    _edit_reference_text(skills_dir)
    catalog_path = skills_dir / tool.CATALOG_FILENAME
    catalog = json.loads(catalog_path.read_bytes())
    if change_archive_digest:
        pm = next(skill for skill in catalog["skills"] if skill["name"] == "workchord-pm")
        pm["archives"][0]["sha256"] = "0" * 64
    else:
        worker = next(skill for skill in catalog["skills"] if skill["name"] == SKILL)
        worker["license"] = "Different license"
    catalog_path.write_bytes(tool._canonical_json(catalog))

    assert _run(skills_dir, "--skills-only", "--branch", ORDINARY_BRANCH) == 2
    assert "Immutable published role drift" in capsys.readouterr().err


def test_branch_policy() -> None:
    assert tool.branch_requires_strict_validation("main")
    assert tool.branch_requires_strict_validation("release/2.0")
    assert not tool.branch_requires_strict_validation("feature/skill-text")
    assert not tool.branch_requires_strict_validation("mainline")
    assert not tool.branch_requires_strict_validation(None)
