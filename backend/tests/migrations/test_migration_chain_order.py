"""Migration file numbers follow the Alembic chain, so the highest number on disk is the head."""

from __future__ import annotations

from pathlib import Path
import re
import shutil

import pytest
from alembic.script import ScriptDirectory

from app.services.upgrade_service import alembic_config

_FILE_NUMBER = re.compile(r"^\d{8}_(\d{4})_")

# Revisions already deployed with a file number lower than the revision before them in the chain.
# Their revision ids are recorded in deployed databases, so they are frozen: never rename them and
# never add to this set. A new out-of-order file fails the test and must be renumbered instead.
LEGACY_OUT_OF_ORDER = frozenset(
    {
        # Follows 20261202_0046 (task merge approvals) in the chain.
        "20261202_0036",
        # Follows 20261202_0047 (iteration merge policy) in the chain.
        "20261202_0040",
        # Follows 20261202_0045 (project github repositories) in the chain.
        "20261202_0041",
    }
)


def _file_name(script: ScriptDirectory, revision: str) -> str:
    return Path(script.get_revision(revision).path).name


def _file_number(path: Path) -> int:
    match = _FILE_NUMBER.match(path.name)
    assert match, f"migration file name has no NNNN number after its date: {path.name}"
    return int(match.group(1))


def chain_problems(script: ScriptDirectory) -> list[str]:
    """Return human-readable problems naming the offending migration files; empty means healthy."""

    problems: list[str] = []
    heads = sorted(script.get_heads())
    if len(heads) != 1:
        names = ", ".join(_file_name(script, head) for head in heads)
        problems.append(f"expected one Alembic head, found {len(heads)}: {names}")

    chain = list(reversed(list(script.walk_revisions())))
    out_of_order: set[str] = set()
    previous_number: int | None = None
    previous_name = ""
    for revision in chain:
        path = Path(revision.path)
        number = _file_number(path)
        if previous_number is not None and number <= previous_number:
            out_of_order.add(revision.revision)
            if revision.revision not in LEGACY_OUT_OF_ORDER:
                problems.append(
                    f"{path.name} (number {number:04d}) follows {previous_name} "
                    f"(number {previous_number:04d}) in the chain; renumber it to continue the chain"
                )
        previous_number = number
        previous_name = path.name

    unknown_exceptions = sorted(LEGACY_OUT_OF_ORDER - out_of_order)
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


def test_migration_chain_numbers_follow_the_head() -> None:
    script = ScriptDirectory.from_config(alembic_config())

    problems = chain_problems(script)

    assert not problems, "\n".join(problems)


def _copy_versions(tmp_path: Path) -> None:
    source = Path(alembic_config().get_main_option("script_location"))
    shutil.copytree(source / "versions", tmp_path / "versions")


_NEW_MIGRATION = '''"""Probe migration used only by the chain-order negative test."""

revision = "{revision}"
down_revision = "{down_revision}"
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
'''


@pytest.mark.parametrize(
    ("file_name", "revision", "down_revision", "expected"),
    [
        pytest.param(
            "20261207_0030_probe_below_head.py",
            "20261207_0030",
            "20261206_0056",
            ["20261207_0030_probe_below_head.py", "number 0030", "does not carry the highest"],
            id="new-file-numbered-below-head",
        ),
        pytest.param(
            "20261207_0057_probe_branch.py",
            "20261207_0057",
            "20261206_0055",
            ["expected one Alembic head", "20261206_0056_iteration_model_targets.py",
             "20261207_0057_probe_branch.py"],
            id="second-head",
        ),
    ],
)
def test_bad_migration_files_fail_with_their_names(
    tmp_path: Path, file_name: str, revision: str, down_revision: str, expected: list[str]
) -> None:
    _copy_versions(tmp_path)
    (tmp_path / "versions" / file_name).write_text(
        _NEW_MIGRATION.format(revision=revision, down_revision=down_revision), encoding="utf-8"
    )

    problems = chain_problems(ScriptDirectory(str(tmp_path)))

    report = "\n".join(problems)
    for fragment in expected:
        assert fragment in report, report
