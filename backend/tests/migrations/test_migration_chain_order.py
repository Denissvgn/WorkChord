"""Migration file numbers follow the Alembic chain, so the highest number on disk is the head."""

from __future__ import annotations

from pathlib import Path
import re
import shutil

from alembic.script import ScriptDirectory

from app.services.upgrade_service import alembic_config

_FILE_NUMBER = re.compile(r"^\d{8}_(\d{4})_")

# Revisions already deployed with a file number at or below their down_revision's number.
# Their revision ids are recorded in deployed databases, so they are frozen: never rename them and
# never add to this set. A new file that breaks the rule fails the test and must be renumbered instead.
LEGACY_OUT_OF_ORDER = frozenset(
    {
        # Numbered below its down_revision 20261202_0046 (task merge approvals).
        "20261202_0036",
        # Numbered below its down_revision 20261202_0047 (iteration merge policy).
        "20261202_0040",
        # Numbered below its down_revision 20261202_0045 (project github repositories).
        "20261202_0041",
    }
)


def _file_name(script: ScriptDirectory, revision: str) -> str:
    return Path(script.get_revision(revision).path).name


def _file_number(path: Path) -> int:
    match = _FILE_NUMBER.match(path.name)
    assert match, f"migration file name has no NNNN number after its date: {path.name}"
    return int(match.group(1))


def _parents(down_revision: str | tuple[str, ...] | None) -> tuple[str, ...]:
    if down_revision is None:
        return ()
    if isinstance(down_revision, str):
        return (down_revision,)
    return tuple(down_revision)


def _parent_numbers(script: ScriptDirectory, revision) -> tuple[int, Path] | None:
    """Return the number and path of the highest-numbered parent of a revision, or None for a base."""

    parents = _parents(revision.down_revision)
    if not parents:
        return None
    parent = max(
        (script.get_revision(parent_id) for parent_id in parents),
        key=lambda parent_rev: _file_number(Path(parent_rev.path)),
    )
    parent_path = Path(parent.path)
    return _file_number(parent_path), parent_path


def _out_of_order(script: ScriptDirectory) -> dict[str, tuple[Path, int, Path]]:
    """Map each revision numbered at or below its own parent to (path, parent number, parent path)."""

    found: dict[str, tuple[Path, int, Path]] = {}
    for revision in script.walk_revisions():
        parent = _parent_numbers(script, revision)
        if parent is None:
            continue
        path = Path(revision.path)
        parent_number, parent_path = parent
        if _file_number(path) <= parent_number:
            found[revision.revision] = (path, parent_number, parent_path)
    return found


def chain_problems(script: ScriptDirectory) -> list[str]:
    """Return human-readable problems naming the offending migration files; empty means healthy.

    Rules: every revision's file number is greater than the number of its own down_revision,
    there is exactly one head, and the head carries the highest number on disk.
    """

    problems: list[str] = []
    heads = sorted(script.get_heads())
    if len(heads) != 1:
        names = ", ".join(_file_name(script, head) for head in heads)
        problems.append(f"expected one Alembic head, found {len(heads)}: {names}")

    out_of_order = _out_of_order(script)
    for revision_id, (path, parent_number, parent_path) in sorted(out_of_order.items()):
        if revision_id not in LEGACY_OUT_OF_ORDER:
            problems.append(
                f"{path.name} (number {_file_number(path):04d}) follows {parent_path.name} "
                f"(number {parent_number:04d}) in the chain; renumber it to continue the chain"
            )

    unknown_exceptions = sorted(LEGACY_OUT_OF_ORDER - set(out_of_order))
    if unknown_exceptions:
        problems.append(
            "LEGACY_OUT_OF_ORDER lists revisions that are no longer out of order or not in the chain: "
            + ", ".join(unknown_exceptions)
        )

    if len(heads) == 1:
        head_path = Path(script.get_revision(heads[0]).path)
        head_number = _file_number(head_path)
        on_disk = [
            path
            for path in (Path(script.dir) / "versions").glob("*.py")
            if path.name != "__init__.py" and path != head_path
        ]
        if on_disk:
            highest = max(_file_number(path) for path in on_disk)
            if highest >= head_number:
                highest_names = sorted(
                    path.name for path in on_disk if _file_number(path) == highest
                )
                problems.append(
                    f"head {head_path.name} (number {head_number:04d}) does not carry the highest number "
                    f"on disk ({highest:04d}: {', '.join(highest_names)})"
                )
    return problems


def _live_script() -> ScriptDirectory:
    return ScriptDirectory.from_config(alembic_config())


def _copy_versions(tmp_path: Path) -> None:
    source = Path(alembic_config().get_main_option("script_location"))
    shutil.copytree(source / "versions", tmp_path / "versions")


_PROBE_MIGRATION = '''"""Probe migration used only by the chain-order tests."""

revision = "{revision}"
down_revision = "{down_revision}"
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
'''


def _write_probe(directory: Path, number: int, down_revision: str, label: str) -> str:
    """Write a probe migration with the given number and parent; return its file name."""

    revision = f"20991231_{number:04d}_{label}"
    file_name = f"{revision}.py"
    (directory / "versions" / file_name).write_text(
        _PROBE_MIGRATION.format(revision=revision, down_revision=down_revision), encoding="utf-8"
    )
    return file_name


def test_migration_chain_numbers_follow_the_head() -> None:
    problems = chain_problems(_live_script())

    assert not problems, "\n".join(problems)


def test_valid_next_migration_passes(tmp_path: Path) -> None:
    _copy_versions(tmp_path)
    script = _live_script()
    head = script.get_current_head()
    head_number = _file_number(Path(script.get_revision(head).path))
    _write_probe(tmp_path, head_number + 1, head, "probe_valid_next")

    assert chain_problems(ScriptDirectory(str(tmp_path))) == []


def test_new_file_numbered_below_head_fails_with_its_name(tmp_path: Path) -> None:
    _copy_versions(tmp_path)
    script = _live_script()
    head = script.get_current_head()
    head_path = Path(script.get_revision(head).path)
    head_number = _file_number(head_path)
    below = max(head_number - 1, 1)
    probe = _write_probe(tmp_path, below, head, "probe_below_head")

    report = "\n".join(chain_problems(ScriptDirectory(str(tmp_path))))

    assert probe in report, report
    assert f"number {below:04d}" in report, report
    assert head_path.name in report, report
    assert "does not carry the highest" in report, report


def test_second_head_fails_with_both_file_names(tmp_path: Path) -> None:
    _copy_versions(tmp_path)
    script = _live_script()
    head = script.get_current_head()
    head_path = Path(script.get_revision(head).path)
    head_number = _file_number(head_path)
    sibling_parent = script.get_revision(head).down_revision
    probe = _write_probe(tmp_path, head_number + 1, sibling_parent, "probe_branch")

    report = "\n".join(chain_problems(ScriptDirectory(str(tmp_path))))

    assert "expected one Alembic head" in report, report
    assert head_path.name in report, report
    assert probe in report, report
    assert "follows" not in report, report
