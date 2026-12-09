#!/usr/bin/env python3
"""Generate the JSON Schema for the bounded agent-team setup report on demand.

The schema is not committed to the repository: pass --output to write it where it is
needed, such as a temporary folder.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = REPOSITORY_ROOT / "backend"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate the agent-team-setup-report-v1 JSON Schema on demand. "
            "The schema is not committed to the repository."
        ),
    )
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="Where to write the schema.",
    )
    return parser.parse_args(argv)


def rendered_schema() -> bytes:
    sys.path.insert(0, str(BACKEND_ROOT))
    from app.schemas.agent_team_setup import AgentTeamSetupReport

    schema = AgentTeamSetupReport.model_json_schema(
        ref_template="#/$defs/{model}",
        mode="validation",
    )
    schema["$id"] = (
        "https://workchord.local/contracts/"
        "agent-team-setup-report-v1.schema.json"
    )
    schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    return (
        json.dumps(schema, ensure_ascii=False, indent=2, sort_keys=True)
        + "\n"
    ).encode("utf-8")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(rendered_schema())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
