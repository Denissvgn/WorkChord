"""Documentation scope shared by the CI job and the installed publisher."""

import json
import os
import subprocess
from pathlib import Path, PurePosixPath

INVENTORY_PATH = "config/model-aware-routing-closeout.json"
POSTGRESQL_DOCUMENTS = (
    "README.md", "docs/database-portability-policy.md", "docs/database-runtime-policy.md",
    "docs/runbooks/postgresql-operations.md", "docs/runbooks/postgresql-deployment.md",
    "docs/runbooks/postgresql-security.md", "docs/runbooks/postgresql-backup-restore.md",
    "docs/runbooks/postgresql-qualification.md", "docs/runbooks/postgresql-rehearsal-cutover-evidence.md",
    "docs/runbooks/postgresql-postcutover-release-and-closeout.md", "docs/runbooks/postgresql-troubleshooting.md",
    "docs/runbooks/sqlite-to-postgresql-migration.md", "docs/runbooks/sqlite-to-postgresql-cutover.md",
    "docs/runbooks/postgresql-cutover-checklist.md",
)


def documentation_path(path: str) -> bool:
    parts = PurePosixPath(path).parts
    return (len(parts) > 1 and parts[0] == "docs") or (len(parts) == 1 and parts[0].lower().endswith(".md"))


def inventory_documents(content: bytes) -> frozenset[str]:
    def strings(value):
        if isinstance(value, str):
            yield value
        elif isinstance(value, (dict, list)):
            for item in value.values() if isinstance(value, dict) else value:
                yield from strings(item)

    return frozenset(value for value in strings(json.loads(content)) if documentation_path(value))


def docs_only(paths: list[str], checked: frozenset[str]) -> bool:
    return bool(paths) and all(documentation_path(path) and path not in checked for path in paths)


def changed_paths(base: str, head: str, root: Path) -> list[str]:
    # A NUL delimiter preserves spaces, newlines and non-ASCII names.
    result = subprocess.run(["git", "diff", "--name-only", "--no-renames", "-z", f"{base}...{head}", "--"],
                            cwd=root, capture_output=True, check=True, timeout=30)
    return [os.fsdecode(name) for name in result.stdout.split(b"\0") if name]
